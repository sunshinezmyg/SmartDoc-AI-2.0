from typing import List, Dict, Any
from ddgs import DDGS

class SearchTool:
    """
    Mock MCP Search Tool for demonstration.
    In a real implementation, this would connect to an MCP Server (like a Google Search MCP).
    """
    
    def __init__(self, mcp_server_url: str = None):
        self.mcp_server_url = mcp_server_url

    def search(self, query: str, num_results: int = 3) -> List[Dict[str, Any]]:
        """
        使用 DuckDuckGo 进行免费文本搜索。
        """
        print(f"📡 [联网搜索] 正在检索关键词: '{query}'...")
        results = []
        try:
            with DDGS() as ddgs:
                ddg_results = ddgs.text(query, max_results=num_results)
                for r in ddg_results:
                    results.append({
                        "title": r.get('title'),
                        "link": r.get('href'),
                        "snippet": r.get('body')
                    })
            if results:
                print(f"✅ [联网搜索] 检索成功，获取到 {len(results)} 条相关资料。")
            else:
                print(f"⚠️ [联网搜索] 未发现相关匹配结果。")
        except Exception as e:
            print(f"❌ [联网搜索] 发生连接错误: {e}")
            # Fallback
            results = [{"title": "搜索失败", "link": "#", "snippet": str(e)}]
        return results

class DuckDuckGoImageTool:
    """
    使用 DuckDuckGo 免费搜索网络图片。
    """
    def search_images(self, query: str, num_results: int = 1) -> List[str]:
        print(f"🔍 [图片搜索] 正在寻找真实素材: '{query}'...")
        image_urls = []
        try:
            with DDGS() as ddgs:
                ddg_images = ddgs.images(
                    query,
                    region="wt-wt",
                    safesearch="moderate",
                    max_results=num_results
                )
                for r in ddg_images:
                    url = r.get('image')
                    if url:
                        image_urls.append(url)
            if image_urls:
                print(f"🖼️ [图片搜索] 已命中素材库: {image_urls[0][:60]}...")
            else:
                print(f"⚠️ [图片搜索] 未找到合适的网络素材。")
        except Exception as e:
            print(f"❌ [图片搜索] 检索异常: {e}")
            
        return image_urls
