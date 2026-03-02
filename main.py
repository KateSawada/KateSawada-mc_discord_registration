from dotenv import load_dotenv

load_dotenv()

import os

class Application:
    WHITELIST_JSON_PATH: str = "whitelist.json"
    def __init__(self):
        # ADMIN_DISCORD_ID が環境変数に存在するか確認．存在しなければエラーを出力して終了する．
        admin_discord_ids = os.getenv("ADMIN_DISCORD_ID").split(",") if os.getenv("ADMIN_DISCORD_ID") else []
        self.admin_discord_ids: list[str] = [str(id).strip() for id in admin_discord_ids]
        if not self.admin_discord_ids:
            print("Error: ADMIN_DISCORD_ID is not set in .env file.")
            exit(1)

        # ENCRYPTION_KEY が環境変数に存在するか確認．存在しなければランダムなキーを生成して環境変数に設定する．
        self.encryption_key: str = os.getenv("ENCRYPTION_KEY")
        if not self.encryption_key:
            self.encryption_key = os.urandom(32).hex()
            os.environ["ENCRYPTION_KEY"] = self.encryption_key
            with open(".env", "a") as f:
                f.write(f"\nENCRYPTION_KEY={self.encryption_key}\n")
            print("Warning: ENCRYPTION_KEY is not set in .env file. A random key has been generated and set as an environment variable.")

        # WHITELIST_JSON_PATH が存在しない場合は空の JSON ファイルを作成する．
        if not os.path.exists(self.WHITELIST_JSON_PATH):
            with open(self.WHITELIST_JSON_PATH, "w") as f:
                f.write("{}")
            print(f"Created empty whitelist file at {self.WHITELIST_JSON_PATH}")

    def is_admin(self, discord_id: str) -> bool:
        return str(discord_id) in self.admin_discord_ids


if __name__ == "__main__":
    app = Application()
