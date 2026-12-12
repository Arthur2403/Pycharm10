import asyncio
import time

from fastapi import FastAPI

app = FastAPI(title="Async vs Sync Benchmark")


def fibonacci(n: int) -> int:
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@app.get("/cpu-bound-sync")
def cpu_sync():
    start = time.time()
    result = fibonacci(35)
    duration = time.time() - start
    return {"mode": "cpu_sync", "result": result, "duration": round(duration, 2)}


@app.get("/cpu-bound-async")
async def cpu_async():
    start = time.time()
    result = fibonacci(35)
    duration = time.time() - start
    return {"mode": "cpu_async", "result": result, "duration": round(duration, 2)}


@app.get("/io-bound-sync")
def io_sync():
    start = time.time()
    time.sleep(1)
    duration = time.time() - start
    return {"mode": "io_sync", "duration": round(duration, 2)}


@app.get("/io-bound-async")
async def io_async():
    start = time.time()
    await asyncio.sleep(1)
    duration = time.time() - start
    return {"mode": "io_async", "duration": round(duration, 2)}