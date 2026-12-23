import uuid

from sqlalchemy.exc import IntegrityError

from app.db.session import SessionLocal
from app.repositories.user_repository import UserRepository

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.core.exceptions import (
    ConflictError,
    AuthenticationError,
    ValidationError
)


class AuthService:

    def register(self, name: str, email: str, password: str):

        name = name.strip()
        email = email.strip().lower()

        if len(name) < 2:
            raise ValidationError("Invalid name.")

        password_hash = hash_password(password)

        try:
            with SessionLocal.begin() as session:
                repository = UserRepository(session)

                if repository.get_by_email(email):
                    raise ConflictError("Email already registered.")

                return repository.create(
                    name=name,
                    email=email,
                    password_hash=password_hash
                )

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to register user."
            ) from exc

    def login(self, email: str, password: str):

        email = email.strip().lower()

        with SessionLocal() as session:
            repository = UserRepository(session)

            user = repository.get_by_email(email)

            if not user or not verify_password(
                password,
                user.password_hash
            ):
                raise AuthenticationError(
                    "Invalid email or password."
                )

            return create_access_token(user.id)

    def get_user(self, user_id: uuid.UUID):

        with SessionLocal() as session:
            repository = UserRepository(session)

            user = repository.get_by_id(user_id)

            if not user:
                raise AuthenticationError("Invalid user.")

            return user