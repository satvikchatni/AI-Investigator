import uuid

from pydantic import BaseModel, ConfigDict, Field

from sqlalchemy import String


from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
#schemas
class CreateItem(BaseModel):
    name:str=Field(min_length=1,max_length=50)
    price:int=Field(ge=0)
    stock:int=Field(ge=0)

class ItemOut(CreateItem):
    id:uuid.UUID
    model_config=ConfigDict(from_attributes=True)

class CheckOutRequest(BaseModel):
    id:uuid.UUID
    order_quantity:int=Field(gt=0)


#models or model(hahaha)

class Item(Base):
    __tablename__="items"
    id:Mapped[uuid.UUID]=mapped_column(primary_key=True,default=uuid.uuid4)
    name:Mapped[str]=mapped_column(String(50),nullable=False)
    price:Mapped[int]=mapped_column(nullable=False)
    stock:Mapped[int]=mapped_column(nullable=False)

