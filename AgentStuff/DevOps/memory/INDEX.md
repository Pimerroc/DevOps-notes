# Memory INDEX

> [!note] Добавлено агентом
> Вики-индекс устойчивых фактов между сессиями. Читается `brief.sh` в каждый брифинг. Одна строка — один факт, ссылка — на страницу с деталями. Пополнение — вечерний ритуал, шаг 6 (фильтры в [[../../harness/README.md|README памяти]] — переиспользуемо, проверено, неочевидно).

## Инфраструктура и стенды

- nginx-стенд: `Practice/nginx/` поднят, `localhost:8080` и `:8443` → 200; разбор 502/504 — runbook `Notes/Networks/nginx-reverse-proxy.md`; хвосты лаб в Jira: HELL-4 (`proxy_read_timeout`), HELL-5 (нагрузка/keepalive)
- minikube: кластер `digradation_in_kube` (отдельный репозиторий, работа по выходным вне vault); rabbit 1/1 Ready (readiness-фикс), redis применён, цепочка Service→DNS→endpoints закрыта; дубли сервисов и nginx-deployment — на решение пользователя
- docker MCP gateway → MCP_DOCKER (профиль в `~/.config/opencode/opencode.json`)

## Jira (pimerroc.atlassian.net)

- Карта интерфейса и пространств: [[DevOps/Notes/Tools/Jira]] — HELL (service_desk, team-managed), KAN (software), SAM1 (демо)
- Change-цикл: approval-гейт на статусе Review блокирует переходы при пустых approvers; путь правки — Request types → Edit workflow → APPROVAL (team-managed не имеет страницы Workflows)
- Опция `Change type` = `Standard` (была `Standart`; customfield_10054/id 10103) — переименована 2026-11-20
- HELL-2 (nginx change) — финальный статус **Completed**: гейт снят, `Approve` (9042) → Implementing → `Complete` (9028) → Completed через `transitionJiraIssue`; `transitionJsmRequest` для team-managed даёт HTTP 500. HELL-3 (incident 502/504) — Closed; HELL-4/HELL-5 — Triage
- Миграция в company-managed отложена: после снятия approval-гейта HELL работает, change-цикл закрыт; процедура bulk move зафиксирована в [[DevOps/Notes/Tools/Jira]]

## Заметки-правила

- Формат заметки — карточка (Источники/Воспроизведение/Вопросы/Разбор/[!check]); пересказ теории не пишем; ссылки URL — только `[!check]` и `## Источники`
- Board — только учебный контур: digradation и harness туда не попадают
- Повторный факт — сначала `rg` на дубль, потом запись
