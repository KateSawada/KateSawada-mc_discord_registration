"""RCON管理"""

from mcrcon import MCRcon
from config import Config
from database import Database


class RconManager:
    """MinecraftサーバーのRCON接続を管理するクラス"""

    def __init__(self, config: Config, database: Database):
        self.config = config
        self.database = database

    async def reload_whitelist_on_servers(self, guild_id: str):
        """指定されたギルドの全てのRCONサーバーでwhitelistをリロードする

        Args:
            guild_id: DiscordギルドID
        """
        servers = self.database.get_rcon_servers(guild_id)

        for host, port, encrypted_password in servers:
            try:
                password = self.config.decrypt_password(encrypted_password)
                with MCRcon(host, password, port) as mcr:
                    mcr.command("whitelist reload")
                print(f"Reloaded whitelist on {host}:{port}")
            except Exception as e:
                print(f"Error reloading whitelist on {host}:{port}: {e}")
