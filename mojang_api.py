"""Mojang API連携"""

import aiohttp
from typing import Optional


class MojangAPI:
    """Mojang APIとの通信を管理するクラス"""

    BASE_URL = "https://api.mojang.com"

    @staticmethod
    async def get_uuid_from_username(username: str) -> Optional[str]:
        """Minecraftユーザー名からUUIDを取得する

        Args:
            username: Minecraftのユーザー名

        Returns:
            UUID文字列（ハイフン付き形式）。見つからない場合はNone
        """
        url = f"{MojangAPI.BASE_URL}/users/profiles/minecraft/{username}"
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        uuid = data.get("id")
                        # UUIDをハイフン付き形式に変換
                        if uuid and len(uuid) == 32:
                            return f"{uuid[:8]}-{uuid[8:12]}-{uuid[12:16]}-{uuid[16:20]}-{uuid[20:]}"
                        return uuid
                    elif response.status == 404:
                        return None
        except Exception as e:
            print(f"Error fetching UUID: {e}")
            return None
