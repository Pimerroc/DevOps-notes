#!/usr/bin/env bash
# ritual-fail.sh — сообщить в Telegram, что ритуал упал, и почему.
#
# Запускается systemd через OnFailure=devops-ritual-notify@%i.service.
# Читает последние строки журнала юнита, вытаскивает ошибку, шлёт короткий текст.
# Секреты — только из private/.env (notify-telegram.sh); в лог не печатаются.
set -euo pipefail

MODE="${1:-unknown}"
SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
UNIT="devops-ritual@${MODE}.service"

ERR="$(journalctl --user -u "$UNIT" -n 12 --no-pager 2>/dev/null \
  | grep -E 'Error|error|Free usage|Insufficient|quota|FAILURE' \
  | tail -1 | cut -c1-300)"
[[ -n "$ERR" ]] || ERR="см. journalctl --user -u $UNIT"

exec "$SELF_DIR/notify-telegram.sh" "⚠️ Ритуал ${MODE} не прошёл: ${ERR}"
