#!/usr/bin/env python3
"""
telegram_bot.py — Telegram-интерфейс к DevOps vault.

Вывод — HTML для Telegram (parse_mode=HTML): жирные заголовки, <code>, ссылки.
Никакого «служебного» текста в сообщениях: только то, что нужно сделать.

Контракт:
  - бот не пишет в vault и git; единственное исключение — `/sources` запускает
    сессию opencode (она может писать по своим правилам, не бот); ID сессии
    `/sources` хранится в `~/.local/state/devops-ritual/sources-session-id`,
    чтобы на free-tier продолжать её, а не создавать новую;
  - `/missed` читает DevOpsNotes/DevOps/Missed.md (его собирает missed.py);
  - секреты — только из private/.env, в лог не попадают;
  - `TELEGRAM_PROXY` — http(s) или socks5 (socks требует PySocks).

CLI:
  telegram_bot.py send "<text>"
  telegram_bot.py morning
  telegram_bot.py serve
  telegram_bot.py set-commands
"""
from __future__ import annotations

import datetime
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

sys.dont_write_bytecode = True

VAULT = os.environ.get("VAULT_ROOT") or os.path.expanduser("~/DevOps_Notes")
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
PROXY = os.environ.get("TELEGRAM_PROXY", "").strip()
LIMIT = 4000
SLEEP_BETWEEN = 1.0

NOTES = os.path.join(VAULT, "DevOpsNotes", "DevOps")
BOARD = os.path.join(NOTES, "Board.md")
ROADMAP = os.path.join(NOTES, "Roadmap.md")
REVIEW = os.path.join(NOTES, "Review Queue.md")
MISSED = os.path.join(NOTES, "Missed.md")
FACT = os.path.join(NOTES, "Fact Check Queue.md")
NOTES_DIR = os.path.join(NOTES, "Notes")
LIVE_DIR = os.path.join(VAULT, "DevOpsNotes", "Practice", "livecoding")
HARNESS = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(
    os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"),
    "devops-ritual",
)
SOURCES_SESSION_FILE = os.path.join(STATE_DIR, "sources-session-id")

COMMANDS = [
    {"command": "plan", "description": "План на сегодня"},
    {"command": "missed", "description": "Что пропущено: повторы, Отложено, фактчек"},
    {"command": "sources", "description": "Материал по теме этапа (запрос в opencode)"},
    {"command": "status", "description": "Этап, Board, счётчики"},
    {"command": "live", "description": "Live-слот"},
    {"command": "note", "description": "Найти заметку: /note <тема>"},
    {"command": "help", "description": "Справка"},
]

HELP = (
    "**Что умею**\n"
    "/plan — план на сегодня\n"
    "/missed — что пропущено (один список)\n"
    "/sources — материал по теме этапа: новый запрос в opencode\n"
    "/status — этап, Board, счётчики\n"
    "/live — live-слот\n"
    "/note тема — поиск заметки\n"
)


# ---------- Telegram ----------

def _log(msg: str) -> None:
    print("%s %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg), file=sys.stderr, flush=True)


_OPENER = None


def _proxy_label() -> str:
    if not PROXY:
        return "direct"
    scheme = PROXY.split("://", 1)[0] if "://" in PROXY else "http"
    host = PROXY.split("://", 1)[-1].rsplit("@", 1)[-1].rsplit(":", 1)[0]
    return "%s://%s:***" % (scheme, host)


def _opener():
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
            raise SystemExit("TELEGRAM_PROXY: нужен PySocks (pacman -S python-pysocks)")
        host, _, port = PROXY.split("://", 1)[1].strip("/").rpartition(":")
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
    req = urllib.request.Request(
        base + "/" + method,
        data=json.dumps(params or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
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
    except Exception as exc:
        if _retry:
            _log("%s: сеть (%s), повтор" % (method, type(exc).__name__))
            time.sleep(3)
            return _api(method, params, _retry - 1)
        raise SystemExit("telegram network error: %s: %s" % (type(exc).__name__, exc))
    if not body.get("ok"):
        code = body.get("error_code")
        desc = body.get("description", "")
        if code == 429 and _retry:
            wait = int((body.get("parameters") or {}).get("retry_after", 1))
            time.sleep(min(max(wait, 1), 30))
            return _api(method, params, _retry - 1)
        raise SystemExit("telegram api %s: %s %s" % (method, code, desc))
    return body["result"]


def _chunks(text: str, limit: int = LIMIT):
    text = text or " "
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


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _html(md: str) -> str:
    """Минимальный md → Telegram HTML. Рассчитан на текст, который собираем мы."""
    out = []
    for raw in md.splitlines():
        if raw.strip().startswith("```"):
            continue
        line = _esc(raw)
        line = re.sub(r"`([^`]+)`", r"<code>\1</code>", line)
        line = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", line)
        line = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', line)
        if line.startswith("## "):
            line = "<b>%s</b>" % line[3:]
        elif line.startswith("# "):
            line = "<b>%s</b>" % line[2:]
        elif line.startswith("> "):
            line = "┃ " + line[2:]
        elif line.startswith("- "):
            line = "• " + line[2:]
        out.append(line)
    return "\n".join(out)


def send(chat_id: str, text: str) -> None:
    for chunk in _chunks(text):
        params = {
            "chat_id": chat_id,
            "text": _html(chunk),
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        try:
            _api("sendMessage", params)
        except SystemExit as exc:
            _log("HTML не прошёл (%s), отправляю как текст" % exc)
            _api("sendMessage", {"chat_id": chat_id, "text": chunk, "disable_web_page_preview": True})
        time.sleep(SLEEP_BETWEEN)


# ---------- vault ----------

def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _section(md: str, prefix: str) -> str:
    out, inside = [], False
    for ln in md.splitlines():
        if ln.strip().startswith(prefix):
            inside = True
            out.append(ln)
            continue
        if inside and ln.startswith("## "):
            break
        if inside:
            out.append(ln)
    return "\n".join(out).strip()


def clean(s: str) -> str:
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    return s.replace("\\", "").strip()


def board_today() -> str:
    return _section(_read(BOARD), "## Сегодня")


def board_day_label() -> str:
    head = board_today().splitlines()[0] if board_today() else ""
    m = re.search(r"## Сегодня\s*—\s*(\d{4}-\d{2}-\d{2})\s*\(([^)]*)\)", head)
    if not m:
        return ""
    date = datetime.date.fromisoformat(m.group(1))
    months = ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]
    days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    note = re.sub(r"^(Пн|Вт|Ср|Чт|Пт|Сб|Вс)[,\s]+", "", m.group(2)).strip()
    label = "%d %s, %s" % (date.day, months[date.month - 1], days[date.weekday()])
    return label + (" · " + note if note else "")


def board_tasks() -> list[str]:
    items = []
    for ln in board_today().splitlines():
        s = ln.strip()
        if not s.startswith("- [ ]"):
            continue
        body = clean(s[len("- [ ]"):])
        if re.search(r":\s*—\s*$", body) or "«Заморозке»" in body:
            continue
        items.append(body)
    return items


def current_stage() -> str:
    md = _read(ROADMAP)
    headings = [ln.strip() for ln in md.splitlines() if ln.strip().startswith("### Этап ")]
    m = re.search(r"Текущий этап\s*—\s*\*\*(\d+)", md)
    if m:
        for h in headings:
            if re.match(r"### Этап %s\b" % re.escape(m.group(1)), h):
                return h[4:]
    return headings[0][4:] if headings else ""


def missed_sections() -> dict[str, list[str]]:
    """Разделы Missed.md → {заголовок: пункты}."""
    md = _read(MISSED)
    out: dict[str, list[str]] = {}
    cur = None
    for ln in md.splitlines():
        s = ln.strip()
        m = re.match(r"## (.+?) \(\d+\)$", s)
        if m:
            cur = m.group(1)
            out[cur] = []
            continue
        if cur and s.startswith("- [ ]"):
            body = clean(s[len("- [ ]"):])
            if body and body != "пусто":
                out[cur].append(body)
    return out


def find_note(query: str) -> str:
    q = (query or "").strip().lower()
    if not q:
        return "Формат: /note <тема>"
    hits = []
    for root, _dirs, files in os.walk(NOTES_DIR):
        for name in files:
            if not name.endswith(".md"):
                continue
            p = os.path.join(root, name)
            if q in (name + "\n" + _read(p)).lower():
                hits.append(os.path.relpath(p, VAULT))
                if len(hits) >= 10:
                    break
    if not hits:
        return "Ничего не нашёл: %s" % query
    return "**Найдено**\n" + "\n".join("• " + h for h in hits)


def live_info() -> str:
    reports = []
    if os.path.isdir(LIVE_DIR):
        reports = sorted(os.listdir(LIVE_DIR))[-3:]
    body = "Live-слот: 30 мин, Go по умолчанию, запуск — `/live go` в OpenCode."
    if reports:
        body += "\nПоследнее: " + ", ".join(reports)
    return body


# ---------- compose ----------

def _short(s: str, n: int = 100) -> str:
    s = " ".join(s.split())
    if len(s) <= n:
        return s
    cut = s[: n - 1].rstrip()
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    cut += "…"
    if cut.count("`") % 2:
        cut += "`"
    return cut


def stage_label() -> str:
    s = current_stage()
    m = re.match(r"Этап (\d+).*?\(([^,)]+)", s)
    if m:
        return "Этап %s · %s" % (m.group(1), m.group(2).strip())
    return s


def kodekloud_hint() -> str:
    """KodeKloud — напоминание, не задача: слот, галочка и перенос не ведутся."""
    stage = stage_label()
    where = " — %s" % stage if stage else ""
    return "KodeKloud: 20–30 мин%s. Напоминание, не задача." % where


def compose_plan() -> str:
    label = board_day_label() or datetime.date.today().isoformat()
    tasks = board_tasks()
    total = sum(len(v) for v in missed_sections().values())
    parts = ["**План: %s**" % label]
    if stage_label():
        parts.append(stage_label())
    parts.append("")
    parts += ["• " + t for t in tasks] or ["Board пуст."]
    parts += ["", kodekloud_hint()]
    if total:
        parts += ["", "Пропущено: %d → /missed" % total]
    return "\n".join(parts)


def compose_missed() -> str:
    secs = missed_sections()
    total = sum(len(v) for v in secs.values())
    if not total:
        return "Пропущенного нет."
    names = {"Просроченные повторения": "Повторы", "Отложено": "Отложено", "Долги фактчека": "Фактчек"}
    parts = ["**Пропущено: %d**" % total]
    for title, items in secs.items():
        if not items:
            continue
        parts += ["", "%s — %d" % (names.get(title, title), len(items))]
        parts += ["• " + _short(x, 110) for x in items[:8]]
        if len(items) > 8:
            parts.append("… ещё %d" % (len(items) - 8))
    return "\n".join(parts)


def compose_status() -> str:
    total = sum(len(v) for v in missed_sections().values())
    debts = len(missed_sections().get("Долги фактчека", []))
    return (
        "**Статус**\n"
        "%s\n"
        "Задач в Board: %d\n"
        "Пропущено: %d\n"
        "Долги фактчека: %d"
        % (stage_label() or "—", len(board_tasks()), total, debts)
    )


class SourcesError(Exception):
    def __init__(self, message: str, reset: str = ""):
        super().__init__(message)
        self.reset = reset


def _agent_env() -> dict[str, str]:
    """Окружение для opencode: без токена бота и Jira-кредов."""
    return {k: v for k, v in os.environ.items() if not k.startswith(("TELEGRAM_", "JIRA_"))}


def _new_session_id() -> str:
    """Новый ID, если сессии /sources ещё нет."""
    return "ses_tg" + datetime.datetime.now().strftime("%Y%m%d%H%M%S") + secrets.token_hex(2)


def _sources_session_id() -> str:
    """Одна сессия /sources: на free-tier продолжаем её, а не создаём новую."""
    try:
        with open(SOURCES_SESSION_FILE, encoding="utf-8") as fh:
            sid = fh.read().strip()
    except OSError:
        sid = ""
    if sid.startswith("ses"):
        return sid
    sid = _new_session_id()
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(SOURCES_SESSION_FILE, "w", encoding="utf-8") as fh:
            fh.write(sid + "\n")
    except OSError:
        pass
    return sid


def _service_url() -> str:
    try:
        proc = subprocess.run(
            ["opencode", "service", "status"],
            capture_output=True,
            text=True,
            timeout=10,
            env=_agent_env(),
        )
    except Exception:
        return ""
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if line.startswith(("http://", "https://")):
            return line.rstrip("/")
    return ""


def _session_link(session_id: str) -> str:
    base = _service_url()
    return "%s/session/%s" % (base, session_id) if base else ""


def _session_text(session_id: str) -> str:
    """Последний текстовый ответ ассистента из сессии (экспорт, не stdout)."""
    try:
        proc = subprocess.run(
            ["opencode", "session", "export", session_id],
            cwd=VAULT,
            capture_output=True,
            text=True,
            timeout=40,
            env=_agent_env(),
        )
        data = json.loads(proc.stdout or "")
    except Exception:
        return ""
    for msg in reversed(data.get("messages") or []):
        if msg.get("type") != "assistant":
            continue
        for part in reversed(msg.get("content") or []):
            if part.get("type") == "text":
                text = (part.get("text") or "").strip()
                if text:
                    return text
    return ""


def _limit_reset(raw: str) -> str:
    """retryAfterMs из JSON-события → «29.11 03:00»."""
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except Exception:
            continue
        error = event.get("error") or {}
        ms = error.get("retryAfterMs")
        if isinstance(ms, (int, float)) and ms > 0:
            moment = datetime.datetime.now() + datetime.timedelta(milliseconds=ms)
            return moment.strftime("%d.%m %H:%M")
    return ""


def ask_opencode(topic: str, session_id: str, timeout: int = 600) -> str:
    """Отдельная сессия opencode: ответ по теме со ссылками, а не дамп Sources.md."""
    prompt = (
        "Тема: %s. Ответь для Telegram: 5–7 пунктов по существу — ключевые понятия, "
        "2–3 команды или куска конфига с пояснением, одна типовая ошибка. "
        "Добавь 3–5 ссылок на официальные docs/man с полными URL; только те, которые ты открыл "
        "и проверил. Без общих каталогов. Всего не больше 20 строк. Только текст ответа."
        % topic
    )
    cmd = [
        "opencode",
        "run",
        "--format",
        "json",
        "--model",
        "opencode/big-pickle",
        "--session",
        session_id,
        "--agent",
        "devops",
        "--title",
        "TG: sources %s" % datetime.date.today().isoformat(),
        prompt,
    ]
    try:
        proc = subprocess.run(cmd, cwd=VAULT, capture_output=True, text=True, timeout=timeout, env=_agent_env())
    except subprocess.TimeoutExpired:
        text = _session_text(session_id)
        if text:
            return text
        raise SourcesError("таймаут %d с" % timeout)
    raw = "\n".join(x for x in (proc.stdout, proc.stderr) if x)
    text = _session_text(session_id)
    if text:
        return text
    reset = _limit_reset(raw)
    if "Free usage limit" in raw or "provider.free-limit" in raw:
        raise SourcesError("лимит бесплатных моделей", reset)
    if "Insufficient balance" in raw or "provider.quota" in raw:
        raise SourcesError("квота провайдера исчерпана", reset)
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip() and not ln.lstrip().startswith("{")]
    raise SourcesError((lines[-1] if lines else "пустой ответ")[:200])


def compose_sources_async(chat_id: str) -> None:
    stage = stage_label() or "DevOps"
    session_id = _sources_session_id()
    link = _session_link(session_id)
    head = "Собираю материал: %s" % stage
    if link:
        head += "\nСессия: [открыть](%s)" % link
    head += "\nПродолжить: `opencode -s %s`" % session_id
    try:
        send(chat_id, head)
        send(chat_id, ask_opencode(stage, session_id))
    except SourcesError as exc:
        tail = (" Сброс: %s." % exc.reset) if exc.reset else ""
        msg = "Не получилось: %s.%s" % (exc, tail)
        if link:
            msg += "\nСессия: [открыть](%s)" % link
        msg += "\n`opencode -s %s`" % session_id
        send(chat_id, msg)
    except Exception as exc:
        _log("sources: %s: %s" % (type(exc).__name__, exc))
        send(chat_id, "Не получилось: %s" % str(exc)[:200])


# ---------- bot ----------

def set_commands() -> None:
    _api("setMyCommands", {"commands": COMMANDS})


def handle_command(text: str) -> str | None:
    parts = (text or "").strip().split(maxsplit=1)
    cmd = (parts[0].lower() if parts else "").split("@")[0]
    arg = parts[1] if len(parts) > 1 else ""
    if cmd in ("/start", "/help"):
        return HELP
    if cmd == "/plan":
        return compose_plan()
    if cmd == "/missed":
        return compose_missed()
    if cmd == "/status":
        return compose_status()
    if cmd == "/live":
        return live_info()
    if cmd == "/note":
        return find_note(arg)
    if cmd == "/sources":
        return None  # обрабатывается асинхронно
    return "Неизвестная команда. /help"


def serve() -> None:
    if not CHAT_ID:
        raise SystemExit("TELEGRAM_CHAT_ID not set")
    _log("serve: proxy=%s" % _proxy_label())
    try:
        set_commands()
    except SystemExit as exc:
        _log("setMyCommands не удался: %s" % exc)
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
            _log("getUpdates: %s; пауза %ss" % (exc, backoff))
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)
            continue
        except Exception as exc:
            _log("getUpdates: %s: %s" % (type(exc).__name__, exc))
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)
            continue
        for upd in updates:
            offset = int(upd.get("update_id", 0)) + 1
            msg = upd.get("message") or {}
            chat = msg.get("chat") or {}
            if str(chat.get("id")) != str(CHAT_ID):
                continue
            text = msg.get("text") or ""
            if not text.startswith("/"):
                continue
            try:
                reply = handle_command(text)
            except Exception as exc:
                _log("handle_command(%r): %s" % (text[:40], type(exc).__name__))
                reply = "Ошибка обработки."
            if reply is None:
                threading.Thread(target=compose_sources_async, args=(str(CHAT_ID),), daemon=True).start()
                continue
            try:
                send(str(CHAT_ID), reply)
            except SystemExit as exc:
                _log("send: %s" % exc)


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
        send(CHAT_ID, compose_plan())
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
