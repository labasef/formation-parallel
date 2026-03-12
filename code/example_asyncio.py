import asyncio
import time

async def make_tea():
    """Simulates making tea."""
    print("Putting the kettle on...")
    # await asyncio.sleep() is the async equivalent of time.sleep().
    # It pauses this coroutine and allows the event loop to run other tasks.
    await asyncio.sleep(3)
    print("Kettle has boiled. Pouring tea.")
    await asyncio.sleep(1)
    print("Tea is poured into the cup.")
    return "Cup of tea is ready"

async def toast_bread():
    """Simulates toasting bread."""
    print("Putting bread in the toaster...")
    await asyncio.sleep(2)
    print("Bread is toasted.")
    return "Toast is ready"

async def main():
    """Runs the breakfast-making tasks concurrently."""
    print("--- Asyncio Breakfast Example ---")
    start_time = time.time()

    # asyncio.gather() schedules both tasks to run on the event loop.
    # It waits for both to complete.
    results = await asyncio.gather(
        make_tea(),
        toast_bread()
    )

    end_time = time.time()

    print("\n--- Results ---")
    for result in results:
        print(result)
    
    print(f"\nBreakfast prepared in {end_time - start_time:.2f} seconds.")
    print("If run sequentially, this would have taken at least 6 seconds.")

if __name__ == "__main__":
    # This is the standard way to run the main async function.
    asyncio.run(main())
