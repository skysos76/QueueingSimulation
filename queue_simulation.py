"""Single-server FCFS queue simulation."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def simulate(
    sim_time: float = 480,
    arrival_rate: float = 18 / 60,
    mean_service_time: float = 2.0,
    std_service_time: float = 0.5,
    seed: int = 42,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Simulate arrivals and service for a single FCFS server."""
    if sim_time <= 0:
        raise ValueError("sim_time must be greater than zero")
    if arrival_rate <= 0:
        raise ValueError("arrival_rate must be greater than zero")
    if mean_service_time <= 0:
        raise ValueError("mean_service_time must be greater than zero")
    if std_service_time < 0:
        raise ValueError("std_service_time cannot be negative")

    rng = np.random.default_rng(seed)
    arrivals: list[float] = []
    current_time = 0.0
    while True:
        current_time += rng.exponential(1 / arrival_rate)
        if current_time > sim_time:
            break
        arrivals.append(current_time)

    arrival_times = np.asarray(arrivals, dtype=float)
    service_times = np.maximum(
        rng.normal(mean_service_time, std_service_time, size=len(arrival_times)),
        0.1,
    )
    service_start = np.empty(len(arrival_times), dtype=float)
    departure_time = np.empty(len(arrival_times), dtype=float)

    for i, arrival_time in enumerate(arrival_times):
        service_start[i] = (
            arrival_time
            if i == 0
            else max(arrival_time, departure_time[i - 1])
        )
        departure_time[i] = service_start[i] + service_times[i]

    waiting_time = service_start - arrival_times
    total_busy_time = np.maximum(
        0,
        np.minimum(departure_time, sim_time) - service_start,
    ).sum()
    waiting_inside_horizon = np.maximum(
        0,
        np.minimum(service_start, sim_time) - arrival_times,
    ).sum()
    count = len(arrival_times)

    results = pd.DataFrame(
        {
            "Arrival_Time": arrival_times,
            "Service_Time": service_times,
            "Service_Start": service_start,
            "Waiting_Time": waiting_time,
            "Departure_Time": departure_time,
        }
    )
    metrics = {
        "products_arrived": float(count),
        "products_processed": float(np.count_nonzero(departure_time <= sim_time)),
        "utilization_percent": total_busy_time / sim_time * 100,
        "average_waiting_time": float(waiting_time.mean()) if count else 0.0,
        "average_service_time": float(service_times.mean()) if count else 0.0,
        "average_system_time": (
            float((waiting_time + service_times).mean()) if count else 0.0
        ),
        "average_queue_length": waiting_inside_horizon / sim_time,
    }
    return results, metrics


def save_plots(
    results: pd.DataFrame,
    sim_time: float,
    output_dir: Path,
    show: bool = False,
) -> None:
    """Save queue-length and waiting-time plots."""
    output_dir.mkdir(parents=True, exist_ok=True)
    arrivals = results["Arrival_Time"].to_numpy()
    service_start = results["Service_Start"].to_numpy()
    waiting_time = results["Waiting_Time"].to_numpy()

    event_times = np.unique(
        np.concatenate(([0.0], arrivals, service_start, [sim_time]))
    )
    queue_lengths = np.searchsorted(arrivals, event_times, side="right") - np.searchsorted(
        service_start, event_times, side="right"
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.step(event_times, queue_lengths, where="post")
    ax.set(xlabel="Time (minutes)", ylabel="Queue Length", title="Queue Length During Production")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(output_dir / "queue_length.png")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(waiting_time, bins=20, edgecolor="black")
    ax.set(xlabel="Waiting Time (minutes)", ylabel="Frequency", title="Distribution of Waiting Times")
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(output_dir / "waiting_times.png")

    if show:
        plt.show()
    plt.close("all")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a single-server queue simulation.")
    parser.add_argument("--sim-time", type=float, default=480, help="Simulation duration in minutes.")
    parser.add_argument(
        "--arrival-rate",
        type=float,
        default=18 / 60,
        help="Mean arrival rate per minute (default: 18 per hour).",
    )
    parser.add_argument("--mean-service-time", type=float, default=2.0, help="Mean service time in minutes.")
    parser.add_argument("--std-service-time", type=float, default=0.5, help="Service-time standard deviation in minutes.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for CSV and plot files (default: output/).",
    )
    parser.add_argument("--show", action="store_true", help="Display plots interactively as well as saving them.")
    args = parser.parse_args()

    try:
        results, metrics = simulate(
            sim_time=args.sim_time,
            arrival_rate=args.arrival_rate,
            mean_service_time=args.mean_service_time,
            std_service_time=args.std_service_time,
            seed=args.seed,
        )
    except ValueError as error:
        parser.error(str(error))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output_dir / "results.csv", index=False)
    save_plots(results, args.sim_time, args.output_dir, show=args.show)

    print("\nFIRST 10 PRODUCTS\n")
    print(results.head(10).to_string(index=False))
    print("\n----- SIMULATION RESULTS -----")
    print(f"Products Arrived: {int(metrics['products_arrived'])}")
    print(f"Products Processed: {int(metrics['products_processed'])}")
    print(f"Machine Utilization: {metrics['utilization_percent']:.2f}%")
    print(f"Average Waiting Time: {metrics['average_waiting_time']:.2f} min")
    print(f"Average Service Time: {metrics['average_service_time']:.2f} min")
    print(f"Average Time In System: {metrics['average_system_time']:.2f} min")
    print(f"Average Queue Length: {metrics['average_queue_length']:.2f}")
    print(f"\nFiles saved to: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
