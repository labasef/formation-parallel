import time
from concurrent.futures import ProcessPoolExecutor
import os

def very_simple_task(n):
    """A very simple, short CPU-bound task."""
    # print(f"Processing {n} in process {os.getpid()}") # Uncomment to see PIDs
    return n * 2

def run_sequential(numbers):
    start_time = time.perf_counter()
    results = [very_simple_task(n) for n in numbers]
    end_time = time.perf_counter()
    return end_time - start_time

def run_parallel(numbers):
    start_time = time.perf_counter()
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(very_simple_task, numbers))
    end_time = time.perf_counter()
    return end_time - start_time

if __name__ == "__main__":
    print("--- CPU-Bound Benchmark: Demonstrating Parallelism Overhead ---")

    # A very small number of simple tasks
    small_numbers = list(range(20)) # Only 20 very simple calculations
    print(f"Performing {len(small_numbers)} very simple calculations.")

    print("\n1. Running sequentially on a single thread...")
    sequential_time = run_sequential(small_numbers)
    print(f"   -> Finished in {sequential_time:.6f} seconds.") # More precision for small times

    print("\n2. Running in parallel using ProcessPoolExecutor...")
    parallel_time = run_parallel(small_numbers)
    print(f"   -> Finished in {parallel_time:.6f} seconds.")

    if parallel_time > sequential_time:
        print(f"\nConclusion: Parallel execution was {parallel_time / sequential_time:.2f}x slower, demonstrating the overhead of parallelism for small tasks.")
    else:
        print("\nConclusion: Parallel execution was faster or similar, indicating overhead was minimal or the task was slightly larger than expected.")

