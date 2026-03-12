# The Global Interpreter Lock (GIL)

The biggest reason for the distinction between concurrency and parallelism in Python is the **Global Interpreter Lock**, or GIL.

In CPython (the standard version of Python), the GIL is a mutex (a type of lock) that allows only **one thread to execute Python bytecode at a time**. This means that even on a multi-core processor, only one thread can be running in the interpreter at any given moment.

### The Restaurant Analogy for the GIL

Think of a restaurant where **threads are chefs** and **the GIL is the kitchen itself** — there is only one kitchen, and only one chef can be actively cooking in it at any given moment.

Even if you hire a whole brigade of chefs (threads), only one can be inside the kitchen executing work (running Python bytecode) at a time. The others wait outside until the kitchen is free.

However, when a chef is *waiting* — say, they've put something in the oven and have nothing to do until it's ready (an I/O operation like a network request) — they step out of the kitchen, allowing another chef to step in and cook. This is why threads are still useful for I/O-bound tasks despite the GIL.

**Multiprocessing** is like opening entirely separate restaurant branches: each branch has its own kitchen, its own chefs, and its own ingredients. There is no shared kitchen to fight over, so the branches can truly cook in parallel.

### Why does the GIL exist?

It makes memory management much simpler in CPython. It prevents race conditions when multiple threads access Python objects, making it easier to integrate C libraries that were not designed with thread safety in mind. It's a design choice that made Python simpler and faster for single-threaded programs.

### What does the GIL mean for us?

1.  **Threading is for Concurrency, not Parallelism:** Because of the GIL, Python threads cannot run code in parallel on multiple CPU cores. However, threads are still incredibly useful for I/O-bound tasks. When a thread is waiting for a network request, it releases the GIL, allowing another thread to run — just like a chef stepping out of the kitchen while waiting for something to finish cooking.

2.  **Multiprocessing is for True Parallelism:** To get around the GIL and use multiple CPU cores, Python offers multiprocessing. Each process has its own interpreter and memory space — its own separate restaurant branch — so they can execute code in true parallel, with no shared kitchen to contend over.

The GIL is one of the most debated topics in Python, but once you understand its implications, you can easily choose the right tool for your task.

---
[**Previous: Introduction**](./00_Introduction.md) | [**Next: Threading**](./02_Threading.md) | [**Back to Main Menu**](../README.md)
