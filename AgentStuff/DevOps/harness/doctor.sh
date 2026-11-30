#!/usr/bin/env bash
# doctor.sh — сенсор дрифта harness: пути, юниты, allowlist, застарелые ссылки, Board.
#
# Использование:
#   doctor.sh            # все проверки; exit 1 при [fail], [warn] не мешают
#   doctor.sh --quiet    # только [fail]/[warn]
#
# Назначение: ловить последствия переименований до того, как упадёт ритуал
# (кейс 2026-11-13: 203/EXEC — путь зашит в 6 местах, обновили одно).
# Запускается в утреннем ритуале; можно вручную после любого переноса.

set -uo pipefail

SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./config.env
source "$SELF_DIR/config.env"

QUIET=0
for a in "$@"; do
  case "$a" in
    --quiet) QUIET=1 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "doctor.sh: неизвестный аргумент $a" >&2; exit 2 ;;
  esac
done

FAIL=0
WARN=0
ok()   { (( QUIET )) || printf '[ok]   %s\n' "$1"; }
warn() { WARN=$((WARN+1)); printf '[warn] %s\n' "$1"; }
fail() { FAIL=$((FAIL+1)); printf '[fail] %s\n' "$1"; }

# 1. Пути из config.env существуют
for var in VAULT_ROOT AGENTSTUFF_ROOT HARNESS_ROOT PRACTICE_CODE_ROOT PRACTICE_NOTES_ROOT LIVECODING_ROOT TEMPLATES_ROOT; do
  p="${!var:-}"
  if [[ -n "$p" && -e "$p" ]]; then
    ok "путь $var: $p"
  else
    fail "путь $var не существует: ${p:-<пусто>}"
  fi
done

# 2. Пути автокоммита существуют
for p in "${COMMIT_PATHS[@]}"; do
  if [[ -e "$VAULT_ROOT/$p" ]]; then
    ok "COMMIT_PATHS: $p"
  else
    fail "COMMIT_PATHS: '$p' не существует — вечерний коммит пропустит или упадёт"
  fi
done

# 3. Установленный unit: ExecStart указывает на HARNESS_ROOT/run.sh
INSTALLED="$UNIT_DIR/$RITUAL_UNIT"
if [[ -r "$INSTALLED" ]]; then
  exec_line="$(grep -m1 '^ExecStart=' "$INSTALLED" | sed 's/^ExecStart=//' || true)"
  # %h → $HOME, тогда как в config VAULT_ROOT может отличаться: сравниваем нормализованно
  norm="${exec_line//\%h/$HOME}"
  expected="$HARNESS_ROOT/run.sh"
  if [[ "$norm" == *run.sh* && -e "${norm%% *}" ]]; then
    ok "unit ExecStart: $exec_line"
  else
    fail "unit ExecStart сломан или путь не существует: '$exec_line' (ожидали $expected)"
  fi
  # 4. Дрифт установленного vs репо-юнит
  repo="$HARNESS_ROOT/systemd/$RITUAL_UNIT"
  if [[ -r "$repo" ]] && ! diff -q "$repo" "$INSTALLED" >/dev/null 2>&1; then
    warn "unit-дрифт: $INSTALLED отличается от $repo — запусти install.sh"
  else
    ok "unit в ~/.config соответствует репозиторию"
  fi
else
  fail "установленный unit не найден: $INSTALLED (install.sh не запускался?)"
fi

# 5. Таймеры включены и активны
#    Утренний слот может занимать либо ритуал (devops-ritual-morning),
#    либо telegram-пайплайн (devops-telegram-morning): проверяется тот,
#    который установлен, иначе doctor вечно ругается на заменённый юнит.
if [[ -f "$HOME/.config/systemd/user/devops-telegram-morning.timer" ]]; then
  MORNING_UNIT="devops-telegram-morning.timer"
else
  MORNING_UNIT="devops-ritual-morning.timer"
fi
for t in "$MORNING_UNIT" devops-ritual-evening.timer; do
  state="$(systemctl --user is-enabled "$t" 2>/dev/null || true)"
  if [[ "$state" == enabled ]]; then
    ok "таймер $t включён"
  else
    fail "таймер $t не включён (state: ${state:-unknown})"
  fi
done

# 5b. Постоянный telegram-бот не должен циклически падать:
#     2026-11-27 он сделал 220 рестартов за 6 часов, и никто не заметил.
if [[ -f "$HOME/.config/systemd/user/telegram-bot.service" ]]; then
  st="$(systemctl --user is-active telegram-bot.service 2>/dev/null || true)"
  restarts="$(systemctl --user show telegram-bot.service -p NRestarts --value 2>/dev/null || true)"
  [[ "$restarts" =~ ^[0-9]+$ ]] || restarts=0
  if [[ "$st" != active ]]; then
    fail "telegram-bot.service не работает (state: ${st:-unknown})"
  elif (( restarts > 5 )); then
    warn "telegram-bot.service активен, но рестартов: $restarts — journalctl --user -u telegram-bot.service -n 50"
  else
    ok "telegram-bot.service активен (рестартов: $restarts)"
  fi
fi

# 6. git status покрыт allowlist
outside="$(git -C "$VAULT_ROOT" status --porcelain 2>/dev/null \
  | sed -E 's/^.{3}//' \
  | sed -E 's/^"(.*)"$/\1/' \
  | grep -vE "$COMMIT_PATHS_RE" || true)"
if [[ -n "$outside" ]]; then
  warn "git status содержит пути вне allowlist (коммитить вручную или расширить config.env):"
  printf '%s\n' "$outside" | sed 's/^/       /'
else
  ok "git status покрыт allowlist"
fi

# 7. Застарелые ссылки на старые пути (кроме журналов с историей)
stale="$(grep -rln 'Practice/DevOps/' "$VAULT_ROOT" \
  --include='*.md' --include='*.sh' --include='*.jsonc' --include='*.service' 2>/dev/null \
  | grep -v '/.git/' \
  | grep -vF "$VAULT_ROOT/DevOpsNotes/DevOps/Learning Log.md" \
  | grep -vF "$VAULT_ROOT/DevOpsNotes/DevOps/Board.md" \
  | grep -vF "$SELF_DIR/doctor.sh" || true)"
if [[ -n "$stale" ]]; then
  warn "остались ссылки на старый путь Practice/DevOps/ (переименовать или обновить):"
  printf '%s\n' "$stale" | sed 's/^/       /'
else
  ok "застарелых ссылок Practice/DevOps/ нет"
fi

# 8. Паритет канонических агентов с установленными копиями
canon_dir="$AGENTSTUFF_ROOT/DevOps/agents"
for canon in "$canon_dir"/*.md; do
  name="$(basename "$canon" .md)"
  installed="$VAULT_ROOT/.zcode/agents/$name.md"
  if [[ ! -s "$installed" ]]; then
    fail "zcode-агент '$name' не установлен — запусти AgentStuff/DevOps/agents/install.sh"
  else
    fm_end="$(grep -nm2 '^---$' "$installed" | tail -1 | cut -d: -f1)"
    if ! diff -q <(tail -n "+$((fm_end + 1))" "$installed") "$canon" >/dev/null 2>&1; then
      warn "zcode-агент '$name' расходится с каноном — перезапусти agents/install.sh"
    else
      ok "агент $name соответствует канону"
    fi
  fi
  if [[ ! -s "${HOME}/.config/opencode/agents/$name.md" ]]; then
    warn "глобальный OpenCode-агент '$name' отсутствует — полный прогон agents/install.sh вне vault-сессии"
  else
    gfm_end="$(grep -nm2 '^---$' "${HOME}/.config/opencode/agents/$name.md" | tail -1 | cut -d: -f1)"
    if ! diff -q <(tail -n "+$((gfm_end + 1))" "${HOME}/.config/opencode/agents/$name.md") "$canon" >/dev/null 2>&1; then
      warn "глобальный OpenCode-агент '$name' расходится с каноном — полный прогон agents/install.sh вне vault-сессии"
    fi
  fi
done
[[ -r "$VAULT_ROOT/.opencode/skills/livecoding/SKILL.md" ]] \
  && ok "opencode-скилл livecoding установлен" \
  || fail "opencode-скилл livecoding отсутствует"

# 9. Board — только учебный контур: без внешних проектов и harness-обвязки
BOARD_FILE="$VAULT_ROOT/DevOpsNotes/DevOps/Board.md"
if [[ -r "$BOARD_FILE" ]]; then
  board_leaks="$(grep -inE 'digradation|/home/max/Projects|minikube|statefulset|rabbitmq|rabbit|K8s-нит|harness|doctor\.sh|commit\.sh|install\.sh|\.opencode|\.zcode|AGENTS\.md|Templates/' "$BOARD_FILE" || true)"
  if [[ -n "$board_leaks" ]]; then
    warn "Board содержит записи вне учебного контура (внешний проект или harness) — вынести в Learning Log:"
    printf '%s\n' "$board_leaks" | sed 's/^/       /'
  else
    ok "Board: только учебный контур"
  fi
fi

# 10. Личные данные и секреты в публикуемых файлах.
#     Репозиторий публичный: проверяется содержимое tracked-файлов, а не только обвязка.
#     Секреты — fail (утечка ключа), PII — warn (нужно решить: чистить или переносить в локальное).
PII_DENY_FILE="$HARNESS_ROOT/.pii-deny"

check_pii() {
  if ! command -v rg >/dev/null 2>&1; then
    warn "PII-скан: rg не установлен — проверка пропущена"
    return
  fi

  # Список файлов: tracked, минус сам сканер и промпт аудитора — в них шаблоны секретов по определению.
  local -a files=()
  local f
  while IFS= read -r -d '' f; do
    case "$f" in
      AgentStuff/DevOps/harness/doctor.sh) continue ;;
      AgentStuff/DevOps/agents/devops-secrets-auditor.md) continue ;;
    esac
    files+=("$f")
  done < <(cd "$VAULT_ROOT" && git ls-files -z 2>/dev/null)

  # Секреты и телефоны — регулярками.
  local secrets
  secrets="$(cd "$VAULT_ROOT" && rg -n -H --no-heading -I \
      -e 'BEGIN [A-Z ]*PRIVATE KEY' \
      -e '(ghp_|github_pat_|AKIA[0-9A-Z]{16}|xox[baprs]-|sk-[A-Za-z0-9]{20,})' \
      -e '\+7[ -]?\(?9[0-9]{2}\)?[ -]?[0-9]{3}[ -]?[0-9]{2}[ -]?[0-9]{2}' \
      "${files[@]}" 2>/dev/null | cut -c1-160 | sort -u || true)"
  if [[ -n "$secrets" ]]; then
    fail "секреты в публикуемых файлах ($(printf '%s\n' "$secrets" | wc -l | tr -d ' ') строк):"
    printf '%s\n' "$secrets" | head -10 | sed 's/^/       /'
  fi

  # Идентификаторы машины и аккаунтов — литералами: hostname + локальный deny-лист.
  local -a lit=()
  local hn
  hn="$(hostname -s 2>/dev/null || true)"
  [[ -n "$hn" ]] && lit+=("$hn")
  if [[ -r "$PII_DENY_FILE" ]]; then
    while IFS= read -r line; do
      [[ -z "$line" || "$line" == \#* ]] && continue
      lit+=("$line")
    done < "$PII_DENY_FILE"
  else
    warn "PII-скан: нет $PII_DENY_FILE — проверяется только hostname"
  fi

  local pii="" t out
  for t in "${lit[@]:-}"; do
    [[ -z "$t" ]] && continue
    out="$(cd "$VAULT_ROOT" && rg -n -H --no-heading -I -F -e "$t" "${files[@]}" 2>/dev/null | cut -c1-160 || true)"
    [[ -n "$out" ]] && pii+="$out"$'\n'
  done
  pii="$(printf '%s' "$pii" | sed '/^[[:space:]]*$/d' | sort -u)"

  if [[ -n "$pii" ]]; then
    warn "личные данные в публикуемых файлах ($(printf '%s\n' "$pii" | wc -l | tr -d ' ') строк):"
    printf '%s\n' "$pii" | head -15 | sed 's/^/       /'
  else
    ok "PII/секреты: чисто"
  fi
}

check_pii

# 11. Модель ритуала: задана в config.env и реально передаётся в opencode run
if [[ -n "${RITUAL_MODEL:-}" ]] && grep -q -- '--model "$RITUAL_MODEL"' "$SELF_DIR/run.sh"; then
  ok "RITUAL_MODEL: $RITUAL_MODEL"
else
  fail "RITUAL_MODEL не задан в config.env или run.sh не передаёт --model"
fi

# Итог
printf '\ndoctor: %d fail, %d warn\n' "$FAIL" "$WARN"
(( FAIL == 0 ))
