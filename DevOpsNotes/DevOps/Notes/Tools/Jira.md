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
| `HELL-7`  | Request a change | Completed           | self-signed TLS, `openssl verify`/`s_client`, hostname mismatch; DoD — `curl --cacert` → 200 на 8443 |
| `HELL-8`  | Request a change | Completed           | 502 (RST, `111`) и 504 (`timed out (110)`) с таймингами; комментарий в Jira — 2026-12-02                       |
| `HELL-9`  | Request a change | Completed           | 504: `while connecting` (2.018 s) vs `while reading` (2.026 s); комментарий в Jira — 2026-12-03                        |
| `HELL-10` | Request a change | Completed           | keepalive: `keepalive 0` → 501 `TIME_WAIT`; default 32 → 0 `TIME_WAIT` / 38 `ESTAB`; комментарий в Jira — 2026-12-03 |
| `HELL-11` | Request a change | Triage              | ПЛАН: nginx как LBR — пул 2–3 бекендов, `max_fails`/`fail_timeout`, `proxy_next_upstream`, keepalive, таймауты; DoD — 0 5xx при остановке одного бекенда; `Due date` 2026-12-04 |

**Удаление тикетов через MCP недоступно.** В каталоге 26 инструментов Atlassian MCP и в полном реестре операций нет `delete` / `trash` / `archive` для Jira work item — чистка только через UI проекта. Так и было сделано: `HELL-2`…`HELL-5` удалены вручную.

### Уведомление на телефон — одно в сутки

> [!note] Добавлено агентом — 2026-11-26
> Повторов нет: одно правило, один запуск в день. Так проще и дешевле — «долбить, пока статус не сменится» Jira не умеет, а частый cron съедает квоту автоматизации.

**Как это работает.** Правило по cron раз в день проверяет тикеты и оставляет комментарий с упоминанием себя. Упоминание создаёт уведомление, приложение Atlassian показывает его как push. Правило само push не отправляет: нет приложения или выключены уведомления — телефон промолчит.

**Квота.** Free: 1 250 шагов/мес на JSM-подписку (Jira Free — 150), шаг = каждый исполненный триггер/условие/действие. Один прогон ≈ 3 шага → ≈ 90 в месяц. Для сравнения: `*/10` — ≈ 5 040, вчетверо больше лимита.

**Предусловия.** `Assignee` на тикетах — ты; `Due date` заполнен; приложение Atlassian установлено, push включён.

> [!note] Добавлено агентом — 2026-11-27
> `Due date` проставлены: `HELL-6` → 2026-11-30, `HELL-7` → 2026-12-01, `HELL-8` → 2026-12-02, `HELL-9` → 2026-12-03, `HELL-10` → 2026-12-04 (по порядку зависимостей nginx-стенда).
> Пока ни одна дата не наступила, правило по JQL честно молчит: на 2026-11-27 запрос `project = HELL AND status = Triage AND duedate <= now()` возвращает 0 тикетов. Первый возможный прогон — 2026-12-01 (`HELL-7`, если он всё ещё в Triage). `HELL-6` в `Implementing` и под это правило не попадает никогда — для него нужно отдельное условие (`status = Implementing`), иначе напоминаний по нему не будет.

**Шаги.**

1. `HELL` → **Project settings** → **Automation** → **Create rule**.
2. Триггер → **Scheduled**, cron `0 7 * * *`. Если есть переключатель «Run a JQL query» — включить:
   `project = HELL AND status = Triage AND duedate <= now()`
3. Действие → **Add comment**: `MIN на сегодня — в Board. [~accountid:<твой>]`
   `accountId` — из `https://<site>.atlassian.net/rest/api/3/myself` (поле `accountId`) или из URL профиля.
4. Опубликовать → включить.
5. Проверка: Automation → **Audit log** показывает прогон, в тикете появился комментарий, телефон пикнул.

**Если тишина.**

1. Правило включено? Выключенное в Audit log не появляется.
2. Тот же JQL в Issues → Search возвращает тикеты? Пусто — правило честно молчит.
3. `Due date` заполнен? Пустая дата условие `duedate <= now()` не проходит.
4. Телефон: упомяни себя в комментарии вручную. Не пикнуло — дело в уведомлениях, не в правиле.

**Позже, если понадобится.** Повтор каждые N минут — не в Jira, а локальным таймером: systemd-юнит дёргает Jira REST по тому же JQL и шлёт push (ntfy/Telegram). Шаги автоматизации не расходуются. Второе правило «нет движения» — `status = Implementing AND updated <= -2d`, метка `stale`.

> [!note] Добавлено агентом — 2026-11-27
> Локальный вариант собран, пока правило в Jira не создано: `AgentStuff/DevOps/harness/jira_reminder.py` + `devops-jira-reminder.timer` (07:00, `Persistent=true`). Три блока в одном сообщении: просрочено, срок ≤ 1 дня, нет движения > 2 дней; дедупликация по дате (`--force` снимает), `--dry-run` показывает текст без отправки.
> Креденшелы — `JIRA_SITE`, `JIRA_EMAIL`, `JIRA_API_TOKEN` в `AgentStuff/DevOps/private/.env` (вне git). Токен создаётся в `id.atlassian.com` → Security → API tokens; правилом Jira Automation он не нужен и квоту не тратит.
> Почему не правило: квота JSM Free (1 250 шагов/мес), отсутствие условия «нет движения», `HELL-6` в `Implementing` под `status = Triage` не попадает.
> Проверено: юнит установлен и включён, прогон без токена завершается кодом 0 с записью `пропуск: не задано JIRA_EMAIL, JIRA_API_TOKEN` в journal. `[не проверено]` — живой вызов Jira REST и доставка в Telegram: токена пока нет.

**Какой путь выбрать.** Правило в Jira — если нужен push через приложение Atlassian и не жалко шагов квоты. Локальный таймер — если нужны условия, которых нет в JQL-триггере (`updated <= -2d`), и сообщение в Telegram рядом с утренним планом.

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

> [!check] Проверено — `Due date` и матчинг JQL 2026-11-27
> - Дата: 2026-11-27
> - Окружение: Jira Cloud / JSM Free, site `<site>.atlassian.net`, MCP Atlassian v2
> - Источники: `editJiraIssue` (поле `duedate`, формат `YYYY-MM-DD`); JQL-функция `now()` — [JQL functions](https://support.atlassian.com/jira-software-cloud/docs/jql-functions/)
> - Проверенные команды: `editJiraIssue` по `HELL-6`…`HELL-10` — все пять вернули ok; контрольные запросы `duedate = "2026-11-30"` → `HELL-6`, `"2026-12-01"` → `HELL-7`, `"2026-12-02"` → `HELL-8`, `"2026-12-03"` → `HELL-9`, `"2026-12-04"` → `HELL-10`; `duedate is not EMPTY` → 5 тикетов; `status = Triage AND duedate <= now()` → пусто
> - Не проверено: создание правила (в MCP нет операций для automation rules — `discover` по «automation rule», «create rule», «jql scheduled» пуст); push на телефон; поведение правила после 2026-12-01
