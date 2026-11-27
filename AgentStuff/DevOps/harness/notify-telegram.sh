#!/usr/bin/env bash
# notify-telegram.sh — отправить текст в Telegram (личный чат бота).
#
# Секреты: ТОЛЬКО из AgentStuff/DevOps/private/.env (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID).
# Никогда не печатать токен/chat-id, не писать их в репо/логи/заметки.
# Только чтение vault; никаких мутаций файлов/git; ничего лишнего в сообщении.
#
# Использование:
#   notify-telegram.sh "текст"          # аргументом
#   notify-telegram.sh < file.md        # или через stdin
#   run.sh morning && notify-telegram.sh "..."   # НЕ пайпить run.sh в этот скрипт:
#                                                 # run.sh делает 2 прогона opencode + doctor;
#                                                 # используй telegram-morning.sh
set -euo pipefail

export PYTHONDONTWRITEBYTECODE=1

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRIVATE_DIR="$(cd "$SELF_DIR/../private" && pwd)"

if [[ -r "$PRIVATE_DIR/.env" ]]; then
  set -a
  # shellcheck source=/dev/null
  . "$PRIVATE_DIR/.env"
  set +a
fi

: "${TELEGRAM_BOT_TOKEN:?TELEGRAM_BOT_TOKEN не задан в private/.env}"
: "${TELEGRAM_CHAT_ID:?TELEGRAM_CHAT_ID не задан в private/.env}"

MSG="${1:-}"
if [[ -z "$MSG" ]]; then
  MSG="$(cat)"   # чтение stdin, не запись в файл
fi
[[ -n "$MSG" ]] || exit 0

exec python3 "$SELF_DIR/telegram_bot.py" send "$MSG"
