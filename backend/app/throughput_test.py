# import requests
# import time

# RECOMMEND_API = "http://127.0.0.1:8000/recommendations?user_id=test_user&top_n=3"
# num_requests = 100

# start_time = time.time()
# for i in range(num_requests):
#     r = requests.get(RECOMMEND_API)
#     if r.status_code != 200:
#         print(f"Request {i+1} failed!")

# end_time = time.time()
# total_time = end_time - start_time
# throughput = num_requests / total_time

# print(f"Total time for {num_requests} requests: {total_time:.2f} sec")
# print(f"Throughput: {throughput:.2f} requests/sec")









import requests
import time
TEST_API = "http://127.0.0.1:8000/bookings"
num_requests = 100

start_time = time.time()
for i in range(num_requests):
    r = requests.get(TEST_API)
    if r.status_code != 200:
        print(f"Request {i+1} failed!")

end_time = time.time()
total_time = end_time - start_time
throughput = num_requests / total_time

print(f"Total time for {num_requests} requests: {total_time:.2f} sec")
print(f"Throughput: {throughput:.2f} requests/sec")
