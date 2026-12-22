"""Run the Telegram bot as a standalone polling worker."""
import asyncio

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import PATH, load_config
from app.tg_bot.bot import bot, dp, bot_preparation


async def main() -> None:
    config = load_config(PATH / ".env")
    engine = create_async_engine(config.get_db_url())
    bot.async_session_maker = async_sessionmaker(engine, expire_on_commit=False)
    bot.redis = Redis(host=config.REDIS_HOST, port=config.REDIS_PORT, db=0)
    try:
        await bot_preparation()
        await dp.start_polling(bot)
    finally:
        await bot.redis.aclose()
        await engine.dispose()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
