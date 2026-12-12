import asyncio
import time

import httpx


async def send_requests(endpoint: str, count: int = 10) -> tuple[float, list[httpx.Response]]:
    url = f"http://127.0.0.1:8000/{endpoint}"
    start = time.time()

    async with httpx.AsyncClient(timeout=120.0) as client:
        tasks = [client.get(url) for _ in range(count)]
        responses = await asyncio.gather(*tasks)

    total_time = time.time() - start
    return total_time, responses


def print_table(rows: list[tuple[str, int, float, int]]) -> None:
    headers = ("Endpoint", "Requests", "Total Time (s)", "OK (200)")
    col_widths = [
        max(len(headers[0]), *(len(r[0]) for r in rows)),
        max(len(headers[1]), *(len(str(r[1])) for r in rows)),
        max(len(headers[2]), *(len(f"{r[2]:.2f}s") for r in rows)),
        max(len(headers[3]), *(len(str(r[3])) for r in rows)),
    ]

    def fmt_row(vals: tuple[str, str, str, str]) -> str:
        return " | ".join(val.ljust(w) for val, w in zip(vals, col_widths))

    separator = "-+-".join("-" * w for w in col_widths)
    print(fmt_row(headers))
    print(separator)
    for ep, cnt, duration, ok_count in rows:
        print(fmt_row((ep, str(cnt), f"{duration:.2f}s", str(ok_count))))


async def main() -> None:
    endpoints = ["cpu-bound-sync", "cpu-bound-async", "io-bound-sync", "io-bound-async"]
    count = 10
    results_table: list[tuple[str, int, float, int]] = []

    print(f"Запуск benchmark з {count} паралельних запитів для кожного ендпоінту...\n")
    for endpoint in endpoints:
        print(f"Тестування: {endpoint}")
        total_time, responses = await send_requests(endpoint, count=count)
        ok_count = sum(1 for r in responses if r.status_code == 200)
        print(f"  Загальний час: {total_time:.2f}s\n")
        results_table.append((endpoint, count, total_time, ok_count))

    print("=== Підсумкова таблиця ===")
    print_table(results_table)


if __name__ == "__main__":
    asyncio.run(main())