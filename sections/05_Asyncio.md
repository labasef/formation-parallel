# Async I/O: `async` and `await`

Async I/O (or `asyncio`) is a different approach to concurrency. The [`asyncio`](https://docs.python.org/3/library/asyncio.html) module was introduced in **Python 3.4** (PEP 3156), and the `async`/`await` syntax that makes it ergonomic was added in **Python 3.5** (PEP 492).

Unlike threading, which uses pre-emptive multitasking (the OS decides when to switch tasks), `asyncio` uses **cooperative multitasking**.

This means the tasks have to cooperate by explicitly announcing when they are going to wait for something. This is done with the `async` and `await` keywords.

`asyncio` runs on a single thread in an **event loop**.

### Quick Comparison: Asyncio vs Threading vs Multiprocessing

Before diving deeper, here's a quick contrast of how asyncio compares to the other main approaches:

| **Aspect** | **Asyncio** | **Threading** | **Multiprocessing** |
|---|---|---|---|
| **Threads/Processes** | 1 thread | Multiple threads | Multiple processes |
| **Execution Model** | Cooperative (coroutines yield) | Preemptive (OS switches) | Preemptive (OS switches) |
| **True Parallelism** | No (single-threaded) | No (GIL) | Yes |
| **Concurrency** | Yes (many I/O ops) | Yes | Yes |
| **Context Switch Overhead** | Very low | Low | High |

**Key Insight:** Asyncio achieves high concurrency with minimal overhead because everything runs in a single thread with cooperative task switching. No OS context switching means less CPU wasted on switching between tasks.

### The Event Loop

The event loop is the heart of every `asyncio` application. It is a **queue-based scheduler** that manages multiple queues and actively decides which task runs next. Here's how it works:

1. **Maintains two queues:** A *ready* queue (tasks that can run right now) and a *waiting* queue (tasks paused at `await` points).
2. **Picks a ready task** and executes it until it hits an `await` expression.
3. **Moves the task to the waiting queue** and registers what it is waiting for (a network response, a timer, a file read, etc.).
4. **Polls the operating system** (using `epoll` on Linux, `kqueue` on macOS, etc.) to see which I/O operations have completed.
5. **Moves completed tasks back to the ready queue** so they can resume.
6. **Repeats** from step 2.

The key distinction: the event loop doesn't just hold tasks in a queue — it actively **manages transitions** between queues based on I/O events. When a task's I/O is ready, the loop automatically moves it back to the ready queue so it can resume.

Because the loop is single-threaded, only one task is ever *executing* at a time — but many tasks can be *alive* and waiting concurrently. The overhead of switching between them is tiny compared to OS thread context-switches.

You typically interact with the event loop through the high-level `asyncio.run()` entry point (Python 3.7+), which creates a fresh loop, runs your top-level coroutine to completion, and then closes the loop.

```python
import asyncio

async def main():
    print("Hello from the event loop!")

asyncio.run(main())  # creates the loop, runs main(), closes the loop
```

### Coroutines

A **coroutine** is a function defined with the `async` keyword. Unlike a regular function, a coroutine doesn't execute immediately when you call it — instead, it returns a *coroutine object* that the event loop can later resume and pause.

```python
async def fetch_data():
    # This is a coroutine
    await some_io_operation()
    return result
```

When you call `fetch_data()`, you don't get the result directly. You get a coroutine object:

```python
coro = fetch_data()  # Returns a coroutine object, doesn't execute yet
result = await coro  # Now the event loop executes it
```

Coroutines are **lazy** — they don't do any work until the event loop explicitly runs them. This is what enables the event loop to interleave many tasks efficiently: it can pick up one coroutine, run it until the first `await`, then pick up another one.

The `await` keyword can only be used inside `async` functions (i.e., coroutines). It tells the event loop: "pause this coroutine here and let other tasks run until the operation I'm waiting for is complete."

### The Restaurant Analogy for Asyncio

Think of a single, hyper-efficient chef who is also the waiter.
1.  A customer places an order (Task 1). The chef takes the order, goes to the kitchen, and puts a pot of soup on the stove to boil. This is an `await` point. Instead of waiting, they immediately go back to the dining room.
2.  Another customer places an order (Task 2). The chef takes it, goes to the kitchen, and puts a steak on the grill. This is another `await` point.
3.  The pot of water starts whistling. The event loop notifies the chef. The chef goes back to the first task and adds the pasta.
4.  The steak starts sizzling, ready to be flipped. The event loop notifies the chef, who flips the steak.

The chef (the single thread) is never idle. It's always reacting to the next available event. This model can handle an enormous number of concurrent I/O operations with very little overhead.

### Example: Basic `asyncio`

```python
import asyncio
import time

async def cook_steak():
    print("Starting to cook steak...")
    # 'await' tells the event loop that this task is pausing
    # and other tasks can run.
    await asyncio.sleep(1) # Simulate waiting for steak to cook
    print("Steak is ready!")
    return "Steak"

async def prepare_soup():
    print("Starting to prepare soup...")
    await asyncio.sleep(3) # Simulate boiling water for soup
    print("Soup is ready!")
    return "Tomato Soup"

async def main():
    # asyncio.gather() runs multiple awaitable tasks concurrently
    start_time = time.time()
    results = await asyncio.gather(
        prepare_soup(),
        cook_steak()
    )
    end_time = time.time()
    print(f"Dinner is served: {results[0]} with {results[1]}")
    print(f"Finished in {end_time - start_time:.2f} seconds")


# In Python 3.7+
asyncio.run(main())
```
If run sequentially, this would take 3 + 1 = 4 seconds. With `asyncio`, it will take just over 3 seconds, because the sauce is prepared while the water is boiling.

### Advantages of `asyncio`
- **Extremely Efficient:** Can handle thousands of concurrent connections with minimal memory overhead because it doesn't create new threads.
- **Explicit:** The `await` keyword makes it very clear where concurrency hand-offs occur.
- **No Race Conditions (mostly):** Since it runs on a single thread, you don't have to worry about race conditions between tasks.

### Disadvantages
- **Mental Model:** Can be harder to grasp than threading. The entire call stack must use `async/await`.
- **CPU-Bound Limitation:** Just like threading, it does not solve the CPU-bound problem as it runs on a single thread. A long-running CPU-bound task will block the entire event loop.

### Best Usage
Use `asyncio` when you have a very high number of I/O-bound tasks, especially in network applications:
- Web servers and clients.
- Database connection libraries.
- Chat applications and streaming services.

---
[**Previous: Concurrent Futures**](./04_Concurrent_Futures.md) | [**Next: Third-Party Libraries**](./06_Third_Party_Libraries.md) | [**Back to Main Menu**](../README.md)
