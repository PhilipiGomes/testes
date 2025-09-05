import time
import random

def median_of_three(arr, i, j, k):
    return sorted([arr[i], arr[j], arr[k]])[1]

def median_of_three2(arr, i, j, k):
    a, b, c = arr[i], arr[j], arr[k]
    if a < b:
        return j if b < c else (k if a < c else i)
    else:
        return i if a < c else (k if b < c else j)
    
    
def benchmark_median_of_three():
    times_sorted = []
    times_unsorted = []
    arr = random.sample(range(100), 5)
    for _ in range(10000):
        i, j, k = random.sample(range(len(arr)), 3)
        start = time.perf_counter()
        median_of_three(arr, i, j, k)
        times_sorted.append(time.perf_counter() - start)

        start = time.perf_counter()
        median_of_three2(arr, i, j, k)
        times_unsorted.append(time.perf_counter() - start)
    
    print(f"Average time ( sorted ): {sum(times_sorted) / len(times_sorted):.10f}")
    print(f"Average time (unsorted): {sum(times_unsorted) / len(times_unsorted):.10f}")
    
benchmark_median_of_three()