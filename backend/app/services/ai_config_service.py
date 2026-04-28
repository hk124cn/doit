from typing import Dict, Any
from .ai_providers import get_provider
from ..core.security import encryption_service
from ..models import AIConfig

class AIConfigService:
    """Service for managing AI configurations"""
    
    def __init__(self, db):
        self.db = db
    
    def get_all_configs(self, user_id: int):
        """Get all AI configs for a user"""
        return self.db.query(AIConfig).filter(
            AIConfig.user_id == user_id
        ).order_by(AIConfig.created_at.desc()).all()
    
    def get_active_config(self, user_id: int):
        """Get active AI config for a user"""
        return self.db.query(AIConfig).filter(
            AIConfig.user_id == user_id,
            AIConfig.is_active == True
        ).first()
    
    def create_config(self, user_id: int, **kwargs) -> AIConfig:
        """Create new AI config"""
        # Encrypt API key
        api_key = encryption_service.encrypt(kwargs['api_key'])
        
        config = AIConfig(
            user_id=user_id,
            name=kwargs['name'],
            provider=kwargs['provider'],
            base_url=kwargs['base_url'],
            api_key=api_key,
            model_name=kwargs['model_name'],
            max_tokens=kwargs.get('max_tokens', 2000),
            temperature=kwargs.get('temperature', 0.3),
            is_active=False
        )
        
        # If this is the user's first config, activate it
        existing_count = self.db.query(AIConfig).filter(
            AIConfig.user_id == user_id
        ).count()
        if existing_count == 0:
            config.is_active = True
        
        self.db.add(config)
        self.db.commit()
        self.db.refresh(config)
        return config
    
    def update_config(self, config_id: int, user_id: int, **kwargs) -> AIConfig:
        """Update AI config"""
        config = self.db.query(AIConfig).filter(
            AIConfig.id == config_id,
            AIConfig.user_id == user_id
        ).first()
        if not config:
            raise ValueError("Config not found")
        
        for key, value in kwargs.items():
            if key == 'api_key':
                setattr(config, key, encryption_service.encrypt(value))
            elif hasattr(config, key):
                setattr(config, key, value)
        
        self.db.commit()
        self.db.refresh(config)
        return config
    
    def activate_config(self, config_id: int, user_id: int) -> bool:
        """Activate a config and deactivate others"""
        # Deactivate all configs for this user
        self.db.query(AIConfig).filter(
            AIConfig.user_id == user_id
        ).update({"is_active": False})
        
        # Activate the specified config
        config = self.db.query(AIConfig).filter(
            AIConfig.id == config_id,
            AIConfig.user_id == user_id
        ).first()
        if not config:
            return False
        
        config.is_active = True
        self.db.commit()
        return True
    
    def delete_config(self, config_id: int, user_id: int) -> bool:
        """Delete an AI config"""
        config = self.db.query(AIConfig).filter(
            AIConfig.id == config_id,
            AIConfig.user_id == user_id
        ).first()
        if not config:
            return False
        
        self.db.delete(config)
        self.db.commit()
        return True
    
    def test_config(self, config_id: int, user_id: int, test_prompt: str) -> Dict[str, Any]:
        """Test AI config connection"""
        config = self.db.query(AIConfig).filter(
            AIConfig.id == config_id,
            AIConfig.user_id == user_id
        ).first()
        if not config:
            return {
                "success": False,
                "message": "配置不存在",
                "latency_ms": None
            }
        
        # Decrypt API key
        api_key = encryption_service.decrypt(config.api_key)
        
        try:
            provider = get_provider(
                config.provider,
                config.base_url,
                api_key
            )
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                provider.test_connection()
            )
            loop.close()
            
            # Update test status
            config.last_tested_at = datetime.utcnow()
            config.last_test_status = "success" if result["success"] else "failed"
            self.db.commit()
            
            return result
        except Exception as e:
            return {
                "success": False,
                "message": f"测试失败: {str(e)}",
                "latency_ms": None
            }
    
    def get_provider_instance(self, user_id: int):
        """Get provider instance for user's active config"""
        config = self.get_active_config(user_id)
        if not config:
            return None
        
        api_key = encryption_service.decrypt(config.api_key)
        return get_provider(
            config.provider,
            config.base_url,
            api_key
        ), config
