#!/usr/bin/env bash
# telegram-morning.sh — утренний ритуал + доставка плана в Telegram.
#
# 1) run.sh morning: существующий harness (harness/prompts/morning.md + harness/prompts/plan.md,
#    ПИШЕТ Board ## Сегодня, создаёт session-state/temp brief, opencode run --auto,
#    НЕ коммитит, только учебный контур).
# 2) missed.py: Review Queue + Board «Отложено» + фактчек → DevOps/Missed.md.
# 3) telegram_bot.py morning: короткий план из Board в Telegram (HTML, без md-файлов).
#
# Секреты — только из private/.env; не печатать; не писать в репо/заметки.
# Порядок важен: run.sh запускается ДО чтения .env, чтобы токен не попал
# в окружение агента (opencode run наследует env процесса).
set -euo pipefail

export PYTHONDONTWRITEBYTECODE=1

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRIVATE_DIR="$(cd "$SELF_DIR/../private" && pwd)"
export VAULT_ROOT="${VAULT_ROOT:-$(cd "$SELF_DIR/../../.." && pwd)}"

# Упали — сообщить, а не молчать (так 2026-11-26 вечерний ритуал пропал бесследно).
notify_fail() {
  local rc=$?
  set +e
  if [[ -r "$PRIVATE_DIR/.env" ]]; then
    set -a
    # shellcheck source=/dev/null
    . "$PRIVATE_DIR/.env"
    set +a
  fi
  python3 "$SELF_DIR/telegram_bot.py" send \
    "⚠️ Утренний ритуал упал (код $rc). Board мог не обновиться или план не собран.
Журнал: journalctl --user -u devops-telegram-morning.service -n 50" || true
  exit "$rc"
}
trap notify_fail ERR

"$SELF_DIR/run.sh" morning

# Единый список пропущенного: Review Queue + Board + фактчек → Missed.md
python3 "$SELF_DIR/missed.py" || echo "missed.py: не обновился" >&2

if [[ -r "$PRIVATE_DIR/.env" ]]; then
  set -a
  # shellcheck source=/dev/null
  . "$PRIVATE_DIR/.env"
  set +a
fi

: "${TELEGRAM_BOT_TOKEN:?TELEGRAM_BOT_TOKEN не задан в private/.env}"
: "${TELEGRAM_CHAT_ID:?TELEGRAM_CHAT_ID не задан в private/.env}"

exec python3 "$SELF_DIR/telegram_bot.py" morning
