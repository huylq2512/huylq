"""Async, await, timeout và cancellation — ví dụ chạy độc lập."""
import asyncio

async def fetch(code):
    await asyncio.sleep(0.01)  # mô phỏng I/O, không gọi mạng
    return code.lower()

async def main():
    async with asyncio.timeout(2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(fetch(code)) for code in ["A", "B"]]
    print([task.result() for task in tasks])  # ['a', 'b']

if __name__ == "__main__":
    asyncio.run(main())
