from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.status import HTTP_201_CREATED

from app.core.database import get_db
from app.services.users.commands.create_user import CreateUser
from app.services.users.schemas.user_schema import UserCreate, UserRead
from app.tasks.example import send_email

router = APIRouter()


@router.post("/", status_code=HTTP_201_CREATED)
async def create_user(user_input: UserCreate, db: AsyncSession = Depends(get_db)) -> UserRead:
    command = CreateUser(db=db)
    created_user = await command.add_user(user_input=user_input)
    return UserRead.model_validate(created_user)


@router.post("/register")
async def register_user(email: str):
    send_email.delay(email)
    return {"message": "User registered, email sending in background"}
