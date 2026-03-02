#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_FILE="$SCRIPT_DIR/log.out"
MAX_LINES=100
STOP_SCRIPT="$SCRIPT_DIR/stop.sh"

mkdir -p "$SCRIPT_DIR"
touch "$LOG_FILE"

# 起動前に既存ログを上限行数に丸める
if [ "$(wc -l < "$LOG_FILE")" -gt "$MAX_LINES" ]; then
	tail -n "$MAX_LINES" "$LOG_FILE" > "$LOG_FILE.tmp" && mv "$LOG_FILE.tmp" "$LOG_FILE"
fi

nohup bash -c '
	set -euo pipefail
	cd "'"$SCRIPT_DIR"'"

	uv run main.py 2>&1 | while IFS= read -r line; do
		printf "%s\n" "$line" >> "'"$LOG_FILE"'"

		if [ "$(wc -l < "'"$LOG_FILE"'")" -gt '"$MAX_LINES"' ]; then
			tail -n '"$MAX_LINES"' "'"$LOG_FILE"'" > "'"$LOG_FILE"'.tmp" && mv "'"$LOG_FILE"'.tmp" "'"$LOG_FILE"'"
		fi
	done
' >/dev/null 2>&1 &

BOT_PID=$!

cat > "$STOP_SCRIPT" <<EOF
#!/usr/bin/env bash
set -euo pipefail

BOT_PID=$BOT_PID

if ! kill -0 "\$BOT_PID" 2>/dev/null; then
  echo "Process \$BOT_PID is not running."
  exit 1
fi

kill "\$BOT_PID"
echo "Stopped bot process: \$BOT_PID"
EOF

chmod +x "$STOP_SCRIPT"

echo "Started bot in background. PID: $BOT_PID"
echo "Log: $LOG_FILE (max ${MAX_LINES} lines)"
echo "Stop command: $STOP_SCRIPT"
