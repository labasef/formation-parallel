# Python Parallelism: A Training for Beginners

The goal of this course is to demystify the concepts of threading, multiprocessing, and asynchronous programming in Python. 
We will explore the tools available in the standard library and understand when to use each one for maximum performance.


## Table of Contents

1.  [**Introduction**](./sections/00_Introduction.md): What are concurrency and parallelism? Why do we need them?
2.  [**The Global Interpreter Lock (GIL)**](./sections/01_The_GIL.md): Understanding the one big constraint in CPython.
3.  [**Threading**](./sections/02_Threading.md): Running multiple tasks in the same process for I/O-bound work.
4.  [**Multiprocessing**](./sections/03_Multiprocessing.md): Bypassing the GIL for true CPU-bound parallelism.
5.  [**Concurrent Futures**](./sections/04_Concurrent_Futures.md): Using high-level Executors for managing threads and processes.
6.  [**Async I/O**](./sections/05_Asyncio.md): The modern approach to high-volume concurrent I/O.
7.  [**Third-Party Libraries**](./sections/06_High_Level_Libraries.md): Dask, Ray, and Joblib for distributed computing.
8.  [**Conclusion**](./sections/07_Conclusion.md): Best practices, decision guide, and a comprehensive comparison table.

## Code Examples

The `code/` directory contains runnable Python scripts that benchmark and demonstrate the concepts discussed in the training. You are encouraged to run them yourself to see the performance differences firsthand.

To run the benchmarks, you may need to install the `requests`, `dask[dataframe]`, `pandas`, `numpy` libraries. You can do this using pip:
```bash
pip install requests dask[dataframe] pandas numpy
```
