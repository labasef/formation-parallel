import asyncio
import time

# ============================================================================
# WRONG: Using time.sleep() in an async function (BLOCKS the event loop)
# ============================================================================

async def make_tea_blocking():
    """Simulates making tea, but using time.sleep() - WRONG!"""
    print("[BLOCKING] Putting the kettle on...")
    time.sleep(3)  # This BLOCKS the entire event loop!
    print("[BLOCKING] Kettle has boiled. Pouring tea.")
    time.sleep(1)
    print("[BLOCKING] Tea is poured into the cup.")
    return "Cup of tea is ready"

async def toast_bread_blocking():
    """Simulates toasting bread."""
    print("[BLOCKING] Putting bread in the toaster...")
    time.sleep(2)  # This BLOCKS the entire event loop!
    print("[BLOCKING] Bread is toasted.")
    return "Toast is ready"

async def main_blocking():
    """This demonstrates the WRONG way - using time.sleep()."""
    print("\n" + "="*70)
    print("WRONG APPROACH: Using time.sleep() in asyncio")
    print("="*70)
    start_time = time.time()

    # Even though we're using asyncio.gather(), the tasks will run
    # SEQUENTIALLY because time.sleep() blocks the event loop!
    results = await asyncio.gather(
        make_tea_blocking(),
        toast_bread_blocking()
    )

    end_time = time.time()
    print(f"\nTime taken: {end_time - start_time:.2f} seconds")
    print("Expected: 3 + 1 + 2 = 6 seconds (sequential, no parallelism!)")
    print("Why? Because time.sleep() blocks the event loop.\n")


# ============================================================================
# CORRECT: Using await asyncio.sleep() (yields control to event loop)
# ============================================================================

async def make_tea_async():
    """Simulates making tea using await asyncio.sleep() - CORRECT!"""
    print("[ASYNC] Putting the kettle on...")
    await asyncio.sleep(3)  # This yields control; other tasks can run!
    print("[ASYNC] Kettle has boiled. Pouring tea.")
    await asyncio.sleep(1)
    print("[ASYNC] Tea is poured into the cup.")
    return "Cup of tea is ready"

async def toast_bread_async():
    """Simulates toasting bread using await asyncio.sleep() - CORRECT!"""
    print("[ASYNC] Putting bread in the toaster...")
    await asyncio.sleep(2)  # This yields control; other tasks can run!
    print("[ASYNC] Bread is toasted.")
    return "Toast is ready"

async def main_async():
    """This demonstrates the CORRECT way - using await asyncio.sleep()."""
    print("\n" + "="*70)
    print("CORRECT APPROACH: Using await asyncio.sleep() in asyncio")
    print("="*70)
    start_time = time.time()

    # Both tasks run CONCURRENTLY because await asyncio.sleep() yields control.
    results = await asyncio.gather(
        make_tea_async(),
        toast_bread_async()
    )

    end_time = time.time()
    print(f"\nTime taken: {end_time - start_time:.2f} seconds")
    print("Expected: ~3 seconds (tasks run concurrently, not sequentially!)")
    print("Why? Because await asyncio.sleep() yields control to the event loop.\n")


# ============================================================================
# KEY DIFFERENCE EXPLANATION
# ============================================================================

def explain_difference():
    """
    KEY DIFFERENCE:
    
    time.sleep(5):
    - A BLOCKING call from the standard library
    - Pauses the current thread for 5 seconds
    - The event loop CANNOT run other tasks while this happens
    - All other coroutines are stuck waiting
    - Even though they're "ready", they can't run because the thread is blocked
    - USE CASE: None in asyncio code. Avoid this!
    
    await asyncio.sleep(5):
    - A COROUTINE that cooperates with the event loop
    - Tells the event loop: "I'm waiting for 5 seconds, go run other stuff"
    - The event loop removes this task and runs another one
    - After 5 seconds, this task is added back to the ready queue
    - Other coroutines CAN and WILL run during those 5 seconds
    - USE CASE: Always use this inside async functions
    
    ANALOGY (from the restaurant):
    - time.sleep(): A chef says "I need to wait 5 minutes" but stands still in
      the kitchen, preventing anyone else from using it.
    - await asyncio.sleep(): A chef says "I need to wait 5 minutes" and steps
      outside the kitchen, allowing another chef to use it.
    """
    print(explain_difference.__doc__)


if __name__ == "__main__":
    # Show the explanation first
    explain_difference()
    
    # Run the blocking (wrong) example
    asyncio.run(main_blocking())
    
    # Run the async (correct) example
    asyncio.run(main_async())

