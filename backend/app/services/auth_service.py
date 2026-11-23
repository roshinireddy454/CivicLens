from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserLogin, UserRegister
from app.utils.security import create_access_token, hash_password, verify_password


class AuthError(Exception):
    pass


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def register(self, data: UserRegister) -> tuple[User, str]:
        if self.repo.get_by_email(data.email):
            raise AuthError("An account with this email already exists.")

        user = self.repo.create(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            phone=data.phone,
            role=UserRole.CITIZEN,
        )
        token = create_access_token(subject=user.id, role=user.role.value)
        return user, token

    def login(self, data: UserLogin) -> tuple[User, str]:
        user = self.repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.password_hash):
            raise AuthError("Invalid email or password.")

        token = create_access_token(subject=user.id, role=user.role.value)
        return user, token
