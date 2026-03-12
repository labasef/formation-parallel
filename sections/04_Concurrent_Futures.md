# Concurrent Futures: High-Level Executors

The `threading` and `multiprocessing` modules are powerful, but managing many threads or processes can be cumbersome. 
The [`concurrent.futures`](https://docs.python.org/3/library/concurrent.futures.html) module, available since Python 3.2, provides a much higher-level, modern interface for this.

It introduces the concept of an **Executor**, which manages a pool of workers (either threads or processes) and runs tasks you submit to it. You don't have to create or manage the workers yourself.

The two main classes are:
- `ThreadPoolExecutor`: An Executor that uses a pool of threads. Perfect for I/O-bound tasks.
- `ProcessPoolExecutor`: An Executor that uses a pool of processes. The best choice for CPU-bound tasks.

### The Restaurant Analogy for Executors

The restaurant owner is now a General Manager. They don't want to deal with hiring individual chefs or waiters.
- They contract a **staffing agency** (the Executor).
- When they need a complex dish made, they send the recipe to the "Chef Agency" (`ProcessPoolExecutor`), which handles assigning a chef to the job.
- When they need many tables served, they send the orders to the "Waiter Agency" (`ThreadPoolExecutor`), which handles assigning waiters.

The General Manager doesn't care which specific chef or waiter does the job. They just submit the task and get a **ticket** (a `Future` object) that they can check later to get the result.

### Example: Using `ThreadPoolExecutor`

Notice how simple the code is. We can `map` a function over a list of items, and the executor handles running them in parallel using threads.

```python
import concurrent.futures
import time

URLS = ['http://example.com', 'http://example.org', 'http://example.net']

def download_url(url):
    # In a real scenario, this would use requests.get(url)
    print(f"Downloading {url}")
    time.sleep(1) # Simulate network delay
    return f"Finished {url}"

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    # The map function is similar to the built-in map()
    # It runs the function for each item in the list on a separate thread
    results = executor.map(download_url, URLS)

    for result in results:
        print(result)
```

To switch this to use processes for a CPU-bound task, you would just change one line:
`with concurrent.futures.ProcessPoolExecutor() as executor:`

### Example: Using `ProcessPoolExecutor`

For CPU-bound tasks, `ProcessPoolExecutor` is the ideal choice as it bypasses the Global Interpreter Lock (GIL) by running tasks in separate processes.

```python
import concurrent.futures
# We need os.getpid() to show different processes
import os


def cpu_bound_task(n):
    """Simulates a CPU-bound calculation."""
    print(f"Processing {n} in process {os.getpid()}")
    sum_val = 0
    for i in range(n * 100000): # Make it computationally intensive
        sum_val += i
    return f"Finished {n} with sum {sum_val}"

numbers_to_process = [100, 150, 120, 180, 110]

with concurrent.futures.ProcessPoolExecutor(max_workers=3) as executor:
    # map is excellent for applying a function to a list of inputs
    results = executor.map(cpu_bound_task, numbers_to_process)

    for result in results:
        print(result)
```

This example clearly shows that different process IDs (PIDs) are used for each task, demonstrating true parallel execution for CPU-bound work.

### The `Future` Object
When you submit a single task with `executor.submit()`, you get a `Future` object back immediately. This object represents the pending work. You can check if it's done (`.done()`) or ask for the result (`.result()`). Asking for the result will block until the task is complete.

### Advantages of `concurrent.futures`
- **Simple API:** Much easier to use than the lower-level `threading` and `multiprocessing` modules.
- **Flexible:** Easily switch between threads and processes by changing the Executor class.
- **Modern:** The recommended way to do thread and process-based parallelism in modern Python.

### Disadvantages
- **Less Control:** You have less fine-grained control over the individual threads or processes compared to the base modules.

### Best Usage
For most common use cases involving I/O-bound or CPU-bound parallelism, `concurrent.futures` should be your first choice. It hits the sweet spot between power and ease of use.

---
[**Previous: Multiprocessing**](./03_Multiprocessing.md) | [**Next: Asyncio**](./05_Asyncio.md) | [**Back to Main Menu**](../README.md)
