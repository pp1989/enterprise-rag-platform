from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: int) -> User:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> User:
        return self.db.query(User).filter(User.email == email).first()

    def create_user(self, name: str, email: str, username: str, password: str, tenant_id: str) -> User:
        print("Creating user in repository:===>", name,username, password, tenant_id,self.db, flush=True)
        new_user = User(name=name, email=email, username=username, password=password, tenant_id=tenant_id)
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        return new_user
    
    def delete_user(self, user_id: int) -> None:
        user = self.get_user_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.commit()
            
    def update_user(self, user_id: int, name: str = None, email: str = None) -> User:
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        if name:
            user.name = name
        if email:
            user.email = email
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return self.db.query(User).offset(skip).limit(limit).all()
    
    