# Introduction: Concurrency vs. Parallelism

Before we dive into the code, let's understand two fundamental concepts: **Concurrency** and **Parallelism**. People often use them interchangeably, but they are different.

- **Concurrency** is about dealing with many things at once.
- **Parallelism** is about doing many things at once.

Think of a chef in a restaurant kitchen.

**Concurrency:** The chef is cooking a soup and a steak. They start the soup, and while it simmers (a waiting period), they start preparing the steak. They are *managing* two tasks at the same time by intelligently switching between them. This is concurrency.

**Parallelism:** The restaurant hires a second chef. Now, one chef can focus entirely on the soup, and the other can focus entirely on the steak. The two tasks are running *simultaneously*. This is parallelism.

In Python, we can achieve both, but it's crucial to know which one you need.

- **I/O-Bound Tasks**: These are tasks that spend most of their time **waiting** for something external, like a network request to complete, a file to be read from a disk, or a database query to return. The chef waiting for the soup to simmer is an I/O-bound task. **Concurrency** is perfect for these.

- **CPU-Bound Tasks**: These are tasks that spend their time doing **intense calculations**. They require the full attention of the CPU. A chef performing a very complex, non-stop chopping technique is a CPU-bound task. **Parallelism** is what you need here to improve speed.

Understanding this distinction is the key to choosing the right tool for the job.

---
[**Next: The Global Interpreter Lock (GIL)**](./01_The_GIL.md) | [**Back to Main Menu**](../README.md)
