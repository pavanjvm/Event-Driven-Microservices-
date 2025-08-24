from fastapi import FastAPI
from  redis_om import HashModel,get_redis_connection
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
import requests
from fastapi.background import BackgroundTasks
import time


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=["*"],
    allow_headers=['*']
)

redis = get_redis_connection(
    host="localhost",
    port=6379,
    decode_responses=True
)

class Order(HashModel):
    product_id:str
    price:float
    fee:float
    total:float
    quantity:int
    status:str
    class Meta:
        database = redis

@app.post('/orders')
async def create(request:Request, background_tasks:BackgroundTasks):
    body = await request.json()
    url='http://localhost:9067/product/%s' %  body['id']
    
    req=requests.get(url)
    product=req.json()
    order = Order(
        product_id = body['id'],
        price = product['price'],
        fee = 0.2 * product['price'],
        total = 1.2 * product['price'],
        quantity = body['quantity'],
        status = 'pending'
    )
    order.save()
    background_tasks.add_task(order_completed,order)
    return order

def order_completed(order:Order):
    print("started waiting")
    time.sleep(10)
    print("done waiting")
    order.status = 'completed'
    order.save()
    
    redis.xadd('order_completed',order.dict(),'*')


@app.get("/order/{pk}")

def get_orderby_id(pk:str):
    return Order.get(pk)

    
