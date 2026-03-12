# Introduction: Concurrency vs. Parallelism

Let's understand the fundamental concepts that define how we run code. These terms are often confused, but they have precise meanings:

## Core Concepts

### Building Blocks: Core, Process, Thread, Task

Before understanding concurrency and parallelism, it's important to understand the four fundamental building blocks involved:

#### Core
A **core** is a physical processing unit inside your CPU. It is the hardware that actually executes instructions.

- A modern CPU typically has multiple cores (2, 4, 8, 16, or more).
- Each core can execute one instruction at a time.
- More cores = more tasks can run **truly simultaneously**.
- You can check how many cores your machine has with:
  ```python
  import os
  print(os.cpu_count())  # Returns the number of logical CPU cores
  ```

#### Process
A **process** is an instance of a running program. When you run a Python script, the OS creates a process for it.

- Each process has its own **isolated memory space** — processes cannot directly access each other's memory.
- Each process has its own **Python interpreter** (and therefore its own GIL).
- Processes are **heavyweight** — creating one takes time and memory.
- Communication between processes requires explicit mechanisms (queues, pipes, shared memory).
- Example: Opening two separate terminal windows and running two Python scripts = two separate processes.

#### Thread
A **thread** is the smallest unit of execution *within* a process. A process can contain multiple threads.

- All threads within a process **share the same memory space** — they can read and write the same variables.
- Threads are **lightweight** — faster to create and switch between than processes.
- Shared memory makes communication easy, but introduces risks like **race conditions** (two threads modifying the same data simultaneously).
- In Python, all threads of a process share the same GIL.

#### Task
A **task** is a unit of work to be executed. It is a more abstract concept than a thread or process — it describes *what* needs to be done, not *how* it is executed.

- A task can be run on a thread, a process, or a coroutine depending on the execution model.
- In Python's `concurrent.futures`, a task is a callable submitted to an `Executor`.
- In Python's `asyncio`, a **Task** is a coroutine wrapped and scheduled by the event loop.
- Tasks are the highest-level abstraction: you define the work, and the scheduler decides how and when to run it.

**Relationship summary:**

```mermaid
graph TD
    CPU["🖥️ CPU"]
    C1["⚙️ Core 1"]
    C2["⚙️ Core 2"]

    OS["🖥️ Operating System"]
    PA["📦 Process A\ne.g. your Python script"]
    PB["📦 Process B\ne.g. another Python script"]

    T1["🧵 Thread 1\nmain thread"]
    T2["🧵 Thread 2"]
    T3["🧵 Thread 3"]
    TB1["🧵 Thread 1\nmain thread"]

    TK1["✅ Task 1"]
    TK2["✅ Task 2"]
    TK3["✅ Task 3\ne.g. asyncio coroutines"]
    TK4["✅ Task 4"]

    CPU --> C1
    CPU --> C2

    OS --> PA
    OS --> PB

    PA --> T1
    PA --> T2
    PA --> T3
    PB --> TB1

    T1 --> TK1
    T1 --> TK2
    T1 --> TK3
    T2 --> TK4

    style CPU fill:#f0f0f0
    style C1 fill:#fff3e0
    style C2 fill:#fff3e0
    style OS fill:#f0f0f0
    style PA fill:#e1f5ff
    style PB fill:#e1f5ff
    style T1 fill:#e8f5e9
    style T2 fill:#e8f5e9
    style T3 fill:#e8f5e9
    style TB1 fill:#e8f5e9
    style TK1 fill:#f3e5f5
    style TK2 fill:#f3e5f5
    style TK3 fill:#f3e5f5
    style TK4 fill:#f3e5f5
```

> 💡 A process **always** has at least one thread (the main thread). A thread can run one or many tasks depending on the execution model.

### Sequential vs. Concurrency vs. Parallelism

- **Sequential**: Single tasks are run one after another, strictly in order. Each task must complete before the next one starts. Only one task is executing at any moment in time.
  
- **Concurrency**: Multiple tasks overlap in time and make progress together. However, they don't necessarily run *simultaneously* — they're interleaved, with the scheduler switching between them. Many tasks can be *alive* at once, but only one is executing at any given moment.

- **Parallelism**: Multiple tasks run *truly simultaneously* on different CPU cores or processors. This requires multiple threads or processes. This is the opposite of sequential execution.

### Threads: Single vs. Multiple

- **Single-threaded**: Code runs on one thread. The scheduler can still achieve concurrency through context switching (for I/O waits), but there's no true parallelism.

- **Multi-threaded**: Code runs on multiple threads, potentially on different CPU cores. This enables true parallelism (for CPU-bound work) or better concurrency (for I/O-bound work).
  
  ⚠️ **Python Disclaimer**: Due to Python's Global Interpreter Lock (GIL), multiple threads in Python **cannot achieve true parallelism for CPU-bound tasks**, even though they run on multiple threads. The GIL ensures only one thread can execute Python bytecode at a time. For true parallelism in Python, you need **multiprocessing** (separate processes) instead. Threading in Python is still valuable for I/O-bound tasks, where the GIL is released during I/O waits.

### Single-Core vs. Multi-Core

The hardware itself also plays a crucial role in concurrency and parallelism:

- **Single-Core**: A CPU with only one core can only execute one instruction at a time. It **cannot achieve true parallelism**. However, it can still achieve **concurrency** through rapid task switching (context switching). The OS scheduler rapidly alternates between tasks, creating the illusion of parallelism, but only one task actually executes at any moment.

- **Multi-Core**: A CPU with multiple cores can execute multiple instructions *simultaneously*, one per core. This enables **true parallelism** — different tasks can run on different cores at the exact same time. Multi-core systems also benefit from concurrency, where the OS can distribute many threads across available cores.

**Key Insight**: True parallelism requires both:
1. **Multiple cores** (at the hardware level)
2. **Multiple threads or processes** (at the software level)

Without multiple cores, you can only get concurrency, not parallelism. Without multiple threads/processes, you can't take advantage of multiple cores.

### Single-Process vs. Multi-Process

A **process** is an instance of a running program. It has its own memory space, its own resources, and its own Python interpreter (and therefore its own GIL).

- **Single-Process**: All code runs within one process, sharing the same memory space. Threads within a single process share memory, which makes communication easy but introduces risks like race conditions. In Python, a single process is limited by the GIL — no matter how many threads you create, only one can execute Python bytecode at a time.

- **Multi-Process**: Multiple independent processes run simultaneously, each with its own memory space and its own GIL. Since they don't share a GIL, they can achieve **true parallelism** on multi-core systems. However, since they don't share memory, communicating between processes requires explicit inter-process communication (IPC) mechanisms like queues or pipes.

  ⚠️ **Python Note**: This is the standard way to achieve true parallelism in Python. The `multiprocessing` module creates separate processes, each with its own interpreter, bypassing the GIL entirely.

**Summary of what you can combine:**

| | **Single-Process** | **Multi-Process** |
|---|---|---|
| **Single-threaded** | Sequential or async concurrency (asyncio) | N/A |
| **Multi-threaded** | Concurrent (I/O-bound), no true parallelism (GIL) | True parallelism (CPU-bound) |

## The Restaurant Analogy

Think of a restaurant kitchen. There are three ways it can operate:

**Sequential (Single-threaded, No Concurrency):** The chef cooks one dish at a time, from start to finish, never switching tasks. First the soup, then the steak, then the dessert. Each dish is completed before work on the next one begins. This is slow and inefficient.

**Concurrency (Single-threaded with I/O):** The chef is cooking soup and a steak. They start the soup on the stove, and while it simmers (a waiting period with no work needed), they start preparing the steak. They switch between the two tasks intelligently, making progress on both without one task blocking the other. Only one task is actively being worked on at any moment, but they overlap in time. This is concurrency.

**Parallelism (Multi-threaded):** The restaurant hires a second chef. Now, one chef can focus entirely on the soup, and the other can focus entirely on the steak. The two tasks are running *simultaneously* on different resources. This is parallelism — the true opposite of sequential execution.

In Python, we can achieve both concurrency and parallelism, but it's crucial to know which one you need.

### Comparison: Sequential vs. Concurrency vs. Parallelism

| **Aspect** | **Sequential** | **Concurrency** | **Parallelism** |
|---|---|---|---|
| **How Many Tasks Run at Once?** | 1 | Interleaved (one at a time) | Multiple (simultaneous) |
| **Threads/Processes** | 1 thread | 1 or more threads | Multiple threads/processes |
| **Hardware Required** | 1 core (sufficient) | 1 core (or multi-core) | **Multi-core (required)** |
| **True Simultaneous Execution?** | No | No | **Yes** |
| **Overhead** | Minimal | Low | High |
| **Best For** | Simple scripts | I/O-bound tasks | CPU-bound tasks |
| **Restaurant Example** | Chef cooks one dish completely, then starts the next | Chef switches between soup and steak while soup simmers | Two chefs each cook independently |

The key distinction: **Sequential is the opposite of parallelism.** Concurrency lies in the middle — multiple tasks making progress together, but not necessarily in true parallel.

### When to Use What?

- **I/O-Bound Tasks**: These are tasks that spend most of their time **waiting** for something external, like a network request to complete, a file to be read from a disk, or a database query to return. The chef waiting for the soup to simmer is an I/O-bound task. **Concurrency** is perfect for these.

- **CPU-Bound Tasks**: These are tasks that spend their time doing **intense calculations**. They require the full attention of the CPU. A chef performing a very complex, non-stop chopping technique is a CPU-bound task. **Parallelism** is what you need here to improve speed.

Understanding this distinction is the key to choosing the right tool for the job.

---
[**Next: The Global Interpreter Lock (GIL)**](./01_The_GIL.md) | [**Back to Main Menu**](../README.md)
