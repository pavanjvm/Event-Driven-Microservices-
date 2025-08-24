from main import redis,Product
import time

STREAM_KEY = 'order_completed'
GROUP_NAME = 'inventory_group'
CONSUMER_NAME = 'consumer1'

try:
    redis.xgroup_create(STREAM_KEY,GROUP_NAME)
except Exception as e:
    print("group already exist")
    print(str(e))

while True:
    try:
        messages = redis.xreadgroup(
            groupname=GROUP_NAME,
            consumername=CONSUMER_NAME,
            streams={STREAM_KEY: ">"},
            count=10,
            block=1000,
        )
        print(messages)
        for stream_name, messages_in_stream in messages:
            for message_id, fields in messages_in_stream:
                try:
                    product = Product.get(fields["product_id"])
                    product.quantity -= int(fields["quantity"])
                    product.save()
                    print("Inventory updated")

                except Exception as e:
                    print("Item missing in inventory → refunding")
                    redis.xadd("refund_order", fields, "*")

                redis.xack(STREAM_KEY, GROUP_NAME, message_id)

    except Exception as e:
        print("Consumer error:", e)

    time.sleep(1)


    