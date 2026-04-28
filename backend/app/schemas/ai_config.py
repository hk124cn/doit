from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime

class AIConfigBase(BaseModel):
    name: str = Field(..., max_length=100)
    provider: str = Field(..., description="openai/claude/deepseek/ollama/custom")
    base_url: str
    api_key: str  # Plaintext, will be encrypted
    model_name: str
    max_tokens: int = 2000
    temperature: float = 0.3

class AIConfigCreate(AIConfigBase):
    pass

class AIConfigResponse(BaseModel):
    id: int
    name: str
    provider: str
    base_url: str
    model_name: str
    max_tokens: int
    temperature: float
    is_active: bool
    created_at: datetime
    last_tested_at: Optional[datetime] = None
    last_test_status: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

class AIConfigTestRequest(BaseModel):
    test_prompt: str = "Hello, this is a test connection."

class AIConfigTestResponse(BaseModel):
    success: bool
    message: str
    response_preview: Optional[str] = None
    latency_ms: Optional[int] = None

class AIStatusResponse(BaseModel):
    available: bool
    config_id: Optional[int] = None
    config_name: Optional[str] = None
    provider: Optional[str] = None
    model_name: Optional[str] = None
