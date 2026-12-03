#!/usr/bin/env bash
# commit.sh — детерминированный коммит: вечерние итоги или тематический чекпоинт.
#
# Использование:
#   commit.sh                            # итоги дня: «daily summary»
#   commit.sh -t "HELL-10 keepalive"     # тема вместо «daily summary»
#   commit.sh -b "пункт" -b "пункт"      # тело: несколько маркеров
#   commit.sh -F path/to/body.txt        # тело из файла
#   commit.sh --dry-run                  # показать, что попадёт в коммит
#
# Subject: docs(devops): <topic> — YYYY-MM-DD
# Тело: 1–5 маркеров о работе; результаты vault-lint/doctor в коммит не идут.
#
# Разрешённые пути (AGENTS.md, синхронизировано с config.env):
#   DevOpsNotes/DevOps/**, DevOpsNotes/DevOps.md, DevOpsNotes/Practice/**,
#   DevOpsNotes/Practice Theory/**, DevOpsNotes/Networks/**, AgentStuff/**, Templates/**
# Всё остальное в индекс не попадает; если там уже что-то есть — скрипт падает.

set -euo pipefail

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./config.env
source "$SELF_DIR/config.env"
ROOT="$VAULT_ROOT"

ALLOWED=("${COMMIT_PATHS[@]}")
ALLOWED_RE="$COMMIT_PATHS_RE"

DRY=0
TOPIC="daily summary"
BODY=""
BODY_FILE=""

add_body() {
  local line="$1"
  [[ -z "$line" ]] && return 0
  if [[ -n "$BODY" ]]; then
    BODY+=$'\n'"$line"
  else
    BODY="$line"
  fi
}

need_value() {
  if [[ $# -lt 2 || -z "${2:-}" ]]; then
    echo "commit.sh: $1 требует значение" >&2
    exit 2
  fi
}

while (( $# )); do
  case "$1" in
    -t|--topic)
      need_value "$1" "${2:-}"
      TOPIC="$2"
      shift 2
      ;;
    -b|--body)
      need_value "$1" "${2:-}"
      add_body "$2"
      shift 2
      ;;
    -F|--body-file)
      need_value "$1" "${2:-}"
      BODY_FILE="$2"
      shift 2
      ;;
    --dry-run)
      DRY=1
      shift
      ;;
    -h|--help)
      sed -n '2,17p' "$0"
      exit 0
      ;;
    *)
      echo "commit.sh: неизвестный аргумент $1" >&2
      exit 2
      ;;
  esac
done

if [[ -n "$BODY_FILE" ]]; then
  if [[ ! -r "$BODY_FILE" ]]; then
    echo "commit.sh: файл тела не читается: $BODY_FILE" >&2
    exit 2
  fi
  FILE_BODY="$(cat "$BODY_FILE")"
  add_body "$FILE_BODY"
fi

if [[ "$TOPIC" == *$'\n'* ]]; then
  echo "commit.sh: тема не должна содержать перевод строки" >&2
  exit 2
fi

MSG="docs(devops): ${TOPIC} — $(date +%F)"

if (( ${#MSG} > 72 )); then
  echo "commit.sh: предупреждение — subject ${#MSG} символов, длиннее 72" >&2
fi

print_body() {
  [[ -n "$BODY" ]] || return 0
  printf '%s\n' "$BODY" | sed 's/^/  /'
}

if (( DRY )); then
  # core.quotePath=false: иначе git экранирует кириллицу в C-escape и allowlist-regex не совпадает.
  PREVIEW="$(git -C "$ROOT" -c core.quotePath=false status --porcelain -- "${ALLOWED[@]}" 2>/dev/null | sed -E 's/^.{3}//' || true)"
  if [[ -z "$PREVIEW" ]]; then
    echo "итоги дня: нечего коммитить"
    exit 0
  fi
  echo "dry-run: git commit"
  echo "  subject: $MSG"
  if [[ -n "$BODY" ]]; then
    echo "  body:"
    print_body
  fi
  echo "  files:"
  printf '%s\n' "$PREVIEW" | sed 's/^/    /'
  exit 0
fi

for p in "${ALLOWED[@]}"; do
  [[ -e "$ROOT/$p" ]] && git -C "$ROOT" add -A -- "$p"
done

STAGED="$(git -C "$ROOT" -c core.quotePath=false diff --cached --name-only || true)"

if [[ -z "$STAGED" ]]; then
  echo "итоги дня: нечего коммитить"
  exit 0
fi

OUTSIDE="$(printf '%s\n' "$STAGED" | grep -vE "$ALLOWED_RE" || true)"
if [[ -n "$OUTSIDE" ]]; then
  echo "СТОП: в индексе файлы вне разрешённых путей — коммит отменён:" >&2
  printf '%s\n' "$OUTSIDE" >&2
  echo "Разбери их вручную: git -C \"$ROOT\" status --short" >&2
  exit 1
fi

if [[ -n "$BODY" ]]; then
  git -C "$ROOT" commit -m "$MSG" -m "$BODY"
else
  git -C "$ROOT" commit -m "$MSG"
fi
echo "закоммичено: $MSG"
