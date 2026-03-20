import os
import json
import logging
from typing import Optional, Dict, Any
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # LLM Config
    api_key: Optional[str] = None
    base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    model_name: str = "qwen-plus"
    
    # Image Generation Config
    img_api_key: Optional[str] = None
    img_base_url: str = "https://api.vectorengine.ai/v1"
    img_model_name: str = "qwen-image-edit-2509"
    
    # App Settings
    debug: bool = False
    log_level: str = "INFO"

    class Config:
        env_prefix = "SMARTDOC_"
        case_sensitive = False

def load_config_from_file(file_path: str) -> Dict[str, Any]:
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Error loading config file: {e}")
    return {}

settings = Settings()
