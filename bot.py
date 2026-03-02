"""Discord Botクラス"""

import discord
from discord import app_commands
from config import Config
from database import Database
from whitelist import WhitelistManager
from rcon_manager import RconManager
from commands.user_commands import setup_user_commands
from commands.admin_commands import setup_admin_commands


class MinecraftBot(discord.Client):
    """Minecraft Whitelist管理用Discord Bot"""

    def __init__(
        self,
        config: Config,
        database: Database,
        whitelist_manager: WhitelistManager,
        rcon_manager: RconManager,
    ):
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)
        self.config = config
        self.database = database
        self.whitelist_manager = whitelist_manager
        self.rcon_manager = rcon_manager

        self._setup_commands()

    def _setup_commands(self):
        """コマンドをセットアップする"""
        # mcコマンドグループ
        mc_group = app_commands.Group(
            name="mc", description="Minecraft whitelist management"
        )

        # 一般ユーザー向けコマンド
        setup_user_commands(
            mc_group,
            self.config,
            self.database,
            self.whitelist_manager,
            self.rcon_manager,
            self,
        )

        # 管理者向けコマンド
        admin_group = setup_admin_commands(
            mc_group,
            self.config,
            self.database,
            self.whitelist_manager,
            self.rcon_manager,
            self,
        )

        self.tree.add_command(mc_group)

    async def setup_hook(self):
        """Bot起動時のセットアップ"""
        await self.tree.sync()

    async def on_ready(self):
        """Bot準備完了時の処理"""
        print(f"Logged in as {self.user}")

        # ギルドを登録
        for guild in self.guilds:
            self.database.register_guild(str(guild.id))
