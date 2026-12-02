import argparse
import csv
import multiprocessing as mp
import os
import time


def simulate_fall(params):
    """
    Simulates a single falling object with air drag using Euler's Integration method
    params is a tuple of (mass, drag_coef, initial_height, dt)
    """
    mass, drag_coef, initial_height, dt = params
    g = 9.81
    y = initial_height
    v = 0.0
    t = 0.0

    while y > 0.0:
        drag_force = drag_coef * (v ** 2)
        acc = g - (drag_force / mass)

        v += acc * dt
        y -= v * dt
        t += dt

    return {
        "mass": mass,
        "drag": drag_coef,
        "fall_time": round(t, 4),
        "final_velocity": round(v, 4)
    }

def build_parameter_grid(num_masses, drag_coefs, initial_height = 1000.0, dt = 0.001):
    """
    Creates the list of (mass, drag_coef, initial_height, dt) tuples
    """

    masses = [1.0 + i * (99.0 / num_masses) for i in range(num_masses)]
    return [
        (m, d, initial_height, dt) 
        for m in masses
        for d in drag_coefs
    ]

def worker(worker_id, task_slice, result_queue):
    local_results = []
    for task in task_slice:
        local_results.append(simulate_fall(task))
    result_queue.put((worker_id, local_results))

def run_experiment(num_masses = 25000, cores = 1, output_csv = "free_fall_results.csv"):
    drag_coefs = [0.01, 0.05, 0.1, 0.2]

    t0 = time.perf_counter()
    tasks = build_parameter_grid(num_masses, drag_coefs)
    t1 = time.perf_counter()

    if cores == 1:
        results = [simulate_fall(task) for task in tasks]
    else:
        slices = [tasks[i::cores] for i in range(cores)]

        result_queue = mp.Queue()
        processes = []

        for i in range(cores):
            p = mp.Process(target=worker, args=(i, slices[i], result_queue))
            processes.append(p)
            p.start()

        gathered = {}

        for _ in range(cores):
            worker_id, local_results = result_queue.get()
            gathered[worker_id] = local_results

        for p in processes:
            p.join()

        results = [None] * len(tasks)
        for worker_id in range(cores):
            results[worker_id::cores] = gathered[worker_id]

    t2 = time.perf_counter()

    if output_csv:
        with open(output_csv, "w", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["mass", "drag", "fall_time", "final_velocity"]
            )
            writer.writeheader()
            writer.writerows(results)

    t3 = time.perf_counter()

    timings = {
        "cores": cores,
        "total_sims": len(tasks),
        "setup_time": t1 - t0,
        "compute_time": t2 - t1,
        "io_time": t3 - t2,
        "total_time": t3 - t0,
    }

    return results, timings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parallel Free-Fall Drag Simulation")
    parser.add_argument("--num-masses", type=int, default=25000)
    parser.add_argument("--cores", type=int, default=1)
    parser.add_argument("--trial", type=int, default=1)
    parser.add_argument("--output-csv", type=str, default="free_fall_results.csv")
    parser.add_argument("--timing-log", type=str, default="results/timings.csv")
    args = parser.parse_args()

    _, timings = run_experiment(
        num_masses=args.num_masses, 
        cores=args.cores, 
        output_csv=args.output_csv)

    print(
        f"[Cores={args.cores:2d}] | Trial={args.trial}"
        f"Total={timings['total_time']:.4f}s | "
        f"Setup={timings['setup_time']:.4f}s | "
        f"Compute={timings['compute_time']:.4f}s | "
        f"I/O={timings['io_time']:.4f}s"
    )

    os.makedirs(os.path.dirname(args.timing_log), exist_ok=True)
    file_exists = os.path.isfile(args.timing_log)
    with open(args.timing_log, "a", newline="") as f:
        fieldnames = ["cores", "trial", "total_sims", "setup_time", "compute_time", "io_time", "total_time"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()

        row = {"trial": args.trial, **timings}
        writer.writerow(row)