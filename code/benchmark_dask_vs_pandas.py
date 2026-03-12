import pandas as pd
import dask.dataframe as dd
import numpy as np
import time
import sys

def benchmark_operation(name, operation_func, *args, **kwargs):
    """
    Helper function to benchmark an operation and return execution time.
    
    Args:
        name: Name of the operation being benchmarked
        operation_func: Function to call
        *args, **kwargs: Arguments to pass to the function
    
    Returns:
        Tuple of (result, elapsed_time_seconds)
    """
    print(f"\n{'='*70}")
    print(f"Benchmark: {name}")
    print('='*70)
    
    start_time = time.perf_counter()
    result = operation_func(*args, **kwargs)
    end_time = time.perf_counter()
    
    elapsed_time = end_time - start_time
    print(f"Time taken: {elapsed_time:.4f} seconds")
    
    return result, elapsed_time


def create_large_dataset(num_rows=5_000_000):
    """Create a large dataset for benchmarking."""
    print(f"\nCreating dataset with {num_rows:,} rows...")
    
    data = {
        'id': np.arange(num_rows),
        'value': np.random.rand(num_rows) * 1000,
        'category': np.random.choice(['A', 'B', 'C', 'D', 'E'], num_rows),
        'amount': np.random.rand(num_rows) * 10000,
        'timestamp': pd.date_range('2020-01-01', periods=num_rows, freq='1min')
    }
    
    df_pandas = pd.DataFrame(data)
    print(f"Dataset created: {df_pandas.shape[0]:,} rows × {df_pandas.shape[1]} columns")
    print(f"Memory usage: {df_pandas.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    return df_pandas


def operation_filter_and_aggregate_pandas(df):
    """Pandas version: filter and aggregate."""
    return (
        df[df['value'] > 500]
        .groupby('category')
        .agg({
            'amount': 'mean',
            'value': 'sum',
            'id': 'count'
        })
        .rename(columns={'id': 'count'})
    )


def operation_filter_and_aggregate_dask(df_dask):
    """Dask version: filter and aggregate (with compute)."""
    result = (
        df_dask[df_dask['value'] > 500]
        .groupby('category')
        .agg({
            'amount': 'mean',
            'value': 'sum',
            'id': 'count'
        })
        .rename(columns={'id': 'count'})
    )
    return result.compute()


def operation_complex_groupby_pandas(df):
    """Pandas version: complex multi-level groupby and aggregation."""
    return (
        df.groupby(['category'])
        .apply(lambda x: pd.Series({
            'mean_value': x['value'].mean(),
            'std_value': x['value'].std(),
            'mean_amount': x['amount'].mean(),
            'count': len(x),
            'total_amount': x['amount'].sum()
        }), include_groups=False)
    )


def operation_complex_groupby_dask(df_dask):
    """Dask version: complex multi-level groupby and aggregation."""
    result = (
        df_dask.groupby(['category'])
        .agg({
            'value': ['mean', 'std'],
            'amount': ['mean', 'sum'],
            'id': 'count'
        })
    )
    return result.compute()


def operation_sorting_pandas(df):
    """Pandas version: sort by multiple columns."""
    return df.sort_values(['category', 'value'], ascending=[True, False])


def operation_sorting_dask(df_dask):
    """Dask version: sort by multiple columns."""
    return df_dask.sort_values(['category', 'value'], ascending=[True, False]).compute()


def operation_filtering_pandas(df):
    """Pandas version: complex filtering."""
    return df[
        (df['value'] > 400) &
        (df['amount'] < 5000) &
        (df['category'].isin(['A', 'C']))
    ]


def operation_filtering_dask(df_dask):
    """Dask version: complex filtering."""
    result = df_dask[
        (df_dask['value'] > 400) &
        (df_dask['amount'] < 5000) &
        (df_dask['category'].isin(['A', 'C']))
    ]
    return result.compute()


if __name__ == "__main__":
    print("\n" + "="*70)
    print("PANDAS vs DASK BENCHMARK")
    print("="*70)
    
    # Create the dataset
    df_pandas = create_large_dataset(num_rows=5_000_000)
    
    # Convert to Dask (using 4 partitions)
    print("\nConverting to Dask DataFrame (4 partitions)...")
    df_dask = dd.from_pandas(df_pandas, npartitions=4)
    print(f"Dask DataFrame created with {df_dask.npartitions} partitions.")
    
    # Store results for comparison
    results = {}
    
    # ========================================================================
    # OPERATION 1: Filter and Aggregate
    # ========================================================================
    print("\n" + "#"*70)
    print("# OPERATION 1: Filter and Aggregate")
    print("#"*70)
    
    result_pandas, time_pandas = benchmark_operation(
        "Pandas: Filter (value > 500) and aggregate by category",
        operation_filter_and_aggregate_pandas,
        df_pandas
    )
    
    result_dask, time_dask = benchmark_operation(
        "Dask: Filter (value > 500) and aggregate by category",
        operation_filter_and_aggregate_dask,
        df_dask
    )
    
    print(f"\n{'RESULT':<40} | {'Pandas':<15} | {'Dask':<15}")
    print("-" * 70)
    for idx, (cat, row) in enumerate(result_pandas.iterrows()):
        dask_row = result_dask.loc[cat]
        print(f"Category {cat:<30} | {row['amount']:>14.2f} | {dask_row['amount']:>14.2f}")
    
    speedup = time_pandas / time_dask
    print(f"\n{'SPEEDUP':<40} | {speedup:>14.2f}x | {'(Dask vs Pandas)':<15}")
    results['filter_and_aggregate'] = {'pandas': time_pandas, 'dask': time_dask, 'speedup': speedup}
    
    # ========================================================================
    # OPERATION 2: Complex GroupBy
    # ========================================================================
    print("\n" + "#"*70)
    print("# OPERATION 2: Complex GroupBy and Aggregation")
    print("#"*70)
    
    result_pandas, time_pandas = benchmark_operation(
        "Pandas: Complex groupby with multiple aggregations",
        operation_complex_groupby_pandas,
        df_pandas
    )
    
    result_dask, time_dask = benchmark_operation(
        "Dask: Complex groupby with multiple aggregations",
        operation_complex_groupby_dask,
        df_dask
    )
    
    speedup = time_pandas / time_dask
    print(f"\n{'SPEEDUP':<40} | {speedup:>14.2f}x | {'(Dask vs Pandas)':<15}")
    results['complex_groupby'] = {'pandas': time_pandas, 'dask': time_dask, 'speedup': speedup}
    
    # ========================================================================
    # OPERATION 3: Filtering
    # ========================================================================
    print("\n" + "#"*70)
    print("# OPERATION 3: Complex Filtering")
    print("#"*70)
    
    result_pandas, time_pandas = benchmark_operation(
        "Pandas: Complex filtering (multiple conditions)",
        operation_filtering_pandas,
        df_pandas
    )
    
    result_dask, time_dask = benchmark_operation(
        "Dask: Complex filtering (multiple conditions)",
        operation_filtering_dask,
        df_dask
    )
    
    print(f"Pandas result rows: {len(result_pandas):,}")
    print(f"Dask result rows: {len(result_dask):,}")
    
    speedup = time_pandas / time_dask
    print(f"\n{'SPEEDUP':<40} | {speedup:>14.2f}x | {'(Dask vs Pandas)':<15}")
    results['filtering'] = {'pandas': time_pandas, 'dask': time_dask, 'speedup': speedup}
    
    # ========================================================================
    # SUMMARY TABLE
    # ========================================================================
    print("\n" + "="*70)
    print("BENCHMARK SUMMARY")
    print("="*70)
    print(f"\n{'Operation':<30} | {'Pandas (s)':<15} | {'Dask (s)':<15} | {'Speedup':<10}")
    print("-" * 70)
    
    for op_name, timings in results.items():
        op_display = op_name.replace('_', ' ').title()
        pandas_time = timings['pandas']
        dask_time = timings['dask']
        speedup = timings['speedup']
        
        if speedup > 1:
            speedup_label = f"{speedup:.2f}x (Dask)"
        else:
            speedup_label = f"{1/speedup:.2f}x (Pandas)"
        
        print(f"{op_display:<30} | {pandas_time:>14.4f} | {dask_time:>14.4f} | {speedup_label:<10}")
    
    # ========================================================================
    # INSIGHTS
    # ========================================================================
    print("\n" + "="*70)
    print("KEY INSIGHTS")
    print("="*70)
    print("""
1. WHEN DASK SHINES:
   - With large datasets that don't fit in memory
   - When you want to distribute computation across multiple machines
   - When the dataset is already partitioned
   - For operations that benefit from parallelization

2. WHEN PANDAS IS BETTER:
   - Working with smaller datasets that fit comfortably in RAM
   - Simple, quick exploratory data analysis
   - When you need the data to fit entirely in memory for complex operations
   - Lower overhead and simpler API for straightforward tasks

3. OBSERVATIONS FROM THIS BENCHMARK:
   - Pandas is often FASTER for in-memory datasets (overhead of Dask scheduler)
   - Dask's advantage grows with larger datasets and distributed systems
   - Dask shines when you need to scale beyond a single machine
   - For 5M rows on a single machine, Dask overhead may outweigh benefits

4. RECOMMENDATION:
   - Start with Pandas for datasets < 1GB
   - Use Dask for datasets > available RAM or distributed workflows
   - Consider Dask for pipelines that will scale to clusters
    """)
    
    print("\n" + "="*70)
    print("END OF BENCHMARK")
    print("="*70)

