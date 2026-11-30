from contextlib import asynccontextmanager

from fastapi import FastAPI,HTTPException,status,Query
from sqlalchemy import text,select,update

from app.db import DbSession, engine
from app.models import Item,CreateItem,ItemOut,CheckOutRequest
from app.db import Base
import asyncio


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

@app.get("/")
def hello_world():
    return {"hello":"world"}


@app.get("/health")
async def health_check_db(db: DbSession):
    try:
        await db.execute(text("SELECT 1"))
        return {"database": "ok"}
    except Exception:
        raise HTTPException(status_code=503,detail="Database unavailable")


@app.post("/items",status_code=status.HTTP_201_CREATED,response_model=ItemOut)
async def create_item(body:CreateItem,db:DbSession):
    item=Item(**body.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)

    return item


@app.get("/items",status_code=status.HTTP_200_OK,response_model=list[ItemOut])
async def get_list_of_items(db:DbSession):
    results=await db.scalars(select(Item))

    return list(results.all())


@app.post("/checkout",response_model=ItemOut,)
async def checkout(body:CheckOutRequest,db:DbSession):
    res=(await db.execute(update(Item).where(Item.id==body.id , Item.stock>=body.order_quantity).values(stock=Item.stock-body.order_quantity).returning(Item))).scalar_one_or_none()
    if res is not None:
        await db.commit()
        await db.refresh(res)
        return res
    else:
        item=(await db.execute(select(Item).where(Item.id==body.id))).scalar_one_or_none()
        if item is None:
            raise HTTPException(status_code=404,detail="item not found")
        #if it exists,current stock is lower than ask
        raise HTTPException(status_code=409,detail="Insufficent stock")


@app.get("/slow")
async def delay(delay_ms:int=Query(500,ge=0,le=10000)):
    await asyncio.sleep(delay_ms/1000)
    return{"delay(in ms)":delay_ms,"status":"delayed"}