from main import redis, Order
import time

key = 'refund_order'
group = 'payment_group'
consumer = 'payment_employee'

try:
    redis.xgroup_create(key,group,mkstream=True)
except:
    print('Group already exists')

while True:
    try:
        results = redis.xreadgroup(groupname = group,
                                   consumername = consumer,
                                   streams = {'refund_order':">"},
                                   count = 100,
                                   block = 1000)
        
        if results != []:
            for result in results:
                data = result[1][0][1]
                print(data)
                order = Order.get(data['pk'])
                order.status= "refund"
                order.save()

    except Exception as e:
        print(str(e))
    time.sleep(1)
