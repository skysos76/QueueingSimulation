import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Simulation Parameters

SIM_TIME = 480  # minutes (8 hours)
ARRIVAL_RATE = 18 / 60  # products per minute
MEAN_SERVICE_TIME = 2.0  # minutes
STD_SERVICE_TIME = 0.5   # minutes
np.random.seed(42)

# Generate Arrivals

arrival_times = []
current_time = 0
while current_time < SIM_TIME:
    interarrival = np.random.exponential(1 / ARRIVAL_RATE)
    current_time += interarrival
    if current_time <= SIM_TIME:
        arrival_times.append(current_time)
num_products = len(arrival_times)

# Generate Service Times

service_times = np.random.normal(
    loc=MEAN_SERVICE_TIME,
    scale=STD_SERVICE_TIME,
    size=num_products
)
# Ensure positive service times
service_times = np.maximum(service_times, 0.1)

# Queue Simulation

service_start = np.zeros(num_products)
departure_time = np.zeros(num_products)
waiting_time = np.zeros(num_products)
for i in range(num_products):
    if i == 0:
        service_start[i] = arrival_times[i]
    else:
        service_start[i] = max(
            arrival_times[i],
            departure_time[i - 1]
        )
    waiting_time[i] = service_start[i] - arrival_times[i]
    departure_time[i] = (
        service_start[i]
        + service_times[i]
    )


# Performance Measures

total_busy_time = np.sum(service_times)
utilization = (
    total_busy_time / SIM_TIME
) * 100
average_wait = np.mean(waiting_time)
average_service = np.mean(service_times)
average_system_time = np.mean(
    waiting_time + service_times
)
throughput = num_products
# Average queue length using Little's Law
average_queue_length = (
    np.mean(waiting_time) * throughput
) / SIM_TIME


# Store Results


results = pd.DataFrame({
    "Arrival_Time": arrival_times,
    "Service_Time": service_times,
    "Service_Start": service_start,
    "Waiting_Time": waiting_time,
    "Departure_Time": departure_time
})

#FIRST 10 PRODUCT
print("\nFIRST 10 PRODUCTS\n")
print(results.head(10))
print("\n----- SIMULATION RESULTS -----")
print(f"Products Processed: {throughput}")
print(f"Machine Utilization: {utilization:.2f}%")
print(f"Average Waiting Time: {average_wait:.2f} min")
print(f"Average Service Time: {average_service:.2f} min")
print(f"Average Time In System: {average_system_time:.2f} min")
print(f"Average Queue Length: {average_queue_length:.2f}")

#THE LAST 10 PRODUCTS

print("\nLAST 10 PRODUCTS\n")
print(results.tail(10))
print("\n----- SIMULATION RESULTS -----")
print(f"Products Processed: {throughput}")
print(f"Machine Utilization: {utilization:.2f}%")
print(f"Average Waiting Time: {average_wait:.2f} min")
print(f"Average Service Time: {average_service:.2f} min")
print(f"Average Time In System: {average_system_time:.2f} min")
print(f"Average Queue Length: {average_queue_length:.2f}")

# -----------------------------
# Queue Length Tracking
# -----------------------------
queue_lengths = []
for t in arrival_times:
    in_queue = np.sum(
        (np.array(arrival_times) <= t) &
        (service_start > t)
    )
    queue_lengths.append(in_queue)
# -----------------------------
# Visualization
# -----------------------------
plt.figure(figsize=(10, 5))
plt.plot(arrival_times, queue_lengths)
plt.xlabel("Time (minutes)")
plt.ylabel("Queue Length")
plt.title("Queue Length During Production")
plt.grid(True)
plt.show()
# -----------------------------
# Waiting Time Histogram
# -----------------------------
plt.figure(figsize=(10, 5))
plt.hist(waiting_time,
         bins=20,
         edgecolor='black')
plt.xlabel("Waiting Time (minutes)")
plt.ylabel("Frequency")
plt.title("Distribution of Waiting Times")
plt.show()
