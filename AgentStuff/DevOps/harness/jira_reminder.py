#!/usr/bin/env python3
"""
jira_reminder.py — ежедневное напоминание по Jira в Telegram, без Jira Automation.

Зачем: правило в Jira тратит квоту автоматизации (≈90 шагов/мес из 1 250),
не умеет «нет движения» и не покрывает тикеты вне `Triage`. Локальный таймер
дёргает Jira REST по JQL и отправляет одно сообщение в сутки.

Контракт:
  - только читает Jira (GET/POST search), ничего не меняет;
  - ничего не пишет в vault и git; состояние — ~/.local/state/devops-jira/;
  - секреты только из AgentStuff/DevOps/private/.env, в лог не попадают;
  - без креденшелов выходит с кодом 0 и пишет причину в journal (таймер не «краснеет»).

Env (private/.env или окружение):
  JIRA_SITE        host или URL, напр. <site>.atlassian.net
  JIRA_EMAIL       почта аккаунта Atlassian
  JIRA_API_TOKEN   API-токен (id.atlassian.com → Security → API tokens)
  JIRA_PROXY       необязательно: http://127.0.0.1:2080
  TELEGRAM_*       читает notify-telegram.sh

CLI:
  jira_reminder.py            # проверить и отправить (один раз в сутки)
  jira_reminder.py --dry-run  # показать текст, ничего не отправлять
  jira_reminder.py --force    # игнорировать защиту «одно сообщение в сутки»
"""
from __future__ import annotations

import base64
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True

HARNESS = os.path.dirname(os.path.abspath(__file__))
PRIVATE_ENV = os.path.join(HARNESS, "..", "private", ".env")
STATE_DIR = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "devops-jira")
NOTIFY = os.path.join(HARNESS, "notify-telegram.sh")

# Правила: (заголовок, JQL). Порядок = порядок в сообщении.
RULES = [
    (
        "Просрочено",
        'project = HELL AND status in (Triage, Implementing) AND duedate < now() ORDER BY duedate ASC',
    ),
    (
        "Срок ≤ 1 дня",
        'project = HELL AND status in (Triage, Implementing) AND duedate >= now() AND duedate <= 1d ORDER BY duedate ASC',
    ),
    (
        "Нет движения > 2 дней",
        'project = HELL AND status = Implementing AND updated <= -2d ORDER BY updated ASC',
    ),
]

FIELDS = ["summary", "status", "duedate", "updated"]


def log(msg: str) -> None:
    print("%s %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg), file=sys.stderr, flush=True)


def load_env_file(path: str) -> None:
    """KEY=VALUE из private/.env в os.environ (не перезаписывая уже заданное)."""
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.readlines()
    except OSError:
        return
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):]
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        os.environ.setdefault(key, val)


def norm_site(raw: str) -> str:
    s = raw.strip().rstrip("/")
    for prefix in ("https://", "http://"):
        if s.startswith(prefix):
            s = s[len(prefix):]
    return s


def opener():
    proxy = os.environ.get("JIRA_PROXY", "").strip()
    if not proxy:
        return urllib.request.build_opener()
    return urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def search(site: str, auth: str, jql: str) -> list[dict]:
    body = json.dumps({"jql": jql, "maxResults": 50, "fields": FIELDS}).encode("utf-8")
    req = urllib.request.Request(
        "https://%s/rest/api/3/search/jql" % site,
        data=body,
        headers={
            "Authorization": "Basic " + auth,
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with opener().open(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise SystemExit("Jira HTTP %s: %s" % (exc.code, raw[:300]))
    except Exception as exc:  # сеть/прокси
        raise SystemExit("Jira сеть: %s: %s" % (type(exc).__name__, exc))
    if not isinstance(data, dict) or "issues" not in data:
        raise SystemExit("Jira: неожиданный ответ: %s" % json.dumps(data)[:300])
    return data["issues"]


def line(issue: dict, site: str) -> str:
    f = issue.get("fields") or {}
    key = issue.get("key", "?")
    summary = (f.get("summary") or "").strip()
    status = ((f.get("status") or {}).get("name") or "?").strip()
    due = (f.get("duedate") or "").strip()
    upd = (f.get("updated") or "").replace("T", " ")[:16]
    tail = []
    if due:
        tail.append("due %s" % due)
    tail.append(status)
    if upd:
        tail.append("обн. %s" % upd)
    return "• %s — %s (%s)\n  https://%s/browse/%s" % (key, summary, ", ".join(tail), site, key)


def compose(site: str, results: list[tuple[str, list[dict]]]) -> str:
    total = sum(len(items) for _, items in results)
    head = "🔔 Jira, %s — %d" % (datetime.date.today().isoformat(), total)
    blocks = []
    for title, items in results:
        if not items:
            continue
        blocks.append("%s (%d):\n%s" % (title, len(items), "\n".join(line(i, site) for i in items)))
    if not blocks:
        return head + "\n\nНичего не горит: нет просрочки, ближайших сроков и застоявшихся тикетов."
    return head + "\n\n" + "\n\n".join(blocks)


def already_sent(today: str) -> bool:
    return os.path.exists(os.path.join(STATE_DIR, "sent-%s" % today))


def mark_sent(today: str) -> None:
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(os.path.join(STATE_DIR, "sent-%s" % today), "w", encoding="utf-8") as fh:
        fh.write(datetime.datetime.now().isoformat(timespec="seconds") + "\n")


def send(text: str) -> None:
    proc = subprocess.run(["bash", NOTIFY], input=text, text=True, capture_output=True, timeout=120, check=False)
    if proc.returncode != 0:
        raise SystemExit("Telegram: код %s: %s" % (proc.returncode, (proc.stderr or "").strip()[:300]))


def main(argv: list[str]) -> int:
    dry = "--dry-run" in argv
    force = "--force" in argv

    load_env_file(PRIVATE_ENV)

    site = norm_site(os.environ.get("JIRA_SITE", ""))
    email = os.environ.get("JIRA_EMAIL", "").strip()
    token = os.environ.get("JIRA_API_TOKEN", "").strip()
    missing = [name for name, val in (("JIRA_SITE", site), ("JIRA_EMAIL", email), ("JIRA_API_TOKEN", token)) if not val]
    if missing:
        log("пропуск: не задано %s в private/.env" % ", ".join(missing))
        return 0

    today = datetime.date.today().isoformat()
    if not dry and not force and already_sent(today):
        log("пропуск: сообщение за %s уже отправлено (--force чтобы повторить)" % today)
        return 0

    auth = base64.b64encode(("%s:%s" % (email, token)).encode("utf-8")).decode("ascii")
    results = []
    for title, jql in RULES:
        issues = search(site, auth, jql)
        results.append((title, issues))
        log("%s: %d" % (title, len(issues)))

    text = compose(site, results)
    if dry:
        print(text)
        return 0

    send(text)
    mark_sent(today)
    log("отправлено")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
