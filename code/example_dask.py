import dask.dataframe as dd
import pandas as pd
import numpy as np
import time

if __name__ == "__main__":
    print("--- Dask DataFrame Example ---")

    # 1. Create a large Pandas DataFrame
    print("Creating a large Pandas DataFrame...")
    data = {
        'id': np.arange(1_000_000),
        'value': np.random.rand(1_000_000) * 100,
        'category': np.random.choice(['A', 'B', 'C', 'D'], 1_000_000)
    }
    df_pandas = pd.DataFrame(data)
    print(f"Pandas DataFrame created with {len(df_pandas)} rows.")

    # 2. Convert to Dask DataFrame
    # Dask will partition this DataFrame, often one partition per CPU core
    print("\nConverting to Dask DataFrame (lazy operation)...")
    # npartitions can be set to number of CPU cores for optimal performance
    df_dask = dd.from_pandas(df_pandas, npartitions=4)
    print(f"Dask DataFrame created with {df_dask.npartitions} partitions.")

    # 3. Perform some lazy operations
    print("\nPerforming lazy operations (filtering and aggregation)...")
    # Filter rows where value > 50
    filtered_df = df_dask[df_dask['value'] > 50]

    # Group by category and calculate the mean value
    result_dask = filtered_df.groupby('category')['value'].mean()

    print("Operations defined. No computation has happened yet.")

    # 4. Trigger computation
    print("\nTriggering computation with .compute()...")
    start_time = time.perf_counter()
    final_result = result_dask.compute()
    end_time = time.perf_counter()

    print("\nComputation complete!")
    print("Final Result:")
    print(final_result)
    print(f"\nTime taken for Dask computation: {end_time - start_time:.4f} seconds.")

    print("\n--- End of Dask Example ---")
