from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..models.ai_config import AIConfig
from ..models.user import User
from ..schemas.ai_config import (
    AIConfigCreate, AIConfigResponse,
    AIConfigTestRequest, AIConfigTestResponse,
    AIStatusResponse
)
from ..services.ai_config_service import AIConfigService

router = APIRouter(prefix="/ai", tags=["ai-config"])

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Get current user from JWT token"""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = auth_header.split(" ")[1]
    try:
        from jose import jwt
        from ...core.config import settings
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = int(payload.get("sub"))
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/configs", response_model=List[AIConfigResponse])
def get_ai_configs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all AI configs for current user"""
    service = AIConfigService(db)
    configs = service.get_all_configs(current_user.id)
    return configs

@router.post("/configs", response_model=AIConfigResponse, status_code=status.HTTP_201_CREATED)
def create_ai_config(
    config_data: AIConfigCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new AI config"""
    service = AIConfigService(db)
    try:
        config = service.create_config(current_user.id, **config_data.dict())
        return config
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/configs/{config_id}", response_model=AIConfigResponse)
def get_ai_config(
    config_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific AI config"""
    config = db.query(AIConfig).filter(
        AIConfig.id == config_id,
        AIConfig.user_id == current_user.id
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")
    return config

@router.put("/configs/{config_id}", response_model=AIConfigResponse)
def update_ai_config(
    config_id: int,
    update_data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an AI config"""
    service = AIConfigService(db)
    try:
        config = service.update_config(config_id, current_user.id, **update_data)
        if not config:
            raise HTTPException(status_code=404, detail="Config not found")
        return config
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/configs/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ai_config(
    config_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an AI config"""
    service = AIConfigService(db)
    success = service.delete_config(config_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Config not found")
    return None

@router.post("/configs/{config_id}/activate")
def activate_ai_config(
    config_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Activate an AI config (deactivates others)"""
    service = AIConfigService(db)
    success = service.activate_config(config_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Config not found")
    
    config = db.query(AIConfig).filter(AIConfig.id == config_id).first()
    return {"message": f"已激活配置: {config.name}"}

@router.post("/configs/{config_id}/test", response_model=AIConfigTestResponse)
def test_ai_config(
    config_id: int,
    test_request: AIConfigTestRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Test AI config connection"""
    service = AIConfigService(db)
    result = service.test_config(config_id, current_user.id, test_request.test_prompt)
    return result

@router.get("/status", response_model=AIStatusResponse)
def get_ai_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Check if user has active AI config"""
    service = AIConfigService(db)
    active_config = service.get_active_config(current_user.id)
    
    if not active_config:
        return AIStatusResponse(available=False)
    
    return AIStatusResponse(
        available=True,
        config_id=active_config.id,
        config_name=active_config.name,
        provider=active_config.provider,
        model_name=active_config.model_name
    )
