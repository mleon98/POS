from sqlmodel import Session, select
from models.schema import CompanyConfig

class SettingsService:
    def __init__(self, session: Session):
        self.session = session
        
    def get_config(self) -> CompanyConfig:
        config = self.session.exec(select(CompanyConfig)).first()
        if not config:
            config = CompanyConfig()
            self.session.add(config)
            self.session.commit()
            self.session.refresh(config)
        return config
        
    def update_config(self, **kwargs):
        config = self.get_config()
        for k, v in kwargs.items():
            if hasattr(config, k):
                setattr(config, k, v)
        self.session.add(config)
        self.session.commit()
        self.session.refresh(config)
        return config
