---
type: runbook
status: growing
topic: jira-jsm
difficulty: 2
created: 2026-11-20
review_at: 2026-12-04
verified: true
last_verified: 2026-11-20
tags: [devops, jira, jsm]
---

# Jira: карта интерфейса

> [!summary] Где в Jira что лежит и как не путать space, work type, request type, status, queue и SLA. Опора — фактическое состояние сайта `pimerroc.atlassian.net` на 2026-11-20.

## Источники

- [What are work types?](https://support.atlassian.com/jira-cloud-administration/docs/what-are-issue-types/) — work types и дефолтные наборы по типам пространств
- [Request types vs work types](https://support.atlassian.com/jira-service-management-cloud/docs/whats-the-difference-between-request-types-and-issue-types/) — почему в JSM это не одно и то же
- [Manage request types in team-managed projects](https://support.atlassian.com/jira-service-management-cloud/docs/set-up-request-types-in-team-managed-projects/) — формы портала в team-managed space
- [What are queues?](https://support.atlassian.com/jira-service-management-cloud/docs/what-are-queues/) — очереди как сохранённые выборки
- [Create an SLA](https://support.atlassian.com/jira-service-management-cloud/docs/create-an-sla/) — таймеры на статусы
- [Create a custom automation rule](https://support.atlassian.com/jira-service-management-cloud/docs/create-a-custom-automation-rule/) — триггер → условие → действие
- [Migrate between team-managed and company-managed projects](https://support.atlassian.com/jira-service-management-cloud/docs/migrate-between-next-gen-and-classic-projects/) — официальная процедура переноса service-проекта и ограничения
- MCP `listJiraProjects`, `listJiraProjectIssueTypesMetadata`, `listJiraStatuses`, `getJsmRequestCreationOptions`, `getJsmRequest`, `listJiraIssueTransitions`, `getJsmRequestTypeFields` — фактическое состояние сайта

## Воспроизведение

1. Открыть `https://pimerroc.atlassian.net` → **Spaces**.
2. Сверить список пространств и их тип:

   | Space | Тип | Роль |
   |---|---|---|
   | `HELL` — DevOps laboratory | service_desk, team-managed | портал, очереди, SLA, инциденты |
   | `KAN` — DevOps lab | software, team-managed | доска задач |
   | `SAM1` | software, example | демо, не трогать |

3. Открыть `HELL` → **Project settings** → **Request types**. Это и есть work types этого пространства:

   `Email request`, `Get IT help`, `Request a change`, `Report an incident`, `Request a new account`, `Purchase request with approval`, `Problem`.

4. Открыть `HELL-1` (тестовый тикет, `Email request`, статус `Waiting for support`).
5. Открыть **Queues** и **SLAs** в сайдбаре пространства.

## Разбор

> [!note] Добавлено агентом
> В team-managed JSM **request type и work type — одно и то же имя**. Поэтому «Request a change» — это одновременно форма на портале и тип work item. В software space (`KAN`) work types — это типы задач, к ITSM они отношения не имеют, даже если назвать их `Incident` или `Change`.

### Пять сущностей

| Сущность | Что это | Где живёт |
|---|---|---|
| Space | проект; граница тикетов и доступов | список Spaces |
| Work type | категория работы | Project settings → Work types / Request types |
| Request type | форма портала, привязанная к work type | Project settings → Request types |
| Status / workflow | состояния и переходы конкретного work type | в team-managed service space отдельного раздела `Workflows` нет: Request types → `Edit workflow` |
| Queue | сохранённый фильтр для агента | сайдбар → Queues |

Плюс два слоя сверху: **SLA** (таймер на статус) и **Automation** (триггер → условие → действие).

### Фактические статусы `HELL`

| Work type | Набор статусов |
|---|---|
| Request a change | Planning, Triage, Implementing, Review, Completed, Declined, Canceled, Blocked |
| Report an incident | Open, Work in progress, Resolved, Closed, Canceled, Blocked |
| Problem | Open, Under investigation, Under review, Closed, Canceled, Blocked |
| Get IT help | Waiting for support, Waiting for customer, Escalated, Completed, Canceled, Blocked |

Порядок переходов задаёт workflow, а не этот список: набор статусов сам по себе порядок не определяет.

### Approval-гейт в team-managed service space

> [!note] Добавлено агентом
> В team-managed service space нет отдельного редактора `Workflows`. Переходы и согласование настраиваются из request type: **Space settings → Request management → Request types → Request a change → Edit workflow → статус Review → панель APPROVAL**.

Факты 2026-11-20, снятые с сайта `pimerroc.atlassian.net` до и после правок в UI:

| Параметр | Было | Стало |
|---|---|---|
| Опция `Change type` (`customfield_10054`) | `Standart` | `Standard` — переименована; вторая опция `Emergency`, поле осталось `required: true` |
| Approval `Review` (`id=1`) | `finalDecision: pending`, `approvers: []`, `canAnswerApproval: false` | без изменений: `pending`, `approvers: []`, `canAnswerApproval: false` |
| Переход `Approve` → `Implementing` | `isAvailable: false` | `isAvailable: false` |
| Статус `HELL-2` | `Review` | **`Completed`** — гейт снят, цикл закрыт |

История гейта: после назначения approver в UI approval всё ещё отдавал `approvers: []`, `canAnswerApproval: false`, `decideJsmRequestApproval(approve)` → HTTP 403 `You don't have approve permission.` После снятия гейта запись approval осталась `pending` с пустыми `approvers` (устаревший артефакт), но переход `Approve` стал `isAvailable: true` — блокировки больше нет.

Цикл закрыт инструментом `transitionJiraIssue` (тот, что сработал на Triage → Planning → Review): `Approve` (`9042`, Review → Implementing, комментарий о согласовании) → `Complete` (`9028`, Implementing → Completed, комментарий с verification). `transitionJsmRequest` для team-managed не применялся: HTTP 500 `Customer transitions have not yet been implemented in next-gen projects.`

Точные ответы API на попытки перехода после правок:

- `transitionJiraIssue` (`transitionId=9042`) → `TRANSITION_FAILED: Can't move (HELL-2). You might not have permission, or the work item is missing required information.`
- `transitionJsmRequest` (тот же переход) → `Customer transitions have not yet been implemented in next-gen projects.` (HTTP 500)
- `decideJsmRequestApproval` (`decision: approve`, `approvalId: 1`) → `You don't have approve permission.` (HTTP 403)

Следствие: гейт снят не был — пустые `approvers` и отсутствие права approve блокируют выход из `Review`. Change-тикет нельзя довести до `Completed`, пока в APPROVAL не назначен approver с правом одобрения. Инциденты этому гейту не подвержены: `HELL-3` закрыт полным циклом Open → Work in progress → Resolved → Closed.

Проверка: `getJsmRequest` с `include: ["approvals"]`, `listJiraIssueTransitions` с `includeUnavailableTransitions: true`, `getJsmRequestTypeFields` для `Request a change`.

### Миграция team-managed → company-managed service project

> [!note] Добавлено агентом
> Шаги — из официальной статьи Atlassian «Migrate between team-managed and company-managed projects» (ссылка в «Источниках»). В этой сессии миграция **не выполнялась**.

1. Создать новый company-managed проект: **Projects → Create project → Service management → шаблон → Use template → company-managed → имя и поля → Create project**. Нужны права Jira admin.
2. Перенести тикеты: нужна global permission **Make bulk changes**. **Jira home → Filters → All work items → фильтр Project = старый проект (режим Basic) → ••• → Bulk change all → выбрать work items → Move work items → выбрать проект и work types → Map Status for Target Project → Confirm**. Каждый тикет получает статус, выбранный на шаге маппинга.
3. Конфигурация не переносится: очереди, отчёты, customers, request types, портал, уведомления, языки, automation, SLA, approvals, workflows, поля — создаются заново. Request types мапятся по именам, но копируются вручную; изменения полей и workflow требуют правки work type scheme (Jira admin).
4. Кастомные поля: admin воссоздаёт их в screen schemes и field configuration schemes. Значения полей при переносе отображаются пустыми и **не восстанавливаются** обратным переносом.
5. Ключи: старые ключи не переиспользуются, тикеты получают новые; Jira автоматически редиректит ссылки со старых ключей.
6. Доступ: company-managed управляется permission scheme, меняет его только Jira admin.
7. «Done»: в company-managed искать `resolution = unresolved` при заполненном Resolution; `statusCategory != Done` — синтаксис team-managed.
8. Фильтры не мигрируют — обновить вручную.

### Целевая схема лаборатории

- `HELL` — единственный тикет-контур. `KAN` для ITSM не использовать: дубли work types уже разошлись.
- Оставить четыре request type: `Request a change` (change), `Report an incident` (incident), `Problem`, `Get IT help` (service request).
- Скрыть или удалить: `Email request`, `Request a new account`, `Purchase request with approval`.
- Поля change-тикета: `Environment`, `Risk`, `Rollback`, `Verification`, `Source`.
- Очереди: `My open` (assignee = currentUser, status != Closed), `Changes`, `Incidents`.
- SLA: P1 30 мин / 4 ч, P2 2 ч / 1 день. Если SLA недоступен на Free — `Due date`.

### Тикеты `HELL` — фактическое состояние 2026-11-20 (перезагрузка nginx-трека)

> [!note] Добавлено агентом
> Список снят через `searchJiraIssuesUsingJql(project = HELL)`; статусы и `Change type` проверены по каждому тикету. `HELL-2` закрыт агентом, но стенд строил агент, а не пользователь, — это не доказательство освоения. Новый план пользователя — `HELL-6`…`HELL-10`, все в `Triage`, `Change type = Standard`, с пометкой «ПЛАН РАБОТЫ, НЕ ВЫПОЛНЕННАЯ РАБОТА».

| Ключ | Тип | Статус | Что внутри |
|---|---|---|---|
| `HELL-1` | Email request | Waiting for support | тестовый тикет «s», не ITSM-контур |
| `HELL-2` | Request a change | Completed | nginx-стенд static + reverse proxy + TLS, построен агентом; закрыт агентом — не считать зачётом |
| `HELL-3` | Report an incident | Closed | 502/504 на `/api/`: разбор агента, не практика пользователя |
| `HELL-4` | Request a change | Triage | дубль плана, созданный агентом; заменён `HELL-9`, удалить через UI |
| `HELL-5` | Request a change | Triage | дубль плана, созданный агентом; заменён `HELL-10`, удалить через UI |
| `HELL-6` | Request a change | Triage | ПЛАН: поднять reverse proxy руками с нуля; DoD — два URL 200, конфиг написан пользователем |
| `HELL-7` | Request a change | Triage | ПЛАН: self-signed TLS, `openssl verify`/`s_client`, hostname mismatch; DoD — `curl --cacert` → 200 на 8443 |
| `HELL-8` | Request a change | Triage | ПЛАН: 502 (RST) и 504 (молчаливый upstream), логи `error.log`; DoD — оба кода с таймингами |
| `HELL-9` | Request a change | Triage | ПЛАН: 504 через `proxy_read_timeout` на медленном upstream; DoD — 504 в `curl` и логе |
| `HELL-10` | Request a change | Triage | ПЛАН: нагрузка, `rt`/`urt`, ESTABLISHED/TIME_WAIT до и после keepalive; DoD — сравнение до/после |

У `HELL-2`, `HELL-4`…`HELL-10` поле `Change type = Standard` (option id `10103`).

**Удаление тикетов через MCP недоступно.** В каталоге 26 инструментов Atlassian MCP и в полном реестре операций нет `delete` / `trash` / `archive` для Jira work item; удаление `HELL-1`…`HELL-5` — только через UI проекта. Агент удаление не имитировал: дубли `HELL-4`/`HELL-5` остаются в `Triage` до ручной чистки.

### Первые четыре тикета (systemd)

1. `Request a change` — unit для учебного сервиса: `Environment=local`, `Risk=Low`, `Rollback=systemctl disable --now`, `Verification=systemctl status`.
2. `Request a change` — timer к нему: проверка `systemctl list-timers`.
3. `Report an incident` — сервис падает с `status=203/EXEC`: найти причину по `journalctl -u`, заполнить root cause.
4. `Request a change` — runbook «Диагностика зависшего сервиса»: ссылка на заметку в vault, а не текст в Jira.

## Вопросы

1. Чем request type отличается от work type в team-managed JSM?
   **Ответ:** в team-managed они отображаются одним именем: request type — форма портала, work type — категория work item; форма определяет поля, work type — workflow.
2. Почему в `KAN` видно `Incident`, хотя это software space?
   **Ответ:** work types можно создавать вручную в любом пространстве; тип пространства не запрещает имена, но не даёт ITSM-механику — очередей, SLA, портала.
3. Где смотреть, какие переходы доступны конкретному тикету?
   **Ответ:** в тикете — кнопка статуса; список переходов ограничен workflow его work type, а не всеми статусами пространства.

## Связи

- [[DevOps/Roadmap|Roadmap]] · [[DevOps/Board|Board]]
- [[DevOps/Sources|Sources]] — официальные источники по Jira

> [!check] Проверено
> - Дата: 2026-11-20
> - Окружение: Jira Cloud, site `pimerroc.atlassian.net`, JSM Free; MCP Atlassian v2
> - Источники: support.atlassian.com (work types, request types, queues, SLA, automation, migration); MCP `listJiraProjects`, `listJiraProjectIssueTypesMetadata`, `listJiraStatuses`, `getJsmRequestCreationOptions`, `getJsmRequest`, `listJiraIssueTransitions`, `getJsmRequestTypeFields`
> - Проверенные команды: MCP-вызовы вернули пространства `HELL`/`KAN`/`SAM1`, 7 request types и 19 статусов; `getJsmRequest` — approval `pending`, `approvers: []`; `decideJsmRequestApproval` — HTTP 403; `transitionJsmRequest` — HTTP 500; `transitionJiraIssue` (9042, 9028) перевёл HELL-2 в Completed; созданы HELL-6…HELL-10 с `Change type = Standard` и статусом `Triage`; перечислены все 26 инструментов MCP и проверен реестр операций — delete/trash/archive work item отсутствуют; миграционный путь сверен с официальной статьёй (print-версия docs)
> - Не проверено: точные названия пунктов меню в живом UI; доступность SLA на Free-плане; удаление request types и сама миграция не выполнялись; планы HELL-6…HELL-10 пользователем ещё не выполнены
