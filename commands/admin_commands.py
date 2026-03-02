"""管理者向けコマンド"""

import discord
from discord import app_commands
from config import Config
from database import Database
from whitelist import WhitelistManager
from mojang_api import MojangAPI
from rcon_manager import RconManager


def setup_admin_commands(
    mc_group: app_commands.Group,
    config: Config,
    database: Database,
    whitelist_manager: WhitelistManager,
    rcon_manager: RconManager,
    bot: discord.Client,
):
    """管理者向けコマンドをセットアップする"""

    # admin サブグループ
    admin_group = app_commands.Group(
        name="admin", description="管理者用コマンド", parent=mc_group
    )

    @admin_group.command(name="help", description="管理者用コマンドの説明を表示")
    async def admin_help_command(interaction: discord.Interaction):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        embed = discord.Embed(
            title="Minecraft Whitelist Bot - 管理者ヘルプ", color=discord.Color.red()
        )
        embed.add_field(
            name="/mc admin list",
            value="whitelistに登録されているユーザーの一覧を表示",
            inline=False,
        )
        embed.add_field(
            name="/mc admin remove <minecraft_username>",
            value="whitelistからユーザーを削除",
            inline=False,
        )
        embed.add_field(
            name="/mc admin set_log_channel",
            value="このチャンネルをログチャンネルとして設定",
            inline=False,
        )
        embed.add_field(
            name="/mc admin add_mc_rcon_server",
            value="MinecraftサーバーのRCONサーバーを追加",
            inline=False,
        )
        embed.add_field(
            name="/mc admin remove_mc_rcon_server",
            value="MinecraftサーバーのRCONサーバーを削除",
            inline=False,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @admin_group.command(
        name="list", description="whitelistに登録されているユーザーの一覧を表示"
    )
    async def admin_list_command(interaction: discord.Interaction):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        whitelist = whitelist_manager.read_whitelist()
        if not whitelist:
            await interaction.response.send_message(
                "whitelistにユーザーが登録されていません。", ephemeral=True
            )
            return

        embed = discord.Embed(title="Whitelist登録ユーザー", color=discord.Color.blue())
        for entry in whitelist:
            embed.add_field(
                name=entry.get("name", "Unknown"),
                value=f"UUID: `{entry.get('uuid', 'Unknown')}`",
                inline=False,
            )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @admin_group.command(name="remove", description="whitelistからユーザーを削除")
    @app_commands.describe(minecraft_username="削除するMinecraftユーザー名")
    async def admin_remove_command(
        interaction: discord.Interaction, minecraft_username: str
    ):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)

        # UUIDを取得
        uuid = await MojangAPI.get_uuid_from_username(minecraft_username)
        if not uuid:
            await interaction.followup.send(
                f"エラー: ユーザー名 `{minecraft_username}` が見つかりませんでした。",
                ephemeral=True,
            )
            return

        # whitelistから削除
        whitelist_manager.remove_user(uuid)

        # データベースから削除
        database.remove_user_by_minecraft_username(minecraft_username)

        # RCONサーバーでリロード
        await rcon_manager.reload_whitelist_on_servers(str(interaction.guild.id))

        # ログチャンネルに送信
        log_channel_id = database.get_log_channel_id(str(interaction.guild.id))
        if log_channel_id:
            log_channel = bot.get_channel(int(log_channel_id))
            if log_channel:
                await log_channel.send(
                    f"❌ 管理者 {interaction.user.mention} が `{minecraft_username}` をwhitelistから削除しました。"
                )

        await interaction.followup.send(
            f"✅ `{minecraft_username}` をwhitelistから削除しました。",
            ephemeral=True,
        )

    @admin_group.command(
        name="set_log_channel", description="このチャンネルをログチャンネルとして設定"
    )
    async def admin_set_log_channel_command(interaction: discord.Interaction):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        database.set_log_channel(
            str(interaction.guild.id), str(interaction.channel.id)
        )

        await interaction.response.send_message(
            f"✅ このチャンネルをログチャンネルとして設定しました。", ephemeral=True
        )

    @admin_group.command(
        name="add_mc_rcon_server", description="MinecraftサーバーのRCONサーバーを追加"
    )
    @app_commands.describe(
        rcon_host="RCONサーバーのホスト名",
        rcon_password="RCONパスワード",
        rcon_port="RCONポート番号（デフォルト: 25575）",
    )
    async def admin_add_rcon_server_command(
        interaction: discord.Interaction,
        rcon_host: str,
        rcon_password: str,
        rcon_port: int = 25575,
    ):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        encrypted_password = config.encrypt_password(rcon_password)
        database.add_rcon_server(
            str(interaction.guild.id), rcon_host, rcon_port, encrypted_password
        )

        await interaction.response.send_message(
            f"✅ RCONサーバー `{rcon_host}:{rcon_port}` を追加しました。",
            ephemeral=True,
        )

    @admin_group.command(
        name="remove_mc_rcon_server", description="MinecraftサーバーのRCONサーバーを削除"
    )
    async def admin_remove_rcon_server_command(interaction: discord.Interaction):
        if not config.is_admin(str(interaction.user.id)):
            await interaction.response.send_message(
                "エラー: このコマンドは管理者のみ使用できます。", ephemeral=True
            )
            return

        servers = database.get_rcon_servers_with_id(str(interaction.guild.id))

        if not servers:
            await interaction.response.send_message(
                "削除できるRCONサーバーがありません。", ephemeral=True
            )
            return

        # ドロップダウンメニューを作成
        class RconServerSelect(discord.ui.Select):
            def __init__(self):
                options = [
                    discord.SelectOption(label=f"{host}:{port}", value=str(server_id))
                    for server_id, host, port in servers
                ]
                super().__init__(
                    placeholder="削除するRCONサーバーを選択してください", options=options
                )

            async def callback(self, interaction: discord.Interaction):
                server_id = int(self.values[0])
                database.remove_rcon_server(server_id)
                await interaction.response.send_message(
                    "✅ RCONサーバーを削除しました。", ephemeral=True
                )

        view = discord.ui.View()
        view.add_item(RconServerSelect())
        await interaction.response.send_message(
            "削除するRCONサーバーを選択してください:", view=view, ephemeral=True
        )

    return admin_group
