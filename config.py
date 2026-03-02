"""アプリケーション設定とグローバル定数"""

from dotenv import load_dotenv
import os
from cryptography.fernet import Fernet

load_dotenv()


class Config:
    """アプリケーション設定クラス"""

    WHITELIST_JSON_PATH: str = "whitelist.json"
    DB_PATH: str = "bot_data.db"

    def __init__(self):
        # ADMIN_DISCORD_ID が環境変数に存在するか確認
        admin_discord_ids = (
            os.getenv("ADMIN_DISCORD_ID").split(",")
            if os.getenv("ADMIN_DISCORD_ID")
            else []
        )
        self.admin_discord_ids: list[str] = [str(id).strip() for id in admin_discord_ids]
        if not self.admin_discord_ids:
            print("Error: ADMIN_DISCORD_ID is not set in .env file.")
            exit(1)

        # ENCRYPTION_KEY が環境変数に存在するか確認
        self.encryption_key: str = os.getenv("ENCRYPTION_KEY")
        if not self.encryption_key:
            self.encryption_key = Fernet.generate_key().decode()
            os.environ["ENCRYPTION_KEY"] = self.encryption_key
            with open(".env", "a") as f:
                f.write(f"\nENCRYPTION_KEY={self.encryption_key}\n")
            print(
                "Warning: ENCRYPTION_KEY is not set in .env file. "
                "A random key has been generated and set as an environment variable."
            )

        self.cipher = Fernet(self.encryption_key.encode())

        # DISCORD_TOKEN の確認
        self.discord_token = os.getenv("DISCORD_TOKEN")
        if not self.discord_token:
            print("Error: DISCORD_TOKEN is not set in .env file.")
            exit(1)

    def is_admin(self, discord_id: str) -> bool:
        """指定されたDiscord IDが管理者かどうかを確認する"""
        return str(discord_id) in self.admin_discord_ids

    def encrypt_password(self, password: str) -> str:
        """パスワードを暗号化する"""
        return self.cipher.encrypt(password.encode()).decode()

    def decrypt_password(self, encrypted_password: str) -> str:
        """パスワードを復号化する"""
        return self.cipher.decrypt(encrypted_password.encode()).decode()
