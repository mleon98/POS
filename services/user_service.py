from sqlmodel import Session, select
from models.schema import User

class UserService:
    def __init__(self, session: Session):
        self.session = session

    def get_all(self):
        return self.session.exec(select(User)).all()

    def add_user(self, username: str, password: str, name: str, role: str):
        u = User(username=username, password=password, name=name, role=role)
        self.session.add(u)
        self.session.commit()
        self.session.refresh(u)
        return u

    def update_user(self, user_id: int, **kwargs):
        u = self.session.get(User, user_id)
        if u:
            for k, v in kwargs.items():
                if hasattr(u, k):
                    setattr(u, k, v)
            self.session.add(u)
            self.session.commit()
            self.session.refresh(u)
        return u

    def delete_user(self, user_id: int):
        u = self.session.get(User, user_id)
        if u:
            self.session.delete(u)
            self.session.commit()

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.session.exec(select(User).where(User.username == username)).first()
        if user and user.password == password:
            return user
        return None
