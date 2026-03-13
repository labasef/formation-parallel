# The Global Interpreter Lock (GIL)

The biggest reason for the distinction between concurrency and parallelism in Python is the **Global Interpreter Lock**, or [GIL](https://wiki.python.org/moin/GlobalInterpreterLock).

In CPython (the standard version of Python), the GIL is a mutex (a type of lock) that allows only **one thread to execute Python bytecode at a time**. This means that even on a multi-core processor, only one thread can be running in the interpreter at any given moment.

## The Restaurant Analogy for the GIL

Think of a restaurant where **threads are chefs** and **the GIL is the kitchen itself** — there is only one kitchen, and only one chef can be actively cooking in it at any given moment.

Even if you hire a whole brigade of chefs (threads), only one can be inside the kitchen executing work (running Python bytecode) at a time. The others wait outside until the kitchen is free.

However, when a chef is *waiting* — say, they've put something in the oven and have nothing to do until it's ready (an I/O operation like a network request) — they step out of the kitchen, allowing another chef to step in and cook. This is why threads are still useful for I/O-bound tasks despite the GIL.

**Multiprocessing** is like opening entirely separate restaurant branches: each branch has its own kitchen, its own chefs, and its own ingredients. There is no shared kitchen to fight over, so the branches can truly cook in parallel.

## Why does the GIL exist?

It makes memory management much simpler in CPython. It prevents race conditions when multiple threads access Python objects, making it easier to integrate C libraries that were not designed with thread safety in mind. It's a design choice that made Python simpler and faster for single-threaded programs.

> 💡 The GIL reduces the risk of *crashes* from concurrent object access, but it does **not** fully protect against logical race conditions in compound operations. See the [Threading section](./02_Threading.md#race-conditions) for a full explanation.

## What does the GIL mean for us?

1.  **Threading is for Concurrency, not Parallelism:** Because of the GIL, Python threads cannot run code in parallel on multiple CPU cores. However, threads are still incredibly useful for I/O-bound tasks. When a thread is waiting for a network request, it releases the GIL, allowing another thread to run — just like a chef stepping out of the kitchen while waiting for something to finish cooking.

2.  **Multiprocessing is for True Parallelism:** To get around the GIL and use multiple CPU cores, Python offers multiprocessing. Each process has its own interpreter and memory space — its own separate restaurant branch — so they can execute code in true parallel, with no shared kitchen to contend over.

The GIL is one of the most debated topics in Python, but once you understand its implications, you can easily choose the right tool for your task.

## Libraries That Bypass the GIL

The GIL only locks **Python bytecode** execution. C extensions can explicitly **release the GIL** while performing native C operations, using CPython's `Py_BEGIN_ALLOW_THREADS` / `Py_END_ALLOW_THREADS` macros. 
While the C code runs, other Python threads are free to execute — meaning **true parallelism is possible in these windows**.

### How it works

```mermaid
gantt
    title GIL release during C extension execution
    dateFormat x
    axisFormat %%s

    section Thread 1
    Python code (holds GIL)     : done,    t1a, 0, 300
    C / Fortran computation     : active,  t1b, 300, 700
    Python code (holds GIL)     : done,    t1c, 700, 1000

    section Thread 2
    Waiting for GIL             : crit,    t2a, 0, 300
    Python code — runs in parallel ✅ : active, t2b, 300, 700
    Waiting for GIL             : crit,    t2c, 700, 1000
```

- **Grey** (`done`): Thread 1 holds the GIL — Thread 2 is blocked.
- **Blue** (`active`): GIL released — both threads execute simultaneously.
- **Red** (`crit`): Thread 2 waiting for the GIL.

### Key libraries that release the GIL

| Library | When the GIL is released | What runs natively |
|---|---|---|
| **NumPy** | Array operations (`dot`, `sum`, `sort`, FFT…) | C + BLAS/LAPACK (Intel MKL, OpenBLAS) |
| **SciPy** | Most numerical routines | C, Fortran, BLAS/LAPACK |
| **Pandas** | Some aggregations and reductions | C via NumPy/Cython |
| **PyTorch** | Tensor operations, neural net forward/backward pass | C++, CUDA (GPU) |
| **TensorFlow** | Graph execution, tensor ops | C++, CUDA (GPU) |
| **OpenCV** | Image processing operations | C++ |
| **lxml** | XML/HTML parsing | C (libxml2) |
| **cryptography** | Encryption/decryption | C (OpenSSL) |

### What this means in practice

```python
import numpy as np
import threading

# Both threads run np.dot simultaneously — GIL is released during the computation
def heavy_matrix_op(result, idx):
    a = np.random.rand(2000, 2000)
    result[idx] = np.dot(a, a)   # GIL released here → runs in true parallel

results = [None, None]
t1 = threading.Thread(target=heavy_matrix_op, args=(results, 0))
t2 = threading.Thread(target=heavy_matrix_op, args=(results, 1))
t1.start(); t2.start()
t1.join(); t2.join()
# Both dot products ran simultaneously, despite using threads!
```

### Caveats

- The GIL is only released **during the C computation**, not for any surrounding Python logic.
- This only helps if the **bottleneck is inside the C extension** — if you spend most time in Python orchestration code, the GIL still applies.
- Behaviour varies per library and per operation — not all NumPy functions release the GIL.
- For GPU-bound code (PyTorch, TensorFlow), the GPU runs entirely outside the GIL, so Python threads can overlap GPU execution with other CPU work freely.

> 💡 **Rule of thumb**: if your heavy computation goes through a well-optimised C extension (NumPy, PyTorch…), `threading` can give you real parallelism for free — no `multiprocessing` needed.

---

## The Future of the GIL: PEP 703

The GIL may not be a permanent fixture of Python. [PEP 703 – Making the Global Interpreter Lock Optional in CPython](https://peps.python.org/pep-0703/), authored by Sam Gross, proposes a path to make the GIL entirely optional, allowing CPython to run truly multi-threaded programs in parallel.

### Key milestones:

- **Python 3.12** *(October 2023)*: PEP 703 was officially accepted. Work began on integrating the free-threaded build into CPython.
- **Python 3.13** *(October 2024)*: The first experimental **free-threaded build** of CPython was shipped as an opt-in. You can install it and build Python without the GIL by using a special build flag (`--disable-gil`).
- **Python 3.14** *(October 2025)*: The free-threaded build became more stable with improved performance. More ecosystem libraries added thread-safety support. The build is still opt-in but gaining traction.
- **Future versions**: The plan is to continue stabilizing the free-threaded build, expanding ecosystem support, and eventually making it the default in a future major version (likely 3.15 or later).

### What does this mean?

If successful, removing the GIL would mean that Python threads could finally achieve **true parallelism** on multi-core systems for CPU-bound tasks — without needing multiprocessing. This would be a fundamental shift in Python's concurrency model.

### Caveats:

- The free-threaded build is still **experimental** and not the default.
- It may have **performance implications** for single-threaded code (the GIL also acts as an optimization mechanism).
- **Third-party libraries** written in C extensions need to be updated to be thread-safe without the GIL.
- Adoption across the ecosystem will take time.

> 💡 For now, everything covered in this course remains fully relevant. But it's worth keeping an eye on PEP 703 — it could fundamentally change how we write parallel Python code in the near future.

---
[**Previous: Introduction**](./00_Introduction.md) | [**Next: Threading**](./02_Threading.md) | [**Back to Main Menu**](../README.md)
