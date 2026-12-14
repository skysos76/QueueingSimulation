"""Queue simulation logic and command-line interface."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


SIM_TIME = 480
ARRIVAL_RATE = 18 / 60
MEAN_SERVICE_TIME = 2.0
STD_SERVICE_TIME = 0.5
MIN_SERVICE_TIME = 0.1


def simulate(
    sim_time: float = SIM_TIME,
    arrival_rate: float = ARRIVAL_RATE,
    mean_service_time: float = MEAN_SERVICE_TIME,
    std_service_time: float = STD_SERVICE_TIME,
    seed: int = 42,
) -> tuple[pd.DataFrame, dict[str, float | int]]:
    """Run a first-come-first-served single-server queue simulation."""
    if sim_time <= 0:
        raise ValueError("Simulation time must be greater than zero.")
    if arrival_rate <= 0:
        raise ValueError("Arrival rate must be greater than zero.")
    if mean_service_time <= 0:
        raise ValueError("Mean service time must be greater than zero.")
    if std_service_time < 0:
        raise ValueError("Service-time standard deviation cannot be negative.")

    rng = np.random.default_rng(seed)
    arrival_times: list[float] = []
    current_time = 0.0
    while True:
        current_time += rng.exponential(1 / arrival_rate)
        if current_time > sim_time:
            break
        arrival_times.append(float(current_time))

    num_products = len(arrival_times)
    if num_products == 0:
        results = pd.DataFrame(
            columns=[
                "Arrival_Time",
                "Service_Time",
                "Service_Start",
                "Waiting_Time",
                "Departure_Time",
            ]
        )
        metrics: dict[str, float | int] = {
            "products_arrived": 0,
            "products_processed": 0,
            "utilization_percent": 0.0,
            "average_waiting_time": 0.0,
            "average_service_time": 0.0,
            "average_system_time": 0.0,
            "average_queue_length": 0.0,
        }
        return results, metrics

    service_times = np.maximum(
        rng.normal(mean_service_time, std_service_time, num_products),
        MIN_SERVICE_TIME,
    )
    arrivals = np.asarray(arrival_times)
    service_start = np.empty(num_products)
    departure_time = np.empty(num_products)
    waiting_time = np.empty(num_products)

    for i in range(num_products):
        start = arrivals[i] if i == 0 else max(arrivals[i], departure_time[i - 1])
        service_start[i] = start
        waiting_time[i] = start - arrivals[i]
        departure_time[i] = start + service_times[i]

    processed = int(np.sum(departure_time <= sim_time))
    total_busy_time = float(np.sum(service_times))

    results = pd.DataFrame(
        {
            "Arrival_Time": arrivals,
            "Service_Time": service_times,
            "Service_Start": service_start,
            "Waiting_Time": waiting_time,
            "Departure_Time": departure_time,
        }
    )
    metrics: dict[str, float | int] = {
        "products_arrived": num_products,
        "products_processed": processed,
        "utilization_percent": (total_busy_time / sim_time) * 100,
        "average_waiting_time": float(np.mean(waiting_time)),
        "average_service_time": float(np.mean(service_times)),
        "average_system_time": float(np.mean(waiting_time + service_times)),
        "average_queue_length": float(np.sum(waiting_time) / sim_time),
    }
    return results, metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a single-server queue simulation.")
    parser.add_argument("--sim-time", type=float, default=SIM_TIME)
    parser.add_argument("--arrival-rate", type=float, default=ARRIVAL_RATE)
    parser.add_argument("--mean-service-time", type=float, default=MEAN_SERVICE_TIME)
    parser.add_argument("--std-service-time", type=float, default=STD_SERVICE_TIME)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    parser.add_argument("--show", action="store_true", help="Display chart windows.")
    args = parser.parse_args()

    results, metrics = simulate(
        sim_time=args.sim_time,
        arrival_rate=args.arrival_rate,
        mean_service_time=args.mean_service_time,
        std_service_time=args.std_service_time,
        seed=args.seed,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output_dir / "results.csv", index=False)

    print("\nFIRST 10 PRODUCTS\n")
    print(results.head(10))
    print("\n----- SIMULATION RESULTS -----")
    print(f"Products Arrived: {metrics['products_arrived']}")
    print(f"Products Processed: {metrics['products_processed']}")
    print(f"Machine Utilization: {metrics['utilization_percent']:.2f}%")
    print(f"Average Waiting Time: {metrics['average_waiting_time']:.2f} min")
    print(f"Average Service Time: {metrics['average_service_time']:.2f} min")
    print(f"Average Time In System: {metrics['average_system_time']:.2f} min")
    print(f"Average Queue Length: {metrics['average_queue_length']:.2f}")

    print("\nLAST 10 PRODUCTS\n")
    print(results.tail(10))

    if len(results) == 0:
        print("No products arrived during the simulation horizon.")
    else:
        queue_times = np.unique(
            np.concatenate(([0.0, args.sim_time], results["Arrival_Time"].to_numpy()))
        )
        arrivals = results["Arrival_Time"].to_numpy()
        starts = results["Service_Start"].to_numpy()
        queue_lengths = [
            np.sum((arrivals <= time) & (starts > time)) for time in queue_times
        ]

        plt.figure(figsize=(10, 5))
        plt.plot(queue_times, queue_lengths)
        plt.xlabel("Time (minutes)")
        plt.ylabel("Queue Length")
        plt.title("Queue Length During Production")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(args.output_dir / "queue_length.png")

        plt.figure(figsize=(10, 5))
        plt.hist(results["Waiting_Time"], bins=20, edgecolor="black")
        plt.xlabel("Waiting Time (minutes)")
        plt.ylabel("Frequency")
        plt.title("Distribution of Waiting Times")
        plt.tight_layout()
        plt.savefig(args.output_dir / "waiting_times.png")

    if args.show:
        plt.show()


if __name__ == "__main__":
    main()
