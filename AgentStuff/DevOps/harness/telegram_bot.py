#!/usr/bin/env python3
"""
telegram_bot.py — read-only многофункциональный Telegram-бот поверх DevOps vault.

Только stdlib. НЕ мутирует vault и git; НЕ коммитит; НЕ ставит webhook;
НЕ печатает токен/chat-id; НЕ отправляет личные данные из private/;
НЕ выдумывает факты: всё берётся из файлов vault, иначе `[не проверено]`.

Env (из AgentStuff/DevOps/private/.env или systemd EnvironmentFile):
  TELEGRAM_BOT_TOKEN   (секрет, не печатать)
  TELEGRAM_CHAT_ID     (авторизованный чат; отвечаем только ему)
  VAULT_ROOT           (по умолчанию ~/DevOps_Notes)

CLI:
  python3 telegram_bot.py send "<text>"
  python3 telegram_bot.py morning
  python3 telegram_bot.py serve
  python3 telegram_bot.py set-commands
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True  # не создавать __pycache__ в harness

import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

VAULT = os.environ.get("VAULT_ROOT") or os.path.expanduser("~/DevOps_Notes")
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
# TELEGRAM_PROXY — необязательный: http://host:port или socks5://host:port.
# Нужен там, где api.telegram.org недоступен напрямую (2026-11-27: сеть провайдера).
PROXY = os.environ.get("TELEGRAM_PROXY", "").strip()
LIMIT = 4096
SLEEP_BETWEEN = 1.0

NOTES = os.path.join(VAULT, "DevOpsNotes", "DevOps")
BOARD = os.path.join(NOTES, "Board.md")
ROADMAP = os.path.join(NOTES, "Roadmap.md")
REVIEW_QUEUE = os.path.join(NOTES, "Review Queue.md")
LEARNING_LOG = os.path.join(NOTES, "Learning Log.md")
SOURCES = os.path.join(NOTES, "Sources.md")
FACT_CHECK_QUEUE = os.path.join(NOTES, "Fact Check Queue.md")
NOTES_DIR = os.path.join(NOTES, "Notes")
LIVE_DIR = os.path.join(VAULT, "DevOpsNotes", "Practice", "livecoding")
HARNESS_DIR = os.path.dirname(os.path.abspath(__file__))
BRIEF_SH = os.path.join(HARNESS_DIR, "brief.sh")

NOTHING_INVENTED = (
    "Ничего не выдумывать: только темы/источники из Board, Roadmap, Review Queue, "
    "Learning Log, Sources, `[!check]`, `## Источники`. Не проверено → `[не проверено]`."
)

COMMANDS = [
    {"command": "start", "description": "Начать / краткая справка"},
    {"command": "help", "description": "Список команд (read-only)"},
    {"command": "plan", "description": "Подробный план дня: MIN/MAX, таймбоксы, источники, live, недостатки"},
    {"command": "sources", "description": "Книги + статьи по текущей теме для лучшего понимания"},
    {"command": "review", "description": "Просроченные повторения + долги + [не проверено]"},
    {"command": "yesterday", "description": "Все незакрытые MIN/MAX + просроченные + пропущенный live"},
    {"command": "missed", "description": "Алиас /yesterday"},
    {"command": "status", "description": "Board + Roadmap + Review Queue + долги (read-only; без doctor)"},
    {"command": "live", "description": "Текущий Go-live шаг/задача (read-only)"},
    {"command": "note", "description": "Поиск заметки по теме (read-only)"},
]

HELP = (
    "Многофункциональный DevOps-бот (read-only, безопасный):\n"
    "/plan — подробный план дня: MIN/MAX, Проверка, таймбоксы, исполнитель, конкретный источник, "
    "live-слот, недостатки с прошлых дней, `[не проверено]`, `doctor`.\n"
    "/sources — книги + статьи по текущей теме для лучшего понимания (Sources + Roadmap + overdue; "
    "конкретика или `[не проверено]`, без выдуманных глав/URL).\n"
    "/review — просроченные Review Queue + Fact Check Queue + долги + `[не проверено]`, oldest first, "
    "действие + проверка.\n"
    "/yesterday (/missed) — ВСЕ незакрытые MIN/MAX + просроченные + долги + пропущенный live.\n"
    "/status — Board/Roadmap/Review Queue + долги (read-only; без doctor).\n"
    "/live — текущий Go-live шаг/задача; запуск `/live go` в OpenCode НЕ из Telegram.\n"
    "/note <запрос> — read-only поиск заметки; создание/правка только с отдельным подтверждением.\n"
    "/help — эта справка.\n\n"
    "Все команды read-only. Безопасность: отвечаем только авторизованному чату; никаких секретов/личных данных; "
    "ничего не выдумываем; не коммитим; не трогаем private/, .obsidian, PDF/книги, digradation; Board только учебный контур."
)


# ---------- Telegram API ----------

def _log(msg: str) -> None:
    """В journal (stderr). Секретов тут быть не должно."""
    print("%s %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg), file=sys.stderr, flush=True)


_OPENER = None


def _proxy_label() -> str:
    if not PROXY:
        return "direct"
    rest = PROXY.split("://", 1)[1] if "://" in PROXY else PROXY
    scheme = PROXY.split("://", 1)[0] if "://" in PROXY else "http"
    host = rest.rsplit("@", 1)[-1].rsplit(":", 1)[0]
    return "%s://%s:***" % (scheme, host)


def _opener():
    """urllib opener с учётом TELEGRAM_PROXY (http/https через CONNECT, socks5 — PySocks)."""
    global _OPENER
    if _OPENER is not None:
        return _OPENER
    if not PROXY:
        _OPENER = urllib.request.build_opener()
        return _OPENER
    scheme = PROXY.split("://", 1)[0].lower() if "://" in PROXY else "http"
    if scheme.startswith("socks"):
        try:
            import socket

            import socks  # type: ignore  # PySocks
        except ImportError:
            raise SystemExit("TELEGRAM_PROXY=%s: нужен PySocks (pacman -S python-pysocks / pip install pysocks)" % scheme)
        rest = PROXY.split("://", 1)[1].strip("/")
        host, _, port = rest.rpartition(":")
        socks.set_default_proxy(socks.SOCKS5, host, int(port), rdns=True)
        socket.socket = socks.socksocket  # type: ignore[assignment]
        _OPENER = urllib.request.build_opener()
    else:
        _OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
    return _OPENER


def _api(method: str, params: dict | None = None, _retry: int = 3):
    if not TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN not set")
    base = "https://api.telegram.org/bot" + TOKEN
    data = json.dumps(params or {}).encode("utf-8")
    req = urllib.request.Request(base + "/" + method, data=data, headers={"Content-Type": "application/json"})
    body: dict
    try:
        with _opener().open(req, timeout=70) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw)
        except Exception:
            body = {"ok": False, "error_code": exc.code}
    except Exception as exc:  # URLError, RemoteDisconnected, ConnectionReset, timeout
        # RemoteDisconnected/ConnectionResetError — OSError, не URLError: раньше
        # они вылетали наружу и роняли юнит (313 рестартов 2026-11-27).
        if _retry:
            _log("%s: сеть (%s: %s), повтор" % (method, type(exc).__name__, exc))
            time.sleep(3)
            return _api(method, params, _retry - 1)
        raise SystemExit("telegram network error: %s: %s" % (type(exc).__name__, exc))
    if not body.get("ok"):
        code = body.get("error_code")
        if code == 429 and _retry:
            wait = int((body.get("parameters") or {}).get("retry_after", 1))
            time.sleep(min(max(wait, 1), 30))
            return _api(method, params, _retry - 1)
        raise SystemExit("telegram api %s failed: error_code=%s" % (method, code))
    return body["result"]


def _chunks(text: str, limit: int = LIMIT):
    """Нарезка по лимиту sendMessage. Лимит 4096 — в UTF-16 code units,
    поэтому эмодзи вне BMP (ord > 0xFFFF) считаются за 2."""
    text = text if text else " "
    buf: list[str] = []
    size = 0
    for ch in text:
        w = 2 if ord(ch) > 0xFFFF else 1
        if size + w > limit:
            yield "".join(buf)
            buf, size = [], 0
        buf.append(ch)
        size += w
    if buf:
        yield "".join(buf)


def send(chat_id: str, text: str) -> None:
    # plain text, без parse_mode → не нужно экранировать; split ≤4096.
    first = True
    for chunk in _chunks(text):
        params = {"chat_id": chat_id, "text": chunk, "disable_web_page_preview": True}
        _api("sendMessage", params)
        if first:
            first = False
        time.sleep(SLEEP_BETWEEN)


# ---------- vault read-only ----------

def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _section(md: str, header_prefix: str) -> str:
    out: list[str] = []
    inside = False
    for ln in md.splitlines():
        if ln.strip().startswith(header_prefix):
            inside = True
            out.append(ln)
            continue
        if inside and ln.startswith("## "):
            break
        if inside:
            out.append(ln)
    return "\n".join(out).strip()


def board_today() -> str:
    return _section(_read(BOARD), "## Сегодня")


def current_stage() -> str:
    """Текущий этап Roadmap: сначала строка «Текущий этап — **N**», потом первый ### Этап.
    Раньше возвращался первый заголовок, то есть запаркованный этап 1."""
    md = _read(ROADMAP)
    headings = [ln.strip() for ln in md.splitlines() if ln.strip().startswith("### Этап ")]
    m = re.search(r"Текущий этап\s*—\s*\*\*(\d+)", md)
    if m:
        for h in headings:
            if re.match(r"### Этап %s\b" % re.escape(m.group(1)), h):
                return h
    return headings[0] if headings else ""


def unchecked_items(md: str) -> list[str]:
    items = []
    for ln in md.splitlines():
        s = ln.strip()
        if s.startswith("- [ ]"):
            items.append(s)
    return items


def _parse_date(s: str):
    try:
        return datetime.date.fromisoformat(s.strip()[:10])
    except (ValueError, AttributeError):
        return None


def _table_rows(md: str):
    """Markdown-таблицы: yield список ячеек для строк-данных (без header/separator)."""
    for ln in md.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if all(set(c) <= set("-: ") for c in cells if c):  # separator |---|
            continue
        if cells[0].lower() in ("заметка", "утверждение", "тема", "источник"):  # header
            continue
        yield cells


def _header_cells(md: str) -> list[str]:
    for ln in md.splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [c.strip().lower() for c in s.strip("|").split("|")]
            if any(c for c in cells):
                return cells
    return []


def review_due() -> list[str]:
    """Review Queue: таблица; status pending; review_at <= today; oldest first. Не выдумываем.
    Дата берётся из колонки review_at, а не из первой попавшейся ячейки с датой."""
    today = datetime.date.today()
    md = _read(REVIEW_QUEUE)
    cols = _header_cells(md)
    date_idx = cols.index("review_at") if "review_at" in cols else None
    rows: list[tuple[datetime.date, str]] = []
    for cells in _table_rows(md):
        if len(cells) < 5:
            continue
        if cells[-1].strip().lower() != "pending":
            continue
        if date_idx is not None and date_idx < len(cells):
            dt = _parse_date(cells[date_idx])
        else:
            dt = next((d for d in (_parse_date(c) for c in cells) if d), None)
        if dt and dt <= today:
            rows.append((dt, " | ".join(cells)))
    rows.sort(key=lambda x: x[0])
    return ["[review_at %s сегодня/просрочено] %s" % (d.isoformat(), raw) for d, raw in rows[:50]]


def fact_check_debts() -> list[str]:
    """Fact Check Queue: таблица; todo/in-progress/outdated/wrong = долг; verified=закрыто."""
    debts = {"todo", "in-progress", "outdated", "wrong"}
    out: list[str] = []
    for cells in _table_rows(_read(FACT_CHECK_QUEUE)):
        if len(cells) < 4:
            continue
        status = cells[3].strip().lower()
        if status in debts:
            out.append("[Fact Check Queue %s] %s" % (status, " | ".join(cells)))
    return out[:50]


def brief_morning() -> str:
    try:
        proc = subprocess.run(
            ["bash", BRIEF_SH, "morning"],
            capture_output=True, text=True, timeout=120, check=False,
        )
        return (proc.stdout or "").strip()
    except Exception:
        return ""


def shortcomings() -> list[str]:
    """Все незакрытые MIN/MAX + просроченные + долги + пропущенный live. Ничего не выдумываем."""
    out: list[str] = []
    today = board_today()
    for ln in unchecked_items(today):
        tag = "MIN" if "**MIN" in ln else ("MAX" if "**MAX" in ln else "open")
        out.append("[незакрыто %s] %s" % (tag, ln))
    # просроченные/на сегодня Review Queue: таблица pending + review_at <= today; oldest first
    out.extend(review_due())
    # Fact Check Queue долги: todo/in-progress/outdated/wrong (не verified)
    out.extend(fact_check_debts())
    # пропущенный live: правило из /plan + harness prompts/plan.md; НЕ выдумываем дату.
    log = _read(LEARNING_LOG)
    if "live" in log.lower():
        out.append(
            "[пропущенный live] Проверить Learning Log: live-слот, если последний `/live` >3 дней или пропущен; "
            "Go по умолчанию; read-only, запуск `/live go` только в OpenCode с подтверждением. "
            "Точную дату не выдумывать → `[не проверено]`."
        )
    else:
        out.append("[пропущенный live] `[не проверено]`: в Learning Log нет данных о последнем `/live`.")
    return out


def sources_block() -> str:
    s = _read(SOURCES)
    books = _section(s, "## Книги")
    docs = _section(s, "## Официальная документация")
    rules = _section(s, "## Правила проверки")
    return "\n\n".join(x for x in (books, docs, rules) if x).strip()


def find_note(query: str) -> str:
    q = (query or "").strip().lower()
    if not q:
        return "Укажи запрос: /note <тема>. Read-only поиск; ничего не выдумывать."
    hits: list[str] = []
    for root, _dirs, files in os.walk(NOTES_DIR):
        for name in files:
            if not name.endswith(".md"):
                continue
            p = os.path.join(root, name)
            hay = (name + "\n" + _read(p)).lower()
            if q in hay:
                hits.append(os.path.relpath(p, VAULT))
            if len(hits) >= 15:
                break
        if len(hits) >= 15:
            break
    if not hits:
        return "Ничего не найдено по запросу `%s`. `[не проверено]`." % query
    return "Найдено (read-only, без выдумок):\n" + "\n".join("- " + h for h in hits)


def live_info() -> str:
    items: list[str] = []
    if os.path.isdir(LIVE_DIR):
        for name in sorted(os.listdir(LIVE_DIR))[-5:]:
            items.append("- " + name)
    base = (
        "Live-слот (read-only): если последний `/live` >3 дней или пропущен — 30 мин, **Go по умолчанию**; "
        "запуск `/live go` в OpenCode, НЕ из Telegram; без подтверждения ничего не запускаем."
    )
    if not items:
        return base + "\nОтчёты livecoding read-only не найдены; точная дата `[не проверено]`."
    return base + "\nПоследние отчёты (read-only):\n" + "\n".join(items)


def status_block() -> str:
    sc = shortcomings()
    lines = [
        "Board ## Сегодня:",
        board_today() or "`[не проверено]` нет блока `## Сегодня`.",
        "",
        "Roadmap текущий этап:",
        current_stage() or "`[не проверено]`.",
        "",
        "Недостатки/долги (незакрытое + просроченное + пропущенный live):",
    ]
    lines += ["- " + x for x in sc] if sc else ["- нет данных; `[не проверено]`."]
    return "\n".join(lines).strip()


# ---------- composers ----------

def compose_morning() -> str:
    sc = shortcomings()
    src = sources_block()
    parts = [
        "🌅 Утренний план (ничего не выдумываем; Board только учебный контур; утро НЕ коммитит; telegram-часть read-only; "
        "/plan read-only; scheduled `telegram-morning.sh`: `run.sh morning` пишет Board `## Сегодня`, НЕ коммитит).",
        "Текущий этап Roadmap: " + (current_stage() or "`[не проверено]`"),
        "",
        board_today() or "`[не проверено]` Board `## Сегодня` не обновлён.",
        "",
        "Правила: MIN первым + проверяемый результат; MAX продолжение; Проверка; таймбоксы "
        "разминка 10 / чтение 40–60 / лаба 60–90 / live 30 / закрытие 15; исполнитель; конкретный источник "
        "(глава/раздел/man/RFC, не «почитать про X»); live-слот если последний `/live` >3 дней, Go; "
        "«Заморозка» не брать; ничего не удалять; `[не проверено]` если проверить нельзя.",
        "",
        "⚠️ Недостатки с прошлых дней → что сделать (все незакрытые MIN/MAX + просроченные + долги + пропущенный live):",
    ]
    parts += ["- " + x for x in sc] if sc else ["- нет данных; `[не проверено]`."]
    parts += [
        "",
        "📚 Книги/статьи по текущей теме для лучшего понимания (конкретика или `[не проверено]`, без выдуманных глав/URL):",
        src or "`[не проверено]` Sources пуст.",
        "",
        "Источники для перерывов от учёбы: чанки под длину перерыва; книги/статьи по теме; личные данные "
        "(названия пар/аудитории/преподаватели) в Telegram НЕ отправляем; `private/` вне git.",
    ]
    brief = brief_morning()
    if brief:
        parts += ["", "doctor/brief (read-only, сокращено):", brief[:1500]]
    return "\n".join(parts).strip()


def compose_review() -> str:
    sc = shortcomings()
    rq = review_due()
    fq = fact_check_debts()
    parts = ["🔁 Просроченные + долги (oldest first; read-only; `[не проверено]`; действие + проверка).", ""]
    parts += ["- " + x for x in sc] if sc else ["- нет незакрытого; `[не проверено]`."]
    parts += ["", "Review Queue просроченные/на сегодня, oldest first (%d):" % len(rq)]
    parts += ["- " + x for x in rq] or ["- нет."]
    parts += ["", "Fact Check Queue долги (%d):" % len(fq)]
    parts += ["- " + x for x in fq] or ["- нет."]
    return "\n".join(parts).strip()


def compose_sources() -> str:
    return (
        "📚 Источники для чтения по текущей теме (для лучшего понимания; read-only; ничего не выдумывать):\n"
        "Текущий этап: " + (current_stage() or "`[не проверено]`") + "\n\n"
        + (sources_block() or "`[не проверено]`.")
        + "\n\nПриоритет: официальная документация → release notes → man/--help → локальный эксперимент → "
        "качественный вторичный; блог/SO/AI не источник истины. Книги в vault read-only; глава/раздел — "
        "только если есть в источнике, иначе `[не проверено]`. Чанк под длину перерыва; личные данные не в Telegram."
    )


def compose_yesterday() -> str:
    sc = shortcomings()
    body = "\n".join("- " + x for x in sc) if sc else "- нет данных; `[не проверено]`."
    return (
        "📌 Недостатки с прошлых дней (ВСЕ незакрытые MIN/MAX + просроченные + долги + пропущенный live; "
        "read-only; ничего не выдумываем):\n" + body
    )


# ---------- bot ----------

def set_commands() -> None:
    _api("setMyCommands", {"commands": COMMANDS})


def handle_command(text: str) -> str:
    parts = (text or "").strip().split(maxsplit=1)
    cmd = parts[0].lower() if parts else ""
    arg = parts[1] if len(parts) > 1 else ""
    cmd = cmd.split("@")[0]  # /cmd@botname
    if cmd in ("/start", "/help"):
        return HELP
    if cmd == "/plan":
        return compose_morning()
    if cmd == "/sources":
        return compose_sources()
    if cmd == "/review":
        return compose_review()
    if cmd in ("/yesterday", "/missed"):
        return compose_yesterday()
    if cmd == "/status":
        return status_block()
    if cmd == "/live":
        return live_info()
    if cmd == "/note":
        return find_note(arg)
    return "Неизвестная команда. /help — список. (read-only; ничего не выдумываем.)"


def serve() -> None:
    if not CHAT_ID:
        raise SystemExit("TELEGRAM_CHAT_ID not set")
    _log("serve: proxy=%s" % _proxy_label())
    try:
        set_commands()
    except SystemExit as exc:
        _log("setMyCommands не удался: %s (продолжаю)" % exc)
    offset = 0
    backoff = 3
    while True:
        try:
            updates = _api("getUpdates", {
                "offset": offset,
                "timeout": 25,
                "limit": 100,
                "allowed_updates": ["message"],
            })
            backoff = 3
        except SystemExit as exc:
            _log("getUpdates не удался: %s; пауза %ss" % (exc, backoff))
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)
            continue
        except Exception as exc:  # ничего не должно ронять цикл опроса
            _log("getUpdates: %s: %s; пауза %ss" % (type(exc).__name__, exc, backoff))
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)
            continue
        for upd in updates:
            offset = int(upd.get("update_id", 0)) + 1
            msg = upd.get("message") or {}
            chat = msg.get("chat") or {}
            # авторизация: отвечаем ТОЛЬКО своему chat_id; остальных игнорируем.
            if str(chat.get("id")) != str(CHAT_ID):
                continue
            text = msg.get("text") or ""
            if not text.startswith("/"):
                continue
            try:
                reply = handle_command(text)
            except Exception as exc:
                _log("handle_command(%r): %s: %s" % (text[:40], type(exc).__name__, exc))
                reply = "Ошибка обработки. read-only; ничего не изменено. `[не проверено]`."
            try:
                send(str(CHAT_ID), reply)
            except SystemExit as exc:
                _log("send не удался: %s" % exc)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(HELP)
        return 0
    mode = argv[1]
    if mode == "send":
        if not CHAT_ID:
            raise SystemExit("TELEGRAM_CHAT_ID not set")
        send(CHAT_ID, argv[2] if len(argv) > 2 else "")
        print("ok")
        return 0
    if mode == "morning":
        if not CHAT_ID:
            raise SystemExit("TELEGRAM_CHAT_ID not set")
        send(CHAT_ID, compose_morning())
        print("ok")
        return 0
    if mode == "set-commands":
        set_commands()
        print("ok")
        return 0
    if mode == "serve":
        serve()
        return 0
    print(HELP)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
