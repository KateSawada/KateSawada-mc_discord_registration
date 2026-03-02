"""whitelist.json管理"""

import json
import os
from config import Config


class WhitelistManager:
    """Minecraftのwhitelist.jsonを管理するクラス"""

    def __init__(self, config: Config):
        self.whitelist_path = config.WHITELIST_JSON_PATH
        self._ensure_whitelist_exists()

    def _ensure_whitelist_exists(self):
        """whitelist.jsonが存在しない場合は空の配列を作成する"""
        if not os.path.exists(self.whitelist_path):
            with open(self.whitelist_path, "w") as f:
                f.write("[]")
            print(f"Created empty whitelist file at {self.whitelist_path}")

    def read_whitelist(self) -> list[dict]:
        """whitelist.jsonを読み込む"""
        try:
            with open(self.whitelist_path, "r") as f:
                return json.load(f)
        except:
            return []

    def write_whitelist(self, whitelist: list[dict]):
        """whitelist.jsonに書き込む"""
        with open(self.whitelist_path, "w") as f:
            json.dump(whitelist, f, indent=2)

    def add_user(self, username: str, uuid: str):
        """whitelistにユーザーを追加する"""
        whitelist = self.read_whitelist()
        # 既存のエントリーを削除（重複回避）
        whitelist = [entry for entry in whitelist if entry.get("uuid") != uuid]
        # 新しいエントリーを追加
        whitelist.append({"uuid": uuid, "name": username})
        self.write_whitelist(whitelist)

    def remove_user(self, uuid: str):
        """whitelistからユーザーを削除する"""
        whitelist = self.read_whitelist()
        whitelist = [entry for entry in whitelist if entry.get("uuid") != uuid]
        self.write_whitelist(whitelist)
