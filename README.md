# Discord botによるminecraftサーバーwhitelistへの登録自動化

スラッシュコマンドによって，minecraftサーバーのwhitelistへの登録を自動化するDiscord bot

## コマンド

### 全ユーザーが利用可能
- `/mc help` : コマンドの説明を表示するコマンド
- `/mc register <minecraft_username>`: 自身のdiscordアカウントとminecraftアカウントを紐づけてwhitelistに登録するコマンド．実行されたら直ちにminecraftサーバーのwhitelistに登録される．すでにwhitelistに登録されている場合は，登録されているminecraftユーザー名を更新する．
- `/mc unregister`: 自身をwhitelistから削除するコマンド
- `/mc status` : 自身のwhitelist登録状況を確認するコマンド

### 管理者のみ利用可能
- `/mc admin help` : 管理者用コマンドの説明を表示するコマンド
- `/mc admin list` : whitelistに登録されているユーザーの一覧を表示する
- `/mc admin remove <minecraft_username>` : whitelistからユーザーを削除するコマンド
- `/mc admin set_log_channel` : whitelistへの登録・削除のログを送信するチャンネルを設定するコマンド．このコマンドが実行されたチャンネルにログが送信されるようになる．
- `/mc admin add_mc_rcon_server <rcon_host> <rcon_password> <rcon_port>` : minecraftサーバーのrconサーバーを追加するコマンド．registerやremoveコマンドが実行された際に，rconサーバーに接続してminecraftサーバーのwhitelistを更新するために必要．複数のrconサーバーを追加することができる．複数のrconサーバーが追加されている場合，registerやremoveコマンドが実行された際に，追加されている全てのrconサーバーに接続してminecraftサーバーのwhitelistを更新する．
- `/mc admin remove_mc_rcon_server` : minecraftサーバーのrconサーバーを削除するコマンド．ドロップダウンから削除したいrconサーバーを選択して実行する．

## 導入手順
https://discordapp.com/developers/applications/ からNew Application．

名前を決定してCreate.

Appから作ったBotを選択し，Settings > Bot からReset Token でトークンを取得. これを .env の `DISCORD_TOKEN` に貼り付ける.
Privileged Gateway Intents の `SERVER MEMBERS INTENT` をONにする.

Settings > OAuth2 > URL Generator から Scopes に `bot` を選択し，Bot Permissions に `Send Messages`, `Use Slash Commands` を選択して生成された URL からBotをサーバーに招待する.

`.env` に `ADMIN_DISCORD_ID` として管理者のDiscord IDを設定する．複数人居る場合は半角コンマ区切りで設定する．

各サーバーのwhitelist.jsonを，このディレクトリのwhitelist.jsonのシンボリックリンクとして置き換える．以下を各サーバーで実行する．
```bash
ln -s /path/to/this_dir/whitelist.json /path/to/server_dir/whitelist.json
```

# 環境構築
uv がインストールされていることを前提とする．

1. 依存関係をインストールする
```bash
uv sync
```

2. 環境変数ファイルを作成する
```bash
cp .env.example .env
```

3. `.env` を編集して最低限以下を設定する
- `DISCORD_TOKEN` : Discord Developer Portalで取得したBotトークン
- `ADMIN_DISCORD_ID` : 管理者Discord ID（複数はカンマ区切り）

4. 実行スクリプトに実行権限を付与する（初回のみ）
```bash
chmod +x run.sh
```


# 実行 & 停止

Botは `run.sh` でバックグラウンド起動する．

## 起動
```bash
./run.sh
```

- ログは `log.out` に出力される
- `log.out` は常に最大100行で維持される
- 起動時のPIDに対応する `stop.sh` が自動生成される

## 停止
```bash
./stop.sh
```

`stop.sh` は `run.sh` 実行時に毎回再生成され，対象PIDが起動していなければエラーメッセージを表示する．

# sqlite3のデータベース定義

- `guilds` テーブル: Botが参加しているサーバーの情報を保存するテーブル．
  - `guild_id` : サーバーID．主キー．
  - `log_channel_id` : whitelistへの登録・削除のログを送信するチャンネルのID．null許容．nullの場合，ログは送信されない．
- `users` テーブル: ユーザーの情報を保存するテーブル．
  - `discord_id` : ユーザーのDiscord ID．主キー．
  - `minecraft_username` : ユーザーのMinecraftユーザー名．null許容．nullの場合，ユーザーはwhitelistに登録されていないことを意味する
- `rcon_servers` テーブル: minecraftサーバーのrconサーバーの情報を保存するテーブル．
  - `id` : rconサーバーのID．主キー．
  - `guild_id` : サーバーID．外部キー．
  - `rcon_host` : rconサーバーのホスト名．
  - `rcon_port` : rconサーバーのポート番号．
  - `rcon_password` : rconサーバーのパスワード．.envの`ENCRYPTION_KEY`で暗号化して保存する．

# その他
- アカウントの紐づけや解除のコマンドが呼び出された時，rconサーバーに接続してminecraftサーバーのwhitelistを更新する．この時， `whitelist reload` によって即時反映される．
