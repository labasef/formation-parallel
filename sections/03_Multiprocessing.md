# Multiprocessing

To truly leverage multiple CPU cores and achieve parallelism for **CPU-bound** tasks, Python provides the [`multiprocessing`](https://docs.python.org/3/library/multiprocessing.html) module.

This module works by creating new processes. Each process has its own Python interpreter and its own memory space, which means it also has its own GIL. Because they don't share a GIL, processes can run on different CPU cores simultaneously.

### The Restaurant Analogy for Multiprocessing

The restaurant is getting very popular. One chef, even a very efficient one, can't handle the load of complex, CPU-intensive dishes.

The solution is to build a second, fully-equipped kitchen next door and hire a second chef.
- Each kitchen (process) is completely independent.
- Each chef (interpreter) can work at full speed without interfering with the other.
- If the chefs need to communicate, they can't just shout across the room. They have to use a special, slower method, like sending a runner with a written note (inter-process communication).

### Example: Basic Multiprocessing

The API for `multiprocessing` is intentionally similar to `threading`.

```python
import multiprocessing
import time

def cpu_heavy_worker(n):
    print(f"Process for {n}: starting")
    # Simulate a CPU-bound task
    result = sum(i*i for i in range(n))
    print(f"Process for {n}: finishing with result {result}")

# Create a process
my_process = multiprocessing.Process(target=cpu_heavy_worker, args=(10000000,))

# Start the process
my_process.start()

print("Main process: continuing to run while the worker is busy")

# Wait for the process to finish
my_process.join()

print("Main process: worker has finished.")
```

### Advantages of Multiprocessing
- **True Parallelism:** Bypasses the GIL to use multiple CPU cores, dramatically speeding up CPU-bound tasks.
- **Robustness:** If a process crashes, it won't affect the main program or other processes.
- **No Race Conditions (by default):** Processes don't share memory, so you are safe from race conditions on Python objects.

### Disadvantages of Multiprocessing
- **Higher Overhead:** Spawning a new process is significantly more expensive than creating a thread. Each process requires its own Python interpreter, memory space, and OS-level resources. For short-lived or numerous tasks, this startup cost can easily outweigh the performance gains — always benchmark before assuming multiprocessing will be faster.
- **Higher Resource Usage:** Processes are more heavyweight than threads and consume more memory. Running many processes simultaneously can put significant pressure on RAM.
- **Slower Communication:** Sharing data between processes is more complex and slower than sharing between threads. It requires explicit mechanisms like `Queues` or `Pipes`, and objects must be serialised (pickled) before being sent, adding further cost.

### Best Usage
Use `multiprocessing` when your application needs to perform computationally intensive tasks that can be broken down into independent chunks:
- Data analysis and scientific computing.
- Video and image processing.
- Any task that maxes out a single CPU core and needs more power.

---
[**Previous: Threading**](./02_Threading.md) | [**Next: Concurrent Futures**](./04_Concurrent_Futures.md) | [**Back to Main Menu**](../README.md)
