import requests
import base64
import os
import uuid
from typing import Optional, Dict, Any
from zhipuai import ZhipuAI

class ImageGenerationTool:
    """
    Image Generation Tool.
    Supports integration with domestic APIs like Doubao (Volcengine) or Aliyun DashScope.
    Falls back to a mock image if no specific image API is configured.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    def generate_image(self, prompt: str) -> Optional[str]:
        """
        根据 prompt 生成图片。
        """
        print(f"[Image Tool] Generating image for prompt: {prompt}")
        
        base_url = self.config.get("base_url", "")
        api_key = self.config.get("api_key", "")
        
        # ==========================================
        # 1. 适配 vectorengine.ai / OpenAI Compatible Image APIs
        # ==========================================
        model_id = self.config.get("img_model_name", self.config.get("model_name", ""))
        
        if "vectorengine.ai" in base_url or "/v1/images/generations" in base_url:
            print(f"[Image Tool] Using vectorengine.ai / Compatible Image API with model {model_id}...")
            # If standard base URL is provided, append /images/generations
            url = base_url
            if not url.endswith("/images/generations") and not url.endswith(":generateContent"):
                if url.endswith("/chat/completions"):
                    url = url.replace("/chat/completions", "/images/generations")
                elif url.endswith("/v1"):
                    url = f"{url}/images/generations"
                else:
                    url = f"{url.rstrip('/')}/v1/images/generations"

            headers = {
                "Content-Type": "application/json",
            }
            
            # API Key handling
            if api_key.startswith("sk-"):
                headers["Authorization"] = f"Bearer {api_key}"
            else:
                # Fallback for raw Gemini format
                headers["x-goog-api-key"] = api_key

            # Special case for raw Gemini model format
            if "gemini" in model_id and "generateContent" in url:
                print("[Image Tool] Using Native Gemini Payload...")
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}]
                }
            else:
                # Standard OpenAI Image Payload (works for qwen-image-max, flux, gpt-image, etc.)
                print(f"[Image Tool] Using Standard OpenAI Image Payload for {model_id}...")
                payload = {
                    "model": model_id,
                    "prompt": prompt,
                    "n": 1
                }

            try:
                response = requests.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                # Parse native Gemini structure
                if "candidates" in data:
                    print("[Image Tool] Vectorengine returned native Gemini structure. Extracting image...")
                    for candidate in data.get("candidates", []):
                        if "content" in candidate and "parts" in candidate["content"]:
                            for part in candidate["content"]["parts"]:
                                if "inlineData" in part:
                                    b64_data = part["inlineData"]["data"]
                                    mime_type = part["inlineData"].get("mimeType", "image/jpeg")
                                    data_uri = f"data:{mime_type};base64,{b64_data}"
                                    print("[Image Tool] Successfully extracted base64 image.")
                                    
                                    temp_filename = f"temp_img_{uuid.uuid4().hex[:8]}.jpg"
                                    try:
                                        with open(temp_filename, "wb") as f:
                                            f.write(base64.b64decode(b64_data))
                                        print(f"[Image Tool] Saved temp image to {temp_filename}")
                                        return os.path.abspath(temp_filename)
                                    except Exception as write_err:
                                        print(f"[Image Tool] Could not save image locally: {write_err}. Returning data URI.")
                                        return data_uri
                                        
                # Parse standard OpenAI structure
                elif "data" in data and len(data["data"]) > 0 and "url" in data["data"][0]:
                    print("[Image Tool] Successfully extracted image URL from OpenAI compatible API.")
                    return data["data"][0]["url"]
                elif "data" in data and len(data["data"]) > 0 and "b64_json" in data["data"][0] and data["data"][0]["b64_json"]:
                    print("[Image Tool] Extracted b64_json from OpenAI compatible API.")
                    b64_data = data["data"][0]["b64_json"]
                    return f"data:image/png;base64,{b64_data}"
                    
            except Exception as e:
                print(f"[Image Tool] Vectorengine API Error: {e} | Response: {getattr(e, 'response', 'No response')}")
                if hasattr(e, 'response') and e.response is not None:
                     print(e.response.text)

        # ==========================================
        # 2. 适配智谱 CogView (原生 SDK)
        # ==========================================
        elif "zhipu" in base_url or "bigmodel.cn" in base_url:
            print("[Image Tool] Using ZhipuAI CogView-3...")
            try:
                client = ZhipuAI(api_key=api_key)
                response = client.images.generations(
                    model="cogview-3-plus",
                    prompt=prompt
                )
                if response and response.data and len(response.data) > 0:
                    return response.data[0].url
            except Exception as e:
                print(f"[Image Tool] Zhipu API Error: {e}")

        # ==========================================
        # 3. 适配字节跳动 豆包 (Doubao) / Volcengine
        # ==========================================
        elif "volces.com" in base_url:
            print("[Image Tool] Using Volcengine (Doubao) Image API...")
            url = "https://open.volcengineapi.com/api/v1/visual/text2image"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "req_key": "high_aes_general_v20",
                "prompt": prompt,
                "return_url": True
            }
            try:
                response = requests.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                if data.get("code") == 0 and data.get("data"):
                    return data["data"].get("image_url")
                else:
                    print(f"[Image Tool] Doubao API error: {data}")
            except Exception as e:
                print(f"[Image Tool] Failed to call Doubao API: {e}")
                
        # ==========================================
        # 4. 适配阿里通义万相 (DashScope)
        # ==========================================
        elif "dashscope" in base_url:
            print("[Image Tool] Using Aliyun DashScope Wanx API...")
            url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/image-synthesis"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-DashScope-Async": "enable"
            }
            payload = {
                "model": "wanx-v1",
                "input": {"prompt": prompt},
                "parameters": {"size": "1024*1024", "n": 1}
            }
            try:
                response = requests.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                if "output" in data and "task_id" in data["output"]:
                    # In a real app we need to poll the task_id. Returning task_id for now as mockup.
                    task_id = data["output"]["task_id"]
                    print(f"[Image Tool] DashScope async task created: {task_id}")
                    return f"https://dashscope-result-mock.com/{task_id}.png"
                else:
                    print(f"[Image Tool] DashScope API error: {data}")
            except Exception as e:
                print(f"[Image Tool] Failed to call DashScope API: {e}")

        # ==========================================
        # 5. Fallback: 使用占位图 (MVP)
        # ==========================================
        print("[Image Tool] Using Mock Generator (Picsum)...")
        seed = hash(prompt) % 1000
        return f"https://picsum.photos/seed/{seed}/400/300"
