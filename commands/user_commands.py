"""一般ユーザー向けコマンド"""

import discord
from discord import app_commands
from config import Config
from database import Database
from whitelist import WhitelistManager
from mojang_api import MojangAPI
from rcon_manager import RconManager


def setup_user_commands(
    mc_group: app_commands.Group,
    config: Config,
    database: Database,
    whitelist_manager: WhitelistManager,
    rcon_manager: RconManager,
    bot: discord.Client,
):
    """一般ユーザー向けコマンドをセットアップする"""

    async def send_user_command_log(
        interaction: discord.Interaction, command_name: str, detail: str
    ):
        if not interaction.guild:
            return

        log_channel_id = database.get_log_channel_id(str(interaction.guild.id))
        if not log_channel_id:
            return

        log_channel = bot.get_channel(int(log_channel_id))
        if not log_channel:
            return

        await log_channel.send(
            f"📝 {interaction.user.mention} が `/mc {command_name}` を実行: {detail}"
        )

    @mc_group.command(name="help", description="コマンドの説明を表示")
    async def help_command(interaction: discord.Interaction):
        embed = discord.Embed(
            title="Minecraft Whitelist Bot - ヘルプ", color=discord.Color.green()
        )
        embed.add_field(
            name="/mc register <minecraft_username>",
            value="自身のDiscordアカウントとMinecraftアカウントを紐づけてwhitelistに登録",
            inline=False,
        )
        embed.add_field(
            name="/mc unregister", value="自身をwhitelistから削除", inline=False
        )
        embed.add_field(
            name="/mc status", value="自身のwhitelist登録状況を確認", inline=False
        )
        embed.add_field(name="/mc help", value="このヘルプを表示", inline=False)
        if config.is_admin(str(interaction.user.id)):
            embed.add_field(
                name="/mc admin help",
                value="管理者用コマンドの説明を表示",
                inline=False,
            )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @mc_group.command(
        name="register", description="Minecraftアカウントをwhitelistに登録"
    )
    @app_commands.describe(minecraft_username="Minecraftのユーザー名")
    async def register_command(
        interaction: discord.Interaction, minecraft_username: str
    ):
        await interaction.response.defer(ephemeral=True)

        # UUIDを取得
        uuid = await MojangAPI.get_uuid_from_username(minecraft_username)
        if not uuid:
            await interaction.followup.send(
                f"エラー: ユーザー名 `{minecraft_username}` が見つかりませんでした。",
                ephemeral=True,
            )
            await send_user_command_log(
                interaction,
                "register",
                f"失敗（ユーザー名 `{minecraft_username}` が見つかりません）",
            )
            return

        # データベースに登録
        database.register_user(str(interaction.user.id), minecraft_username)

        # whitelistに追加
        whitelist_manager.add_user(minecraft_username, uuid)

        # RCONサーバーでリロード
        await rcon_manager.reload_whitelist_on_servers(str(interaction.guild.id))

        await send_user_command_log(
            interaction,
            "register",
            f"`{minecraft_username}` をwhitelistに登録しました",
        )

        await interaction.followup.send(
            f"✅ `{minecraft_username}` をwhitelistに登録しました！",
            ephemeral=True,
        )

    @mc_group.command(name="unregister", description="自身をwhitelistから削除")
    async def unregister_command(interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        # データベースから取得
        minecraft_username = database.get_minecraft_username(str(interaction.user.id))
        if not minecraft_username:
            await interaction.followup.send(
                "エラー: あなたはwhitelistに登録されていません。",
                ephemeral=True,
            )
            await send_user_command_log(
                interaction,
                "unregister",
                "失敗（whitelist未登録）",
            )
            return

        # UUIDを取得
        uuid = await MojangAPI.get_uuid_from_username(minecraft_username)
        if uuid:
            # whitelistから削除
            whitelist_manager.remove_user(uuid)

        # データベースから削除
        database.unregister_user(str(interaction.user.id))

        # RCONサーバーでリロード
        await rcon_manager.reload_whitelist_on_servers(str(interaction.guild.id))

        await send_user_command_log(
            interaction,
            "unregister",
            f"`{minecraft_username}` をwhitelistから削除しました",
        )

        await interaction.followup.send(
            f"✅ whitelistから削除しました。", ephemeral=True
        )

    @mc_group.command(name="status", description="自身のwhitelist登録状況を確認")
    async def status_command(interaction: discord.Interaction):
        minecraft_username = database.get_minecraft_username(str(interaction.user.id))

        if minecraft_username:
            await interaction.response.send_message(
                f"あなたは `{minecraft_username}` としてwhitelistに登録されています。",
                ephemeral=True,
            )
            await send_user_command_log(
                interaction,
                "status",
                f"登録中（`{minecraft_username}`）",
            )
        else:
            await interaction.response.send_message(
                "あなたはwhitelistに登録されていません。",
                ephemeral=True,
            )
            await send_user_command_log(
                interaction,
                "status",
                "未登録",
            )
