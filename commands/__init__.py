"""コマンド定義パッケージ"""

from .user_commands import setup_user_commands
from .admin_commands import setup_admin_commands

__all__ = ["setup_user_commands", "setup_admin_commands"]
