# Threading

The [`threading`](https://docs.python.org/3/library/threading.html) module in Python allows you to create and manage threads. It is part of Python's **standard library** — no installation required, just `import threading`.

> **Standard library modules** ship with every Python installation. You can use them immediately without `pip install`. Other standard library modules you'll encounter in this course: `multiprocessing`, `concurrent.futures`, `asyncio`, `queue`, `time`, `os`.

Threading is Python's primary tool for achieving **concurrency** — not parallelism. Due to the GIL, multiple threads cannot execute Python bytecode simultaneously. However, the GIL **is released during I/O waits**, which is precisely what makes threading valuable: while one thread is blocked waiting for a network response, a database query, or a file read, other threads can run.

> **Threading = concurrency for I/O-bound tasks.** If your bottleneck is CPU computation, use `multiprocessing` instead.

A thread is a lightweight unit of execution that lives inside a process and shares its memory space. Multiple threads can be alive simultaneously — all making progress by taking turns during each other's waiting periods.

---

### How Threading Achieves Concurrency

Without threading, I/O-bound tasks execute **sequentially** — each task blocks the program while it waits:

```mermaid
gantt
    title Sequential execution (no threading) — total time: ~9s
    dateFormat x
    axisFormat %%ss

    section Main Thread
    Task 1 (3s I/O wait)   : done,   t1, 0, 300
    Task 2 (3s I/O wait)   : done,   t2, 300, 600
    Task 3 (3s I/O wait)   : done,   t3, 600, 900
```

With threading, the GIL is released during each I/O wait, allowing threads to **overlap their waiting periods**:

```mermaid
gantt
    title Concurrent execution (threading) — total time: ~3s
    dateFormat x
    axisFormat %%ss

    section Thread 1
    I/O wait (3s)   : active, t1, 0, 300

    section Thread 2
    I/O wait (3s)   : active, t2, 0, 300

    section Thread 3
    I/O wait (3s)   : active, t3, 0, 300
```

All three threads are alive at the same time. None of them are executing Python bytecode simultaneously — but they are all **waiting simultaneously**, which is the key insight. The total wall-clock time collapses from 9s to ~3s.

> 💡 This is **concurrency** — not parallelism. The CPU is not doing three things at once; the *waiting* is happening at once.

#### Timed example: sequential vs. concurrent

```python
import threading
import time

URLs = ["api.example.com", "api.data.com", "api.service.com"]

def fetch(url):
    """Simulates a 2-second network request."""
    time.sleep(2)
    print(f"  ✅ Response from {url}")

# --- Sequential ---
start = time.perf_counter()
for url in URLs:
    fetch(url)
print(f"Sequential: {time.perf_counter() - start:.1f}s")   # ~6.0s

# --- Concurrent (threading) ---
start = time.perf_counter()
threads = [threading.Thread(target=fetch, args=(url,)) for url in URLs]
for t in threads: t.start()
for t in threads: t.join()
print(f"Concurrent: {time.perf_counter() - start:.1f}s")   # ~2.0s
```

```
Sequential: 6.0s
Concurrent: 2.0s   ← 3× faster, same single CPU core
```

> The speedup comes entirely from **overlapping the waiting**, not from running faster computations. This is concurrency, not parallelism.

---

### The Restaurant Analogy for Threading

A single chef (the process) needs to prepare a multi-course meal. The tasks include:
1.  Boil water for pasta (I/O-bound - waiting for heat).
2.  Chop vegetables for a salad (CPU-bound).
3.  Wait for a cake to bake in the oven (I/O-bound - waiting for time).

With threading, the chef can start boiling the water, and instead of staring at the pot, they can immediately switch to chopping vegetables. When the water boils, a little bell dings, and the chef can switch back to putting the pasta in. Then, while the pasta cooks, they can go back to chopping.

The chef is still only one person doing one thing at a time, but they are using the "waiting" periods productively.

### Example: Basic Threading

Here's how you would create and run a simple thread.

```python
import threading
import time

def worker(name):
    print(f"Thread {name}: starting")
    time.sleep(2) # Simulate an I/O-bound task like a network request
    print(f"Thread {name}: finishing")

# Create a thread
my_thread = threading.Thread(target=worker, args=("HTTP-Downloader",))

# Start the thread
my_thread.start()

print("Main thread: continuing to run while the worker is busy")

# Wait for the thread to finish its work
my_thread.join()

print("Main thread: worker has finished.")
```

---

### Race Conditions

A **race condition** occurs when two or more threads access shared data at the same time, and the final result depends on the **unpredictable order** in which the threads are scheduled. The program produces different — and often wrong — results on each run.

- Threads share the **same memory space** within a process, which makes communication easy but also dangerous.
- Even a simple operation like `counter += 1` is **not atomic** — it compiles to multiple bytecode instructions (read → add → write), and the OS can switch threads between any of them.
- The GIL reduces the risk of crashes caused by concurrent object access, but it does **not** protect against logical race conditions in compound operations.
- Race conditions are **non-deterministic**: the bug may appear rarely, making them notoriously hard to reproduce and debug.

#### Demonstrating the problem

```python
import threading

counter = 0

def increment(n):
    global counter
    for _ in range(n):
        counter += 1   # Read → add → write: NOT atomic, thread can be interrupted between steps

threads = [threading.Thread(target=increment, args=(100_000,)) for _ in range(10)]
for t in threads: t.start()
for t in threads: t.join()

print(counter)   # Expected: 1_000_000 — Actual: some lower, unpredictable number
```

> The final value of `counter` will almost never be 1,000,000. Each thread reads a stale value, increments it, and writes it back — overwriting another thread's work.

#### The fix: `threading.Lock`

A **lock** (mutex) ensures that only one thread can execute a critical section at a time. Other threads block at the lock until it is released.

```python
import threading

counter = 0
lock = threading.Lock()

def increment(n):
    global counter
    for _ in range(n):
        with lock:         # Only one thread enters this block at a time
            counter += 1   # Now atomic from other threads' perspective

threads = [threading.Thread(target=increment, args=(100_000,)) for _ in range(10)]
for t in threads: t.start()
for t in threads: t.join()

print(counter)   # Always 1_000_000 ✅
```

> ⚠️ **Overhead**: locks introduce **serialisation** — threads queue up at the lock, partially defeating the purpose of threading. Keep critical sections as small as possible.

#### Other synchronisation primitives

Python's `threading` module provides several tools beyond `Lock`:

| Primitive | Purpose |
|---|---|
| `threading.Lock` | Mutual exclusion — only one thread at a time |
| `threading.RLock` | Re-entrant lock — same thread can acquire it multiple times (useful in recursive code) |
| `threading.Semaphore` | Limit access to a resource to *N* threads simultaneously (e.g. max 5 DB connections) |
| `threading.Event` | One thread signals an event, others wait for it |
| `threading.Condition` | Combined lock + notification — threads wait until a condition is met |
| `queue.Queue` | Thread-safe queue — the preferred way to pass data between threads without manual locking |

#### Best practice: prefer `queue.Queue` over shared variables

Instead of sharing mutable state and manually locking it, pass data between threads through a queue. The queue handles all synchronisation internally.

```python
import threading
import queue

work_queue = queue.Queue()
results = queue.Queue()

def worker():
    while True:
        item = work_queue.get()
        if item is None:           # Poison pill — signal to stop
            break
        results.put(item * 2)      # No lock needed: Queue is thread-safe
        work_queue.task_done()

threads = [threading.Thread(target=worker) for _ in range(4)]
for t in threads: t.start()

for i in range(20):
    work_queue.put(i)

work_queue.join()                  # Block until all items are processed
for _ in threads: work_queue.put(None)   # Send stop signals
for t in threads: t.join()
```

---

### Advantages of Threading
- **Good for I/O-bound tasks:** Massively improves application responsiveness.
- **Shared Memory:** Threads within the same process share memory, making it easy to pass data between them (though this requires careful management with locks to prevent race conditions).
- **Lightweight:** Threads consume fewer resources than full processes.

### Disadvantages of Threading
- **GIL Limitation:** Not suitable for CPU-bound tasks. You won't see a performance increase on a multi-core CPU for heavy computations.
- **Race Conditions:** Shared memory can be dangerous. If two threads try to modify the same variable at the same time, you can get unexpected results. This requires using synchronization primitives like `threading.Lock`.

### Best Usage
Use `threading` when your application needs to handle multiple I/O operations concurrently, such as:
- Downloading multiple files from the internet.
- Querying multiple APIs.
- Reading from or writing to numerous files on disk.

---
[**Previous: The GIL**](./01_The_GIL.md) | [**Next: Multiprocessing**](./03_Multiprocessing.md) | [**Back to Main Menu**](../README.md)
