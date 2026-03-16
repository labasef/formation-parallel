# 06 - Third-Party Parallelism Libraries

While Python's `threading`, `multiprocessing`, and `asyncio` modules provide powerful, low-level primitives for concurrent and parallel programming, they often require writing significant boilerplate code. Managing processes, handling data serialization (pickling), and coordinating communication can be complex and error-prone.

> 💡 **Standard library vs. third-party**: The modules covered in previous sections (`threading`, `multiprocessing`, `asyncio`, `concurrent.futures`) all ship with Python — no installation needed. The library in this section (**Dask**) is a **third-party package**: it must be installed separately (e.g. `pip install dask`), and it is a high-level abstraction *built on top of* those standard primitives.

For many applications, especially in data science and scientific computing, it's more practical and efficient to use a third-party library that abstract the low-level details away. It provide sophisticated, user-friendly APIs built on top of the fundamental standard-library modules.

### Why Use a Third-Party Library?

1.  **Simplicity and Productivity**: These libraries offer APIs that mimic popular single-core libraries like NumPy, pandas, and scikit-learn. This allows you to parallelize existing workflows with minimal code changes, letting you focus on your problem rather than on the mechanics of parallelism.

2.  **Intelligent Task Scheduling**: Libraries like Dask come with dynamic task schedulers that are much more advanced than a simple `ProcessPoolExecutor`. They can analyze a graph of dependencies between tasks, optimize the execution order, minimize data transfer between processes, and handle complex workflows intelligently.

3.  **Scalability**: They are designed to scale seamlessly from a single machine to a large cluster of machines. The same code that runs on your laptop using multiple cores can be deployed on a cloud environment or a high-performance computing (HPC) cluster with little to no modification. Rewriting your own `multiprocessing` logic to work across a network is a massive undertaking.

4.  **Resilience and Diagnostics**: Distributed systems are prone to failure. High-level libraries often have built-in mechanisms for fault tolerance, allowing them to recover from failed tasks. They also typically provide web-based dashboards for monitoring performance, visualizing task graphs, and diagnosing bottlenecks, which is invaluable for complex computations.

---

## Dask

[Dask](https://docs.dask.org/en/stable/) is the most widely used third-party library for parallel and distributed computing in the Python data science ecosystem. It can scale Python code from a multi-core laptop all the way to a large cluster, using a consistent API.

### What is Dask?

At its core, Dask does two things:

1. **Breaks large problems into smaller tasks** — it splits your data or computation into manageable chunks called **partitions**.
2. **Builds a task graph** — instead of executing operations immediately, Dask records them as a directed acyclic graph (DAG) of interdependent tasks. This is called **lazy evaluation**.

When you finally call `.compute()`, Dask hands the task graph to its **scheduler**, which executes the tasks in parallel (using threads, processes, or a distributed cluster), respecting all dependencies.

```mermaid
graph LR
    A[Load partition 1] --> D[Apply filter]
    B[Load partition 2] --> E[Apply filter]
    C[Load partition 3] --> F[Apply filter]
    D --> G[Aggregate results]
    E --> G
    F --> G
    G --> H[.compute()]
```

> 💡 **Lazy evaluation**: Nothing runs until you call `.compute()`. This lets Dask optimise the entire pipeline before executing — merging steps, avoiding redundant work, and deciding the best execution order.

---

### Dask Components

Dask provides high-level collections that mirror familiar Python libraries:

| Dask Collection | Mirrors | Use Case |
|---|---|---|
| `dask.dataframe` | `pandas.DataFrame` | Large tabular data (CSV, Parquet, …) |
| `dask.array` | `numpy.ndarray` | Large numerical arrays |
| `dask.bag` | Python `list` / `map` | Unstructured or semi-structured data |
| `dask.delayed` | Any Python function | Custom task graphs, arbitrary workflows |

#### `dask.dataframe` — Parallel Pandas

The most common use case. A Dask DataFrame is a collection of Pandas DataFrames, each representing one partition of the data.

```python
import dask.dataframe as dd

# Read a large CSV — Dask does NOT load it into memory yet
df = dd.read_csv("large_file.csv")

# Operations look identical to Pandas
result = df.groupby("category")["value"].mean()

# Nothing has run yet — trigger execution
result.compute()
```

#### `dask.array` — Parallel NumPy

```python
import dask.array as da
import numpy as np

# Create a large array split into chunks
x = da.from_array(np.random.random((100_000, 100_000)), chunks=(1000, 1000))

# Operations mirror NumPy
mean = x.mean(axis=0).compute()
```

#### `dask.delayed` — Parallelise Any Function

Use `@dask.delayed` to convert any Python function into a lazy task. Dask will build the dependency graph automatically from how you call the functions.

```python
import dask

@dask.delayed
def load(filename):
    # Simulate loading a file
    return [1, 2, 3]

@dask.delayed
def process(data):
    return sum(data)

@dask.delayed
def aggregate(results):
    return sum(results)

# Build the graph — nothing runs yet
files = ["a.csv", "b.csv", "c.csv"]
loaded   = [load(f) for f in files]
processed = [process(d) for d in loaded]
total = aggregate(processed)

# Execute
print(total.compute())
```

---

### Dask vs. Raw `multiprocessing`

Imagine you want to process a large collection of items.

**With raw `multiprocessing`** you must:
- Create and manage a `Pool` manually.
- Chunk your data yourself.
- Ensure all data and functions are picklable.
- Gather and reassemble results manually.
- Rewrite everything if you want to scale to a cluster.

**With Dask** (`dask.bag` example):

```python
import dask.bag as db

def process_item(item):
    return item ** 2

bag = db.from_sequence(range(100_000), npartitions=8)
results = bag.map(process_item).compute()
```

Dask handles partitioning, process management, scheduling, and result aggregation — and the same code works on a cluster with zero changes to the business logic.

### When to Use Dask vs Pandas

High-level libraries are powerful, but they're not always the right choice. Here's a practical guide:

#### When Dask is Better:
- **Large datasets that don't fit in memory**: Dask can work with data larger than your available RAM by processing partitions sequentially.
- **Distributed computing**: You want to scale your code across multiple machines in a cluster.
- **Already-partitioned data**: Your data naturally fits into chunks or partitions.
- **Complex workflows**: You have many interdependent tasks and need intelligent scheduling.

#### When Pandas is Better:
- **Working with smaller datasets** that fit comfortably in RAM (< 1 GB): Pandas alone is often faster due to lower overhead.
- **Simple, quick exploratory data analysis**: Direct Pandas operations are clearer and faster.
- **When you need the entire dataset in memory**: Some operations require the full dataset to be available, making high-level libraries less beneficial.
- **Lower latency is critical**: The overhead of task scheduling and multi-process coordination adds latency.

#### Key Observations:
- **Overhead matters**: On a single machine, Dask's task scheduler overhead can exceed the benefit of parallelization for small-to-medium datasets.
- **Dask's advantage grows with scale**: As datasets get larger and you move to distributed systems, Dask's benefits become increasingly significant.
- **For 5M rows on a single machine**: Pandas is often faster than Dask due to the scheduler overhead. Dask becomes worthwhile when data exceeds available RAM or when scaling across a cluster.

#### Practical Recommendations:
- **Start with Pandas** for datasets < 1 GB
- **Use Dask** for datasets > available RAM or distributed workflows
- **Consider Dask for pipelines** that will eventually scale to clusters
- **Always profile**: Measure actual performance; theoretical advantages don't always translate to practice

---

## Other Notable Third-Party Libraries

Dask is the most versatile option, but the ecosystem offers other tools worth knowing — each with a specific sweet spot.

| Library | Best For | GIL bypass | Scales to cluster? |
|---|---|---|---|
| **Dask** | Large DataFrames, arrays, general workflows | ✅ (processes) | ✅ |
| **Ray** | Task & actor-based distributed systems, ML training | ✅ (processes) | ✅ |
| **Joblib** | Scikit-learn pipelines, simple function parallelism | ✅ (processes) | ⚠️ Limited |
| **Modin** | Drop-in Pandas replacement (single machine) | ✅ | ❌ |
| **cuDF** | GPU-accelerated DataFrames (NVIDIA CUDA) | ✅ | ⚠️ Multi-GPU |

### Ray

[Ray](https://docs.ray.io/) is a distributed execution framework originally built at UC Berkeley for reinforcement learning, but now used broadly for ML and general distributed computing. Where Dask focuses on data collections (DataFrames, arrays), Ray focuses on **tasks and actors** — it lets you distribute arbitrary Python functions and stateful objects across a cluster.

```python
import ray

ray.init()

@ray.remote
def expensive_function(x):
    return x ** 2

# Runs in parallel across workers
futures = [expensive_function.remote(i) for i in range(10)]
results = ray.get(futures)
```

> 💡 **Dask vs. Ray**: Prefer **Dask** when your work is data-centric (tabular data, arrays). Prefer **Ray** when your work is task-centric (distributed training, simulation, microservices).

### Joblib

[Joblib](https://joblib.readthedocs.io/) is a lightweight library focused on **simple, practical parallelism** — particularly the kind used inside Scikit-learn. It is ideal when you need to run the same function over many inputs and don't need a full scheduler or cluster.

```python
from joblib import Parallel, delayed

def process(i):
    return i ** 2

results = Parallel(n_jobs=-1)(delayed(process)(i) for i in range(1000))
# n_jobs=-1 uses all available CPU cores
```

> 💡 **Dask vs. Joblib**: For quick, local parallelism of simple functions, Joblib is simpler and has lower overhead. For complex pipelines, large data, or cluster scaling, use Dask.

---

### Conclusion

While understanding the principles of `multiprocessing` is crucial, for many real-world applications, you don't need to reinvent the wheel. Leveraging third-party libraries like Dask allows you to write more robust, scalable, and maintainable parallel code, freeing you up to solve the actual problem at hand.

[**Previous: Asyncio**](./05_Asyncio.md) | [**Next: Conclusion**](./07_Conclusion.md) | [**Back to Main Menu**](../README.md)
