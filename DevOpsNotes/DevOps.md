То что необходимо девопсеру, по роадмапам инфоциган.
1. [[Git]]
2. [[Linux/Linux]]
3. [[Ansible]]

![[Roadmap Просто Devops.png]]
Ссылка на [figma](https://www.figma.com/board/bnJJyqyzF0nDwXL3U3Lh7h/Roadmap-%D0%9F%D1%80%D0%BE%D1%81%D1%82%D0%BE-Devops?node-id=0-1&t=7ZsPE2av3INpgzSZ-1)

## Учебный контур

- [[DevOps/Roadmap|Roadmap]] — 12-недельный интенсив
- [[DevOps/Learning Log|Learning Log]] — журнал сессий
- [[DevOps/Skills Matrix|Skills Matrix]] — матрица навыков
- [[DevOps/Review Queue|Review Queue]] — повторение
- [[DevOps/Sources|Sources]] — официальные источники
- [[DevOps/Fact Check Queue|Fact Check Queue]] — очередь фактчека

> [!note] Добавлено агентом — 2026-11-30
> Отчёты недели: [[DevOps/Weekly Review 2026-11-30|Weekly Review — 2026-11-30]] (первый; неделя 23–29.11).

## Практика

- [[DevOpsNotes/Practice Theory/DevOps/README|Practice Theory]] — заметки-лабы
- `DevOpsNotes/Practice/` — код-артефакты: Go (`Practice/Go_lang/`), livecoding, grafana-стенд, ansible_quickstart, nginx-стенд (`Practice/nginx/`)
- [[AgentStuff/DevOps/drills/pipelines|drills]] — практические задачи

## Инструменты

- `/live` — livecoding в kitty + nvim: логгер, live-метрики и разбор после сессии без вмешательства.
- `.opencode/skills/livecoding/SKILL.md` — контракт скилла.
- [[AgentStuff/DevOps/harness/README|harness]] — ритуалы утро/вечер: systemd user timers → `opencode run` в одной сессии, брифинг из файлов vault.
- [[DevOps/Notes/Tools/Jira|Jira: карта интерфейса]] — space / work type / request type / queue / SLA и фактическое состояние сайта.

## Текущий фокус

- План переведён на этапную структуру: [[DevOps/Roadmap|Roadmap]] — 8 этапов практики поверх теории, канбан — [[DevOps/Board|Board]].
- Сейчас: **этап 1 — Linux internals практика** (namespaces, cgroups, systemd, LVM) + старт Go (поток Д).
- Порядок этапов: Linux → Сеть → Containers → IaC → CI/CD → Kubernetes → Obs+Sec → Capstone.
- После выхода на работу эникейщиком — рабочий режим недели (см. Roadmap).