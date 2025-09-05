import math, time, os, statistics
from typing import List
import matplotlib.pyplot as plt
from tqdm import tqdm


def _make_is_prime_array(n: int) -> bytearray:
    """Retorna bytearray is_prime[0..n] (1 = primo, 0 = não)."""
    if n < 2:
        arr = bytearray(n + 1)
        if n >= 2:
            arr[2] = 1
        return arr

    is_prime = bytearray(b'\x01') * (n + 1)
    is_prime[0:2] = b'\x00\x00'  # 0 e 1 não são primos

    # marcar pares (>=4) sem criar slices temporários para medir len()
    if n >= 4:
        start = 4
        cnt = ((n - start) // 2) + 1
        is_prime[start : n + 1 : 2] = b'\x00' * cnt

    mv = memoryview(is_prime)  # acesso mais rápido às fatias
    limit = math.isqrt(n)

    # apenas ímpares: i = 3,5,7,...
    for i in range(3, limit + 1, 2):
        if mv[i]:
            start = i * i
            if start > n:
                break
            step = 2 * i
            cnt = ((n - start) // step) + 1
            mv[start : n + 1 : step] = b'\x00' * cnt

    return is_prime


def sieve_range(n: int) -> List[int]:
    """Retorna a lista de primos em [1..n]. Muito rápido para intervalos contíguos."""
    if n < 2:
        return []
    is_prime = _make_is_prime_array(n)
    # coletar primos: 2 + ímpares verificados
    primes = [2]
    append = primes.append
    mv = memoryview(is_prime)
    for i in range(3, n + 1, 2):
        if mv[i]:
            append(i)
    return primes


def sieve(nums: List[int]) -> List[int]:
    """
    Wrapper que detecta intervalo contíguo 1..n e usa sieve_range(n).
    Caso contrário, gera a tabela is_prime até max(nums) e filtra mantendo ordem/duplicatas.
    """
    if not nums:
        return []
    n = max(nums)

    # detecção rápida de intervalo contíguo 1..n (padrão do seu uso)
    if len(nums) == n and nums[0] == 1 and nums[-1] == n:
        return sieve_range(n)

    # caminho genérico: constrói tabela de primos até n e filtra
    is_prime = _make_is_prime_array(n)
    mv = memoryview(is_prime)
    return [x for x in nums if 0 <= x <= n and mv[x]]


os.system("cls")  # opcional

vals: List[tuple[int, float]] = []
i = 1
repeats = 5                      # medições por i
max_iters = 9_000_000            # proteção contra loop infinito, ajustável

sieve_fast = sieve_range         # caminho otimizado para intervalos 1..n
pbar = tqdm(desc="Testing Performance", unit="n")

try:
    while i <= max_iters:
        # warm-up para reduzir jitter de primeira chamada
        sieve_fast(i)

        times = []
        for _ in range(repeats):
            start = time.perf_counter()
            sieve_fast(i)
            times.append(time.perf_counter() - start)

        mean_time = statistics.mean(times)
        vals.append((i, mean_time))

        pbar.update(1)
        pbar.set_postfix({"t(s)": f"{mean_time:.6f}"})

        if mean_time > 1.0:
            break

        i += 1

finally:
    pbar.close()

# Plot
if vals:
    x, y = zip(*vals)
    plt.figure(figsize=(8, 5))
    plt.plot(x, y, linewidth=1)
    plt.title("Sieve of Eratosthenes Performance (sieve_range)")
    plt.xlabel("Input Size (n)")
    plt.ylabel("Time (seconds)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()
