from fastapi import FastAPI
from redis_om import get_redis_connection, HashModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

try:
    redis = get_redis_connection(
        host="localhost",
        port=6379,
        decode_responses=True
    )
    redis.ping()  # force test connection
    print("✅ Connected to Redis")
except Exception as e:
    redis = None
    print("❌ Redis connection failed:", e)

class Product(HashModel):
    name:str
    price:float
    quantity:int
    class Meta:
        database=redis

@app.get("/product")
def get_all_product():
    try:
        print('hii 9iamma a ma h weroiu ywer oiuwer oiuweroiuw eori')
        return [format(pk) for pk in Product.all_pks()]
    except Exception as e:
        print(str(e))
        return {"error":str(e)}
       

def format(pk):
    try:
        return Product.get(pk).dict()
    except Exception as e:
        return {'error':str(e)}


@app.post("/product")
def create_product(request_body:dict):
    try:
        product = Product(**request_body)
        return product.save()
    except Exception as e:
        return {'error':str(e)}

@app.get("/product/{pk}")
def read_root(pk:str):
    return Product.get(pk)

@app.delete("/product/{pk}")
def del_product(pk:str):
    print("deleted")
    return Product.delete(pk)

