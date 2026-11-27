#!/usr/bin/env python3
"""
missed.py — собирает единый файл «Пропущенное» из vault.

Зачем: у просроченного три источника (Review Queue, Board, Fact Check Queue),
и по отдельности они нечитаемы. Скрипт сводит их в один короткий список
с действием, а бот отдаёт его в Telegram.

Контракт:
  - читает vault, пишет ровно один файл: DevOpsNotes/DevOps/Missed.md
  - ничего не удаляет и не коммитит; идемпотентен
  - ничего не выдумывает: только строки, которые есть в таблицах и чек-листах
  - `--stdout` печатает результат и не пишет файл

CLI:
  missed.py            # обновить Missed.md
  missed.py --stdout   # показать, что будет записано
"""
from __future__ import annotations

import datetime
import os
import re
import sys

sys.dont_write_bytecode = True

VAULT = os.environ.get("VAULT_ROOT") or os.path.expanduser("~/DevOps_Notes")
NOTES = os.path.join(VAULT, "DevOpsNotes", "DevOps")
BOARD = os.path.join(NOTES, "Board.md")
REVIEW = os.path.join(NOTES, "Review Queue.md")
FACT = os.path.join(NOTES, "Fact Check Queue.md")
OUT = os.path.join(NOTES, "Missed.md")

TODAY = datetime.date.today()


def read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def rows(md: str):
    for ln in md.splitlines():
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if all(set(c) <= set("-: ") for c in cells if c):
            continue
        yield cells


def parse_date(s: str):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", s.strip())
    return datetime.date.fromisoformat(m.group(1)) if m else None


def clean(s: str) -> str:
    """Убираем wikilink-обёртку и экранирование, оставляем читаемый текст."""
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = s.replace("\\", "")
    return s.strip()


def overdue_reviews() -> list[str]:
    out = []
    for cells in rows(read(REVIEW)):
        if len(cells) < 5 or cells[-1].lower() != "pending":
            continue
        due = parse_date(cells[2])
        if not due or due > TODAY:
            continue
        days = (TODAY - due).days
        topic = clean(cells[1])
        note = clean(cells[0])
        src = "" if note in ("—", "-", "") else " · %s" % note
        out.append("повтор %d дн. — %s%s" % (days, topic, src))
    return out


def board_deferred() -> list[str]:
    """Блок «Отложено, не отменено» — это и есть пропущенное, а не план на сегодня."""
    md = read(BOARD)
    m = re.search(r"^\*\*Отложено, не отменено\*\*.*$", md, re.M)
    if not m:
        return []
    items = []
    for ln in md[m.end():].lstrip("\n").splitlines():
        s = ln.strip()
        if not s or s.startswith("**") or s.startswith(">") or s.startswith("## "):
            break
        if s.startswith("- "):
            items.append(clean(s[2:]))
    return items


def fact_debts() -> list[str]:
    out = []
    for cells in rows(read(FACT)):
        if len(cells) < 4:
            continue
        if cells[3].lower() not in ("todo", "in-progress", "outdated", "wrong"):
            continue
        out.append("%s — проверить: %s" % (clean(cells[0]), clean(cells[2])))
    return out


def build() -> str:
    reviews = overdue_reviews()
    open_items = board_deferred()
    debts = fact_debts()
    total = len(reviews) + len(open_items) + len(debts)
    lines = [
        "---",
        "type: queue",
        "status: growing",
        "topic: missed",
        "difficulty: 1",
        "created: 2026-11-27",
        "review_at:",
        "verified: false",
        "last_verified:",
        "tags: [devops, missed]",
        "---",
        "",
        "# Пропущенное",
        "",
        "> [!summary] Один список вместо трёх очередей. Файл генерируется `AgentStuff/DevOps/harness/missed.py`; ручные правки перезаписываются.",
        "",
        "Обновлено: %s. Всего: %d." % (TODAY.isoformat(), total),
        "",
        "## Просроченные повторения (%d)" % len(reviews),
        "",
    ]
    lines += ["- [ ] %s" % x for x in reviews] or ["- пусто"]
    lines += ["", "## Отложено (%d)" % len(open_items), ""]
    lines += ["- [ ] %s" % x for x in open_items] or ["- пусто"]
    lines += ["", "## Долги фактчека (%d)" % len(debts), ""]
    lines += ["- [ ] %s" % x for x in debts] or ["- пусто"]
    lines += [""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    text = build()
    if "--stdout" in argv:
        sys.stdout.write(text)
        return 0
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("обновлено: %s" % OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
