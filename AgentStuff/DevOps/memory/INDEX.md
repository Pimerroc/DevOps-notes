# Memory INDEX

> [!note] Добавлено агентом
> Вики-индекс устойчивых фактов между сессиями. Читается `brief.sh` в каждый брифинг. Одна строка — один факт, ссылка — на страницу с деталями. Пополнение — вечерний ритуал, шаг 6 (фильтры в [[../../harness/README.md|README памяти]] — переиспользуемо, проверено, неочевидно).

## Инфраструктура и стенды

- nginx-стенд `Practice/nginx/` поднят агентом (не пользователем), `localhost:8080`/`:8443` → 200; разбор — `Notes/Networks/nginx-reverse-proxy.md`. Перезагрузка трека: план пользователя — HELL-6 (с нуля), HELL-7 (TLS), HELL-8 (502/504), HELL-9 (read-timeout), HELL-10 (нагрузка/keepalive), все в Triage; HELL-4/5 — дубли агенты, удалить через UI (MCP не умеет удалять work items)
- minikube: кластер `digradation_in_kube` (отдельный репозиторий, работа по выходным вне vault); rabbit 1/1 Ready (readiness-фикс), redis применён, цепочка Service→DNS→endpoints закрыта; дубли сервисов и nginx-deployment — на решение пользователя
- docker MCP gateway → MCP_DOCKER (профиль в `~/.config/opencode/opencode.json`)

## Jira (pimerroc.atlassian.net)

- Карта интерфейса и пространств: [[DevOps/Notes/Tools/Jira]] — HELL (service_desk, team-managed), KAN (software), SAM1 (демо)
- Change-цикл: approval-гейт на статусе Review блокирует переходы при пустых approvers; путь правки — Request types → Edit workflow → APPROVAL (team-managed не имеет страницы Workflows)
- Опция `Change type` = `Standard` (была `Standart`; customfield_10054/id 10103) — переименована 2026-11-20
- HELL-2 — Completed, но закрыт агентом без выполнения работы пользователем: не считать зачётом nginx. HELL-3 (incident 502/504) — Closed, разбор агента; HELL-4/5 — дубли; HELL-6…HELL-10 — активный план пользователя (Triage)
- Миграция в company-managed отложена: после снятия approval-гейта HELL работает, change-цикл закрыт; процедура bulk move зафиксирована в [[DevOps/Notes/Tools/Jira]]

## Заметки-правила

- Формат заметки — карточка (Источники/Воспроизведение/Вопросы/Разбор/[!check]); пересказ теории не пишем; ссылки URL — только `[!check]` и `## Источники`
- Board — только учебный контур: digradation и harness туда не попадают
- Повторный факт — сначала `rg` на дубль, потом запись
