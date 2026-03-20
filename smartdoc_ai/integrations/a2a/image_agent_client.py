class ImageAgentClient:
    """
    Mock A2A (Agent-to-Agent) Client for Image Generation.
    This demonstrates how an agent could communicate with another specialized Image Agent
    over a message bus or direct API call.
    """
    
    def __init__(self, agent_endpoint: str = None):
        self.agent_endpoint = agent_endpoint
        
    def request_image(self, prompt: str) -> str:
        """
        向专门的图片生成 Agent 发送请求。
        """
        print(f"[A2A Client] Sending request to Image Agent for prompt: {prompt}")
        
        # 模拟等待另一个 Agent 的响应
        seed = hash(prompt) % 1000
        return f"https://picsum.photos/seed/{seed}/400/300"
