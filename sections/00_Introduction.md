# Introduction: Concurrency vs. Parallelism

Let's understand the fundamental concepts that define how we run code. These terms are often confused, but they have precise meanings:

> **Key concepts in this section**: Sequential, Concurrency, Parallelism, Distributed, Synchronous, Asynchronous, I/O-Bound, CPU-Bound, Single-thread, Multi-thread, Single-core, Multi-core, Cluster.

## Core Concepts

### Building Blocks: Cluster, Machine, Core, Process, Thread, Task

Before understanding concurrency and parallelism, it's important to understand the six fundamental building blocks involved. They split cleanly into two layers:

| Layer | Building Blocks | Who manages it? |
|---|---|---|
| **Hardware** | Cluster, Machine, Core | Physical silicon — the CPU manufacturer, your data centre & your computer |
| **Software** | Process, Thread, Task | The Operating System and your program |

---

#### Hardware

#### Cluster
A **cluster** is a group of machines (nodes) connected over a network and working together as a single system. It is the top-level hardware unit in distributed computing.

- A cluster can contain from a handful to thousands of machines.
- The machines in a cluster coordinate work through a **scheduler** or **orchestrator** (e.g. Kubernetes, YARN, Dask scheduler, Ray head node).
- From the outside, a cluster often looks like one big computer — you submit a job, the cluster figures out how to split and run it across its nodes.
- Clusters are the foundation of cloud computing (AWS, GCP, Azure) and big-data platforms (Spark, Dask distributed).

> 💡 **Hierarchy**: Cluster → Machines → CPUs → Cores. Each level adds more computing power, but also more communication overhead.

#### Machine
A **machine** (or **node**) is a physical or virtual computer — it is the top-level unit of hardware. Everything else (cores, processes, threads, tasks) lives inside a machine.

- In a **local** context, your laptop or desktop is a single machine.
- In a **distributed** context (e.g. a cloud cluster), multiple machines work together over a network.
- Each machine has its own CPU, memory, disk, and operating system.
- Machines do **not** share memory with each other — communication happens via the network.

> 💡 Scaling *within* a machine = concurrency/parallelism. Scaling *across* machines = distributed computing.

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

---

#### Software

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
    CL["🏢 Cluster\ne.g. a cloud cluster or HPC farm"]

    M["🖥️ Machine A\ne.g. your laptop or a cloud node"]
    MB["🖥️ Machine B\nanother node in the cluster"]

    CPU["🔲 CPU"]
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

    CL --> M
    CL --> MB

    M --> CPU
    M --> OS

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

    style CL fill:#ffd6d6
    style M fill:#fce4ec
    style MB fill:#fce4ec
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

> A process **always** has at least one thread (the main thread). A thread can run one or many tasks depending on the execution model.

#### Single-Core vs. Multi-Core

The hardware itself also plays a crucial role in concurrency and parallelism:

- **Single-Core**: A CPU with only one core can only execute one instruction at a time. It **cannot achieve true parallelism**. However, it can still achieve **concurrency** through rapid task switching (context switching). The OS scheduler rapidly alternates between tasks, creating the illusion of parallelism, but only one task actually executes at any moment.

- **Multi-Core**: A CPU with multiple cores can execute multiple instructions *simultaneously*, one per core. This enables **true parallelism** — different tasks can run on different cores at the exact same time. Multi-core systems also benefit from concurrency, where the OS can distribute many threads across available cores.

**Key Insight**: True parallelism requires both:
1. **Multiple cores** (at the hardware level)
2. **Multiple threads or processes** (at the software level)

Without multiple cores, you can only get concurrency, not parallelism. Without multiple threads/processes, you can't take advantage of multiple cores.

---

### Synchronous vs. Asynchronous

These two terms describe **how a program handles waiting** — they are orthogonal to, but closely related to, concurrency and parallelism:

#### Synchronous
A call is synchronous when the caller **blocks and waits** for the operation to complete before moving on to the next instruction.

- The thread is **frozen** for the duration of the call — it cannot do anything else.
- Execution is **predictable and linear**: line 1 finishes, then line 2 starts, and so on.
- **No special syntax** required — plain Python function calls are synchronous by default.
- Easy to read and debug, but **wastes time** whenever the program is waiting for I/O.
- Blocking calls include: `time.sleep()`, `open()`, `requests.get()`, any database query without an async driver.


#### Asynchronous
A call is asynchronous when the caller **does not block** — it starts the operation and immediately moves on.

- The caller **suspends itself** at an `await` point and hands control back to the scheduler.
- The thread is **freed** to run other tasks while waiting — this is the key to single-threaded concurrency.
- The suspended call **resumes automatically** when the result is ready (e.g. the network response arrives).
- Requires **explicit syntax**: `async def` to define a coroutine, `await` to suspend it.
- Non-blocking calls include: `asyncio.sleep()`, `aiohttp.get()`, any `async`-compatible database driver.
- Does **not** make CPU-bound work faster — only helps when there is genuine waiting involved.
- Can be achieved in **two different ways**:
  - **Single-threaded async** (`asyncio`): one thread runs an event loop that switches between coroutines at `await` points. No OS thread overhead, very low context-switch cost. This is Python's native async model.
  - **Multi-threaded async**: multiple threads each run blocking I/O, but are managed asynchronously from the caller's perspective (e.g. `concurrent.futures.ThreadPoolExecutor` with `asyncio.run_in_executor`). The caller does not block, but under the hood real threads are doing the waiting. Useful when integrating with libraries that have no native async support.


#### Key relationships

| | **Synchronous** | **Asynchronous** |
|---|---|---|
| **Waiting behaviour** | Caller blocks until done | Caller continues; resumes later |
| **Thread usage** | Ties up the thread | Single-threaded (`asyncio`) or multi-threaded (`ThreadPoolExecutor`) |
| **Concurrency** | Requires multiple threads/processes | Possible on a single thread, or across threads |
| **Python mechanisms** | Regular function calls, `time.sleep` | `asyncio`, `await`, coroutines, `run_in_executor` |
| **Analogy** | Chef waits by the stove doing nothing | Chef starts the soup and goes to chop vegetables |

> 💡 **Synchronous ≠ Sequential** and **Asynchronous ≠ Parallel**. You can run async code on a single thread (no parallelism), and you can run synchronous code in parallel (multiple processes each blocking independently). Asynchronous programming is a technique to achieve **concurrency without multiple threads**.

---

### Computation models
### Sequential vs. Concurrency vs. Parallelism vs. Distributed

These four models describe **how tasks are scheduled and executed** across the available hardware. They are ordered by increasing complexity and power.

| Model | Tasks alive | Tasks executing | Hardware needed |
|---|---|---|---|
| Sequential | 1 | 1 | 1 core, 1 machine |
| Concurrency | Many | 1 at a time | 1+ core, 1 machine |
| Parallelism | Many | Many simultaneously | Multiple cores, 1 machine |
| Distributed | Many | Many simultaneously | Multiple machines |

---

#### Sequential

In the **sequential** model, tasks are executed one after another in a strict, linear order. A task must fully complete before the next one starts.

- Only one task is ever executing at any moment.
- Simple to reason about: no race conditions, no synchronisation needed.
- **Synchronous by nature** — every call blocks until it returns.
- Python code is sequential by default.

> 🍽️ *The chef cooks the soup completely, then starts the steak.*

---

#### Concurrency

In the **concurrent** model, multiple tasks are alive and making progress at the same time — but they are **interleaved**, not truly simultaneous. The scheduler (OS or event loop) switches between tasks, typically when one task is waiting (e.g. for I/O).

- Many tasks can be in-flight at once, but only one runs at any given instant.
- Does **not** require multiple cores — a single core can run concurrent tasks.
- Unlocked by **asynchronous** programming: a task voluntarily yields control while waiting, letting another task run.
- Best for **I/O-bound work**: network requests, file reads, database queries.

> 🍽️ *The chef starts the soup, and while it simmers, prepares the steak — switching intelligently between the two.*

⚠️ **Python**: achievable with `asyncio` (single thread, cooperative) or `threading` (multiple threads, preemptive).

---

#### Parallelism

In the **parallel** model, multiple tasks run **truly simultaneously** on different CPU cores. Unlike concurrency, there is no interleaving — multiple tasks are literally executing at the same instant.

- Requires **multiple cores** (hardware) and **multiple threads or processes** (software).
- Not limited by waiting — useful even when tasks are always busy.
- Best for **CPU-bound work**: number crunching, image processing, machine learning training.

> 🍽️ *The restaurant hires a second chef. Both cook simultaneously on different dishes.*

⚠️ **Python**: threads **cannot** achieve true parallelism due to the GIL. Use `multiprocessing` or `concurrent.futures.ProcessPoolExecutor` instead.

---

#### Distributed

In the **distributed** model, tasks are spread across **multiple machines** connected over a network. Each machine runs its own processes and contributes its own CPU, memory, and storage. Distributed computing is an extension of parallelism — but where parallelism is bounded by the cores in one machine, distributed computing scales horizontally across an entire cluster.

- Each machine has its own memory — data must be explicitly sent over the network.
- Requires a **scheduler/orchestrator** to coordinate work (e.g. Dask scheduler, Ray head node, Kubernetes).
- Introduces the highest overhead: network latency, serialisation, fault tolerance.
- Necessary when the data or computation **cannot fit on a single machine**.

> 🍽️ *The restaurant opens a second branch across town. Two separate kitchens work simultaneously, each with their own chef and ingredients.*

⚠️ **Python libraries**: `Dask`, `Ray`, `Celery`, `PySpark`. The main cost is **communication overhead** — serialisation + network latency.

---

### Tasks: I/O-Bound vs. CPU-Bound

Understanding what kind of work your task does is fundamental to choosing the right concurrency tool. All tasks fall into one of two categories:

#### I/O-Bound Tasks

A task is **I/O-bound** when it spends most of its time **waiting** for something external to the CPU:

- Waiting for a network response (`requests.get()`, API calls)
- Waiting for a file to be read from or written to disk
- Waiting for a database query to return
- Waiting for user input

The CPU is mostly **idle** during these waits — it has nothing to compute, it is just sitting there. This is where **concurrency** shines: while one task is waiting, the scheduler can run another task and make progress elsewhere.

> 💡 **The chef analogy**: The soup is simmering (I/O wait). The chef doesn't stand and stare — they go prepare the salad. The CPU is the chef; the simmering is the I/O.

**Best tools in Python**: `asyncio`, `threading`, `concurrent.futures.ThreadPoolExecutor`

---

#### CPU-Bound Tasks

A task is **CPU-bound** when it spends most of its time **doing computation** — the CPU is always busy and never waiting:

- Mathematical calculations (matrix multiplication, simulations)
- Image or video processing
- Training a machine learning model
- Compressing or encrypting data
- Parsing large datasets

The CPU is **fully occupied** — there is no idle time to fill with other work. Concurrency provides no benefit here; you need **true parallelism** to split the work across multiple cores.

> 💡 **The chef analogy**: The chef is non-stop chopping 10 kg of onions. No waiting, no breaks. The only way to finish faster is to hire a second chef.

**Best tools in Python**: `multiprocessing`, `concurrent.futures.ProcessPoolExecutor`, `Dask`, `Ray`

> ⚠️ **Note on NumPy and similar libraries**: Some libraries like NumPy, SciPy, and Pandas are implemented in C and release the GIL during heavy computations. This means they can achieve a degree of parallelism even within threads — but for general Python CPU-bound code, multiprocessing remains the standard approach.

---

#### Quick Reference

| | **I/O-Bound** | **CPU-Bound** |
|---|---|---|
| **CPU state** | Idle (waiting) | Fully occupied |
| **Bottleneck** | External system (network, disk) | The CPU itself |
| **Solution** | Concurrency (overlap the waits) | Parallelism (more cores) |
| **Python tools** | `asyncio`, `threading` | `multiprocessing`, `ProcessPoolExecutor` |
| **Example** | Fetching 100 URLs | Compressing 1000 images |
| **Does async help?** | ✅ Yes | ❌ No |
| **Does multiprocessing help?** | ⚠️ Overkill (high overhead) | ✅ Yes |

---

### Processes: Single vs. Multiple

- **Single-Process**: All code runs within one process, sharing the same memory space. Threads within a single process share memory, which makes communication easy but introduces risks like race conditions. In Python, a single process is limited by the GIL — no matter how many threads you create, only one can execute Python bytecode at a time.

- **Multi-Process**: Multiple independent processes run simultaneously, each with its own memory space and its own GIL. Since they don't share a GIL, they can achieve **true parallelism** on multi-core systems. However, since they don't share memory, communicating between processes requires explicit inter-process communication (IPC) mechanisms like queues or pipes.

  ⚠️ **Python Note**: This is the standard way to achieve true parallelism in Python. The `multiprocessing` module creates separate processes, each with its own interpreter, bypassing the GIL entirely.

### Threads: Single vs. Multiple

- **Single-threaded**: Code runs on one thread. The scheduler can still achieve concurrency through context switching (for I/O waits), but there's no true parallelism.

- **Multi-threaded**: Code runs on multiple threads, potentially on different CPU cores. This may enables true parallelism (for CPU-bound work) or better concurrency (for I/O-bound work).
  
  ⚠️ **Python Disclaimer**: Due to Python's Global Interpreter Lock (GIL), multiple threads in Python **cannot achieve true parallelism for CPU-bound tasks**, even though they run on multiple threads. The GIL ensures only one thread can execute Python bytecode at a time. For true parallelism in Python, you need **multiprocessing** (separate processes) instead. Threading in Python is still valuable for I/O-bound tasks, where the GIL is released during I/O waits.


**Summary of what you can combine:**

| | **Single-Process** | **Multi-Process** |
|---|---|---|
| **Single-threaded** | Sequential or async concurrency (asyncio) | N/A |
| **Multi-threaded** | Concurrent (I/O-bound), no true parallelism (GIL) | True parallelism (CPU-bound) |

## The Restaurant Analogy

Think of a restaurant kitchen. There are four ways it can operate:

1. **Sequential (Single-threaded, No Concurrency):** The chef cooks one dish at a time, from start to finish, never switching tasks. First the soup, then the steak, then the dessert. Each dish is completed before work on the next one begins. This is slow and inefficient.

2. **Concurrency (Single-threaded with I/O):** The chef is cooking soup and a steak. They start the soup on the stove, and while it simmers (a waiting period with no work needed), they start preparing the steak. They switch between the two tasks intelligently, making progress on both without one task blocking the other. Only one task is actively being worked on at any moment, but they overlap in time. This is concurrency.

3. **Parallelism (Multi-threaded/Multi-process):** The restaurant hires a second chef. Now, one chef can focus entirely on the soup, and the other can focus entirely on the steak. The two tasks are running *simultaneously* on different resources. This is parallelism — the true opposite of sequential execution.

4. **Distributed:** The restaurant opens a second branch across town. Now, two separate kitchens are cooking the same dishes at the same time, each with its own chef and resources. This is distributed computing — parallelism on a larger scale across multiple machines.

### Comparison: Sequential vs. Concurrency vs. Parallelism vs. Distributed

| **Aspect** | **Sequential** | **Concurrency** | **Parallelism** | **Distributed** |
|---|---|---|---|---|
| **How Many Tasks Run at Once?** | 1 | Interleaved (one at a time) | Multiple (simultaneous) | Multiple (across machines) |
| **Threads/Processes** | 1 thread | 1 or more threads | Multiple threads/processes | Multiple processes, multiple machines |
| **Hardware Required** | 1 core (sufficient) | 1 core (or multi-core) | **Multi-core (required)** | **Multiple machines (required)** |
| **True Simultaneous Execution?** | No | No | **Yes** | **Yes** |
| **Overhead** | Minimal | Low | High | **Very High** (network, serialisation) |
| **Best For** | Simple scripts | I/O-bound tasks | CPU-bound tasks | **Massive scale / big data** |
| **Restaurant Example** | Chef cooks one dish completely, then starts the next | Chef switches between soup and steak while soup simmers | Two chefs each cook independently | Multiple restaurant branches cooking simultaneously |

The key distinction: **Sequential is the opposite of parallelism.** Concurrency lies in the middle — multiple tasks making progress together, but not necessarily in true parallel. **Distributed** takes parallelism further, scaling beyond a single machine.

### When to Use What?

- **I/O-Bound Tasks**: These are tasks that spend most of their time **waiting** for something external, like a network request to complete, a file to be read from a disk, or a database query to return. The chef waiting for the soup to simmer is an I/O-bound task. **Concurrency** is perfect for these. Use **asynchronous** programming (`asyncio`) when you want concurrency on a single thread, or multi-threading when you prefer simpler code.

- **CPU-Bound Tasks**: These are tasks that spend their time doing **intense calculations**. They require the full attention of the CPU. A chef performing a very complex, non-stop chopping technique is a CPU-bound task. **Parallelism** is what you need here to improve speed. Async code does **not** help here — the CPU is always busy, never waiting, so there is nothing to overlap.

**Quick decision guide:**

| **Situation** | **Best approach** |
|---|---|
| Waiting on network / files / DB | Async (`asyncio`) or Threading |
| Many independent calculations | Multiprocessing |
| Simple script, no waiting | Sequential (synchronous) |
| Mix of I/O and CPU | Multiprocessing + async workers |
| Data too large for one machine | Distributed (Dask, Ray, Celery) |

Understanding this distinction is the key to choosing the right tool for the job.

### Overhead

**Overhead** is the extra cost — in time, memory, or CPU — that a system pays to *manage* work, rather than to *do* the work itself. Every concurrency or parallelism mechanism introduces some overhead. The more powerful the mechanism, the higher the overhead.

There are three main sources of overhead in parallel/concurrent Python code:

#### 1. Creation Overhead
The cost to spin up a new execution unit before any real work begins.

| Mechanism | Creation cost | Why |
|---|---|---|
| Task (coroutine) | ~microseconds | Just a Python object, no OS involvement |
| Thread | ~milliseconds | OS must allocate a stack and register the thread |
| Process | ~tens of ms | OS must fork memory, copy interpreter state, initialise GIL |

#### 2. Context-Switch Overhead
The cost of **pausing one task and resuming another**. The OS or event loop must save the current state and restore the next one.

- **Task (coroutine)**: switches are *cooperative* and happen at `await` points — very cheap, fully controlled by Python.
- **Threads**: switches are *preemptive* and triggered by the OS — slightly more expensive, unpredictable timing.
- **Processes**: similar to threads but involve more state — most expensive per switch.

#### 3. Communication Overhead
The cost of **passing data** between execution units.

- **Threads** share memory — reading/writing a shared variable is essentially free (but requires locking to be safe).
- **Processes** have isolated memory — data must be serialised (pickled), sent through a queue or pipe, and deserialised on the other side.
- **Distributed (machines)** — data travels over the network, making this the most expensive by far.

**Rule of thumb:** overhead only matters relative to the work being done. If each task takes 10 ms and creation costs 50 ms, you're spending more time managing than working — concurrency actually makes things *slower*. This is why:
- asyncio and threads shine for **many small I/O waits**
- multiprocessing only pays off for **CPU-bound tasks that are heavy enough** to justify the fork cost
- distributed computing is reserved for work that **cannot fit on a single machine**


[**Next: The Global Interpreter Lock (GIL)**](./01_The_GIL.md) | [**Back to Main Menu**](../README.md)
