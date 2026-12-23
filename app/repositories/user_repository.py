import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    def __init__(self, session: Session):
        self.session = session

    def create(
        self,
        name: str,
        email: str,
        password_hash: str
    ) -> User:

        user = User(
            name=name,
            email=email,
            password_hash=password_hash
        )

        self.session.add(user)
        self.session.flush()

        return user

    def get_by_email(self, email: str):

        statement = select(User).where(
            User.email == email
        )

        return self.session.scalar(statement)

    def get_by_id(self, user_id: uuid.UUID):

        return self.session.get(User, user_id)