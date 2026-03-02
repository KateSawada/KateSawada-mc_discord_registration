"""データベース操作関連の処理"""

import sqlite3
from typing import Optional
from config import Config


class Database:
    """データベース操作クラス"""

    def __init__(self, config: Config):
        self.config = config
        self.db_path = config.DB_PATH
        self.init_database()

    def init_database(self):
        """データベースを初期化する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # guildsテーブル
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS guilds (
                guild_id TEXT PRIMARY KEY,
                log_channel_id TEXT
            )
        """)

        # usersテーブル
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                discord_id TEXT PRIMARY KEY,
                minecraft_username TEXT
            )
        """)

        # rcon_serversテーブル
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rcon_servers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id TEXT,
                rcon_host TEXT,
                rcon_port INTEGER,
                rcon_password TEXT,
                FOREIGN KEY (guild_id) REFERENCES guilds(guild_id)
            )
        """)

        conn.commit()
        conn.close()

    # Guild関連
    def register_guild(self, guild_id: str):
        """ギルドを登録する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO guilds (guild_id) VALUES (?)", (guild_id,))
        conn.commit()
        conn.close()

    def get_log_channel_id(self, guild_id: str) -> Optional[str]:
        """ログチャンネルIDを取得する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT log_channel_id FROM guilds WHERE guild_id = ?", (guild_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result and result[0] else None

    def set_log_channel(self, guild_id: str, channel_id: str):
        """ログチャンネルを設定する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO guilds (guild_id, log_channel_id)
            VALUES (?, ?)
            ON CONFLICT(guild_id)
            DO UPDATE SET log_channel_id = excluded.log_channel_id
            """,
            (guild_id, channel_id),
        )
        conn.commit()
        conn.close()

    # User関連
    def get_minecraft_username(self, discord_id: str) -> Optional[str]:
        """Discord IDからMinecraftユーザー名を取得する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT minecraft_username FROM users WHERE discord_id = ?", (discord_id,)
        )
        result = cursor.fetchone()
        conn.close()
        return result[0] if result and result[0] else None

    def register_user(self, discord_id: str, minecraft_username: str):
        """ユーザーを登録する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO users (discord_id, minecraft_username) VALUES (?, ?)",
            (discord_id, minecraft_username),
        )
        conn.commit()
        conn.close()

    def unregister_user(self, discord_id: str):
        """ユーザーを削除する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE discord_id = ?", (discord_id,))
        conn.commit()
        conn.close()

    def remove_user_by_minecraft_username(self, minecraft_username: str):
        """Minecraftユーザー名でユーザーを削除する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM users WHERE minecraft_username = ?", (minecraft_username,)
        )
        conn.commit()
        conn.close()

    # RCON Server関連
    def add_rcon_server(
        self, guild_id: str, host: str, port: int, encrypted_password: str
    ):
        """RCONサーバーを追加する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO guilds (guild_id) VALUES (?)", (guild_id,))
        cursor.execute(
            "INSERT INTO rcon_servers (guild_id, rcon_host, rcon_port, rcon_password) VALUES (?, ?, ?, ?)",
            (guild_id, host, port, encrypted_password),
        )
        conn.commit()
        conn.close()

    def get_rcon_servers(self, guild_id: str) -> list[tuple[str, int, str]]:
        """ギルドのRCONサーバー一覧を取得する (host, port, encrypted_password)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT rcon_host, rcon_port, rcon_password FROM rcon_servers WHERE guild_id = ?",
            (guild_id,),
        )
        servers = cursor.fetchall()
        conn.close()
        return servers

    def get_rcon_servers_with_id(self, guild_id: str) -> list[tuple[int, str, int]]:
        """ギルドのRCONサーバー一覧をIDつきで取得する (id, host, port)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, rcon_host, rcon_port FROM rcon_servers WHERE guild_id = ?",
            (guild_id,),
        )
        servers = cursor.fetchall()
        conn.close()
        return servers

    def remove_rcon_server(self, server_id: int):
        """RCONサーバーを削除する"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM rcon_servers WHERE id = ?", (server_id,))
        conn.commit()
        conn.close()
