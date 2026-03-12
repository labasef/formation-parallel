import time
import math
from concurrent.futures import ProcessPoolExecutor
import os

def heavy_computation(x):
    return sum(math.sqrt(i) for i in range(x))

def run_sequential(numbers):
    start_time = time.perf_counter()
    results = [heavy_computation(n) for n in numbers]
    end_time = time.perf_counter()
    return end_time - start_time

def run_parallel(numbers):
    start_time = time.perf_counter()
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(heavy_computation, numbers))
    end_time = time.perf_counter()
    return end_time - start_time

if __name__ == "__main__":
    print("--- CPU-Bound Benchmark: Demonstrating Parallelism Benefit ---")

    # Generate a list of large numbers to check for primality
    # These numbers are chosen to make the primality check sufficiently long
    large_numbers = [1000000, 2000000, 3000000, 4000000, 5000000, 6000000, 7000000, 8000000, 9000000, 10000000]
    print(f"Checking {len(large_numbers)} large numbers for primality.")

    print("\n1. Running sequentially on a single thread...")
    sequential_time = run_sequential(large_numbers)
    print(f"   -> Finished in {sequential_time:.4f} seconds.")

    print("\n2. Running in parallel using ProcessPoolExecutor...")
    parallel_time = run_parallel(large_numbers)
    print(f"   -> Finished in {parallel_time:.4f} seconds.")

    if parallel_time < sequential_time:
        print(f"\nConclusion: Parallel execution was {sequential_time / parallel_time:.2f}x faster, demonstrating the benefit of parallelism.")
    else:
        print("\nConclusion: Parallel execution was slower or similar, indicating overhead might still be a factor or the task isn't sufficiently large.")
