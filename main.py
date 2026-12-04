import asyncio
from os import getenv
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv
from routers import router


load_dotenv()
tokeen = getenv("BOT_TOKEN")

dp = Dispatcher(storage=MemoryStorage())

dp.include_router(router)

async def main():
    bot = Bot(token=tokeen)
    print("sosi")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())