"""Minecraft Discord Whitelist Bot - エントリーポイント"""

import asyncio
from config import Config
from database import Database
from whitelist import WhitelistManager
from rcon_manager import RconManager
from bot import MinecraftBot


async def main():
    """アプリケーションのエントリーポイント"""
    # 設定を読み込み
    config = Config()

    # 各コンポーネントを初期化
    database = Database(config)
    whitelist_manager = WhitelistManager(config)
    rcon_manager = RconManager(config, database)

    # Botを起動
    bot = MinecraftBot(config, database, whitelist_manager, rcon_manager)
    await bot.start(config.discord_token)


if __name__ == "__main__":
    asyncio.run(main())
