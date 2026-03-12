import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# A list of URLs to fetch (using a site that is fast and reliable)
URLS = [
    "http://httpbin.org/delay/1",
    "http://httpbin.org/delay/1",
    "http://httpbin.org/delay/1",
    "http://httpbin.org/delay/1",
    "http://httpbin.org/delay/1",
    "http://httpbin.org/delay/1",
]

# An I/O-bound function that simulates fetching a URL
def fetch_url(url):
    try:
        response = requests.get(url, timeout=5)
        return f"URL: {url}, Status: {response.status_code}"
    except requests.RequestException as e:
        return f"URL: {url}, Error: {e}"

def main():
    print("--- I/O-Bound Benchmark ---")
    print(f"Fetching {len(URLS)} URLs, each with a simulated 1-second delay.\n")

    # --- Sequential Execution ---
    print("1. Running sequentially on a single thread...")
    start_time = time.time()
    results_seq = [fetch_url(url) for url in URLS]
    end_time = time.time()
    print(f"   -> Finished in {end_time - start_time:.4f} seconds.")
    # for res in results_seq:
    #     print(f"      {res}")
    print("\n")


    # --- Concurrent Execution with ThreadPoolExecutor ---
    print("2. Running concurrently using ThreadPoolExecutor...")
    start_time = time.time()
    results_threaded = []
    with ThreadPoolExecutor(max_workers=len(URLS)) as executor:
        # submit() returns a Future object
        future_to_url = {executor.submit(fetch_url, url): url for url in URLS}
        
        # as_completed() yields futures as they complete
        for future in as_completed(future_to_url):
            result = future.result()
            results_threaded.append(result)

    end_time = time.time()
    print(f"   -> Finished in {end_time - start_time:.4f} seconds.")
    # for res in results_threaded:
    #     print(f"      {res}")
    print("\n")


if __name__ == "__main__":
    main()
