---
type: runbook
status: growing
topic: jira-jsm
difficulty: 2
created: 2026-11-20
review_at: 2026-12-04
verified: true
last_verified: 2026-11-22
tags: [devops, jira, jsm]
---
# Jira: карта интерфейса

> [!summary] Где в Jira что лежит и как не путать space, work type, request type, status, queue и SLA. Опора — фактическое состояние сайта `<site>.atlassian.net` на 2026-11-22.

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

1. Открыть `https://<site>.atlassian.net` → **Spaces**.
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

| Сущность          | Что это                                    | Где живёт                                                                                        |
| ----------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------ |
| Space             | проект; граница тикетов и доступов         | список Spaces                                                                                    |
| Work type         | категория работы                           | Project settings → Work types / Request types                                                    |
| Request type      | форма портала, привязанная к work type     | Project settings → Request types                                                                 |
| Status / workflow | состояния и переходы конкретного work type | в team-managed service space отдельного раздела `Workflows` нет: Request types → `Edit workflow` |
| Queue             | сохранённый фильтр для агента              | сайдбар → Queues                                                                                 |

Плюс два слоя сверху: **SLA** (таймер на статус) и **Automation** (триггер → условие → действие).

### Фактические статусы `HELL`

| Work type          | Набор статусов                                                                     |
| ------------------ | ---------------------------------------------------------------------------------- |
| Request a change   | Planning, Triage, Implementing, Review, Completed, Declined, Canceled, Blocked     |
| Report an incident | Open, Work in progress, Resolved, Closed, Canceled, Blocked                        |
| Problem            | Open, Under investigation, Under review, Closed, Canceled, Blocked                 |
| Get IT help        | Waiting for support, Waiting for customer, Escalated, Completed, Canceled, Blocked |

Порядок переходов задаёт workflow, а не этот список: набор статусов сам по себе порядок не определяет.

### Approval-гейт в team-managed service space (снят)

> [!note] Добавлено агентом
> В team-managed service space нет отдельного редактора `Workflows`. Согласование настраивается из request type: **Space settings → Request management → Request types → Request a change → Edit workflow → статус Review → панель APPROVAL**.

- Пока APPROVAL стоял на `Review`, change-тикет не выходил из статуса: `finalDecision: pending`, `approvers: []`, `canAnswerApproval: false`; `decideJsmRequestApproval` → HTTP 403 `You don't have approve permission.`; `transitionJiraIssue` → `TRANSITION_FAILED: Can't move (...)`.
- `transitionJsmRequest` для team-managed не работает: HTTP 500 `Customer transitions have not yet been implemented in next-gen projects.` Переходы выполняются только через `transitionJiraIssue`.
- После удаления гейта в UI переход `Approve` стал `isAvailable: true`, а запись approval осталась `pending` с пустыми `approvers` — устаревший артефакт, переходам не мешает.
- Инциденты гейту не подвержены: у `Report an incident` другой workflow.
- Тикеты, на которых это проверялось, удалены в UI 2026-11-22; факты о механике остаются в силе.

Проверка: `getJsmRequest` с `include: ["approvals"]`, `listJiraIssueTransitions` с `includeUnavailableTransitions: true`.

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

### Тикеты `HELL` — фактическое состояние 2026-11-22

> [!note] Добавлено агентом
> Список снят через `searchJiraIssuesUsingJql(project = HELL)`; статусы и `Change type` сверены по каждому тикету. `HELL-2`…`HELL-5` (агентские, в том числе закрытые за пользователя) удалены в UI 2026-11-22. Остались тестовый `HELL-1` и план nginx-трека `HELL-6`…`HELL-10`, у всех запланированных — `Change type = Standard`.

| Ключ      | Тип              | Статус              | Что внутри                                                                                                 |
| --------- | ---------------- | ------------------- | ---------------------------------------------------------------------------------------------------------- |
| `HELL-1`  | Email request    | Waiting for support | тестовый тикет «s», не ITSM-контур                                                                         |
| `HELL-6`  | Request a change | **Implementing**    | ПЛАН: поднять reverse proxy руками с нуля; DoD — два URL 200, конфиг написан пользователем                 |
| `HELL-7`  | Request a change | Triage              | ПЛАН: self-signed TLS, `openssl verify`/`s_client`, hostname mismatch; DoD — `curl --cacert` → 200 на 8443 |
| `HELL-8`  | Request a change | Triage              | ПЛАН: 502 (RST) и 504 (молчаливый upstream), логи `error.log`; DoD — оба кода с таймингами                 |
| `HELL-9`  | Request a change | Triage              | ПЛАН: 504 через `proxy_read_timeout` на медленном upstream; DoD — 504 в `curl` и логе                      |
| `HELL-10` | Request a change | Triage              | ПЛАН: нагрузка, `rt`/`urt`, ESTABLISHED/TIME_WAIT до и после keepalive; DoD — сравнение до/после           |

**Удаление тикетов через MCP недоступно.** В каталоге 26 инструментов Atlassian MCP и в полном реестре операций нет `delete` / `trash` / `archive` для Jira work item — чистка только через UI проекта. Так и было сделано: `HELL-2`…`HELL-5` удалены вручную.

### Напоминания о плане на Free-плане

> [!note] Добавлено агентом — 2026-11-26 (переписано)
> Прошлая версия начиналась с расчёта квоты и не отвечала на вопрос «что нажимать». Здесь наоборот: сначала границы возможного, потом шаги.

**Задача.** Push на телефон, если тикет дня не начат или не двигается.

### Что Jira умеет, а что нет

- **Умеет:** запуск по cron → проверка условия → действие (комментарий, смена поля, письмо, переход статуса).
- **Не умеет:** «повторять каждые 5–10 минут, пока статус не сменится». Такого шага в automation нет: каждый запуск независим, управлять можно только расписанием (cron) и условием.
- **Push на телефон даёт не правило, а уведомления Atlassian.** Правило создаёт событие (комментарий с упоминанием, смена assignee), приложение Atlassian показывает его как push. Нет приложения или выключены уведомления — правило отработает, телефон промолчит.

### Квота запусков

Шаг — это каждый исполненный триггер, условие и действие. Free-план: **JSM — 1 250 шагов/мес** на подписку, Jira — 150; счёт общий на все правила сайта.

| Cron (07:00–21:00) | Прогонов в день | Шагов в месяц | Влезает в 1 250 |
|---|---|---|---|
| `*/10` | 84 | ≈ 5 040 | нет, вчетверо больше |
| `*/30` | 28 | ≈ 1 680 | нет |
| `0 *` (каждый час) | 14 | ≈ 840 | да, запас тонкий |
| `0 7,13,19` | 3 | ≈ 120–180 | да, с большим запасом |

### Шаги: правило «тикет дня не начат»

Предусловия (без них правило бесполезно):
1. `Assignee` на тикетах — ты.
2. `Due date` заполнен у активных тикетов: `HELL-6`…`HELL-10` сейчас без дат.
3. Приложение Atlassian на телефоне, push включён.

Действия в UI:
1. Проект `HELL` → **Project settings** → **Automation** → **Create rule**.
2. Имя: `Тикет дня не начат`.
3. Триггер → **Scheduled** → «Run this rule on a schedule» → cron `0 7,13,19 * * *`. Если есть переключатель «Run a JQL query» — включить и вставить:
   `project = HELL AND status = Triage AND duedate <= now()`
4. Действие → **Add comment**:
   `Не начато. MIN на сегодня — в Board. [~accountid:<твой>]`
   `accountId` берётся из `https://<site>.atlassian.net/rest/api/3/myself` (поле `accountId`) или из URL своего профиля.
5. Опубликовать → включить.
6. **Проверка:** Automation → Audit log должен показать прогон; в тикете — комментарий.

Второе правило (по желанию): `Нет движения` — тот же триггер раз в день, JQL `project = HELL AND status = Implementing AND updated <= -2d`, действие — метка `stale`.

### Если не сработало — по порядку

1. Правило включено? Выключенное правило в Audit log не появляется.
2. JQL вообще возвращает тикеты? Прогнать тот же JQL в Issues → Search — пустой результат объясняет тишину.
3. `Due date` заполнен? Пустая дата не проходит условие `duedate <= now()`.
4. Часовой пояс cron: сверить метки времени в Audit log со своим — если расходится, cron считается в другом поясе.
5. Квота: Settings → System → Global automation → Usage.
6. Телефон: упомяни себя вручную в комментарии. Не пикнуло — проблема в уведомлениях, а не в правиле.

### Чего не делать

- Не ставить `*/5`, `*/10` — квота выгорит за сутки, встанут все правила проекта.
- Не заводить отдельное правило на каждую тему: одно правило + JQL дешевле по шагам и проще в отладке.
- Не рассчитывать, что комментарий уйдёт «внутрь»: в JSM по умолчанию он может быть виден клиенту — проверить на первом же прогоне.

### Если нужен именно повтор каждые 5–10 минут

Тогда Jira остаётся источником статусов, а напоминает локальный таймер: systemd user timer раз в 10 минут дёргает Jira REST по тому же JQL и шлёт push в телефон (ntfy/Telegram), с троттлингом «не чаще одного push в 15 минут на тикет». Автоматизационные шаги не расходуются, нужен только API-токен в файле `chmod 600`. Реализация — отдельной задачей, когда правила из Jira начнут стабильно срабатывать.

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
> - Дата: 2026-11-22
> - Окружение: Jira Cloud, site `<site>.atlassian.net`, JSM Free; MCP Atlassian v2
> - Источники: support.atlassian.com (work types, request types, queues, SLA, automation, migration); MCP `listJiraProjects`, `listJiraProjectIssueTypesMetadata`, `listJiraStatuses`, `getJsmRequestCreationOptions`, `getJsmRequest`, `listJiraIssueTransitions`, `getJsmRequestTypeFields`
> - Проверенные команды: `searchJiraIssuesUsingJql(project = HELL)` вернул `HELL-1`, `HELL-6`…`HELL-10` (все запланированные — `Change type = Standard`, `HELL-6` — `Implementing`); `HELL-2`…`HELL-5` в выдаче отсутствуют — удалены в UI; `getJsmRequest` по `HELL-6` — approvals пусто; ранее: `decideJsmRequestApproval` — HTTP 403, `transitionJsmRequest` — HTTP 500, `transitionJiraIssue` — рабочий путь переходов; реестр операций MCP не содержит delete/trash/archive для work item; миграционный путь сверен с официальной статьёй
> - Не проверено: точные названия пунктов меню в живом UI; доступность SLA на Free-плане; удаление request types и сама миграция не выполнялись; планы `HELL-6`…`HELL-10` не выполнены

> [!check] Проверено — квоты автоматизации 2026-11-26
> - Дата: 2026-11-26
> - Окружение: Jira Cloud / JSM Free, site `<site>.atlassian.net`
> - Источники: [Automation step allowances](https://support.atlassian.com/cloud-automation/docs/how-is-my-usage-calculated/) (JSM/Service Collection Free — 1 250 шагов/мес, Jira Free — 150; usage-based billing с 2026-12-03), [Automation service limits](https://support.atlassian.com/cloud-automation/docs/automation-service-limits/) (5 одновременных правил на Free, предупреждение против интервала 5 минут), [Limitations in team-managed projects](https://support.atlassian.com/cloud-automation/docs/limitations-in-team-managed-projects-for-automation-rules/), [Jira automation triggers](https://support.atlassian.com/cloud-automation/docs/jira-automation-triggers/) (Scheduled: фиксированный интервал или cron)
> - Проверенные команды: `searchJiraIssuesUsingJql(project = HELL ORDER BY key ASC)` — 6 тикетов, `duedate` пуст у всех; арифметика шагов пересчитана от числа прогонов; JQL-формы `duedate < now()` и `now()` для полей Due/Updated — [JQL functions](https://support.atlassian.com/jira-software-cloud/docs/jql-functions/) и [JQL operators](https://support.atlassian.com/jira-software-cloud/docs/jql-operators/); относительная дата вида `updated > -1w` — страница service limits
> - Не проверено: доступность действий «Add comment» / «Edit work item» в team-managed JSM; поведение internal note в автоматизации; push на телефон — приложение не проверялось; правила не создавались; поведение scheduled-триггера с JQL на реальном проекте; точные подписи кнопок в Project settings → Automation; часовой пояс, в котором считается cron; ответ `/rest/api/3/myself` на этом сайте
