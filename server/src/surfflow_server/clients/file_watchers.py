# coding=utf-8
import asyncio
from watchfiles import awatch

async def main():
    async for changes in awatch('/Users/andersc/Downloads'):
        print(changes)

asyncio.run(main())
