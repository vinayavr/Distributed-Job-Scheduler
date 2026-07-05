from sqlalchemy.orm import Session

from app.auth.hashing import hash_password, verify_password
from app.auth.jwt_handler import create_access_token
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    UserLoginRequest,
    UserRegisterRequest,
)


class AuthService:

    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)

    def register(
        self,
        request: UserRegisterRequest,
    ) -> User:

        existing = self.user_repository.get_by_email(
            request.email,
        )

        if existing:
            raise ValueError(
                "Email already registered."
            )

        user = User(
            full_name=request.full_name,
            email=request.email,
            password_hash=hash_password(
                request.password
            ),
        )

        self.user_repository.create(user)
        self.user_repository.commit()

        return user

    def login(
        self,
        request: UserLoginRequest,
    ):

        user = self.user_repository.get_by_email(
            request.email,
        )

        if user is None:
            raise ValueError(
                "Invalid credentials."
            )

        if not verify_password(
            request.password,
            user.password_hash,
        ):
            raise ValueError(
                "Invalid credentials."
            )

        token = create_access_token(
            {
                "sub": str(user.id),
                "email": user.email,
            }
        )

        return {
            "access_token": token,
            "token_type": "bearer",
        }