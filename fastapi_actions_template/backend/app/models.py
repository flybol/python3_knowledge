
from sqlmodel import Field, SQLModel
from datetime import datetime
class ORMBase(SQLModel):
    id: int|None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime|None = Field(default=None)


class UserBase(ORMBase):
    username:str = Field(index=True,unique=True,max_length=64)
    email:str|None = Field(index=True,unique=True,max_length=64)
    is_active:bool = Field(default=True)

class User(UserBase,table=True):
    hashed_password:str = Field(max_length=128)


