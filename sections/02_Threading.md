# Threading

The [`threading`](https://docs.python.org/3/library/threading.html) module in Python allows you to create and manage threads. As we learned, due to the GIL, threads are best suited for **I/O-bound** tasks.

A thread is like a smaller, lightweight sub-process. Multiple threads can exist within a single process and share the same memory space.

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
