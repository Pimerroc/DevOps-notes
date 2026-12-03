# Memory INDEX

> [!note] Добавлено агентом
> Вики-индекс устойчивых фактов между сессиями. Читается `brief.sh` в каждый брифинг. Одна строка — один факт, ссылка — на страницу с деталями. Пополнение — вечерний ритуал, шаг 6 (фильтры в [[../../harness/README.md|README памяти]] — переиспользуемо, проверено, неочевидно).

## Инфраструктура и стенды

- nginx-стенд `Practice/nginx/` — своя пересборка (`client` nginx:1.30, пустой `nginx/nginx.conf`, gin-бэк `app/` вне compose), не запущен; план в Jira: `HELL-6` (Implementing), `HELL-7`…`HELL-10` (Triage). Разбор 502/504 — `Notes/Networks/nginx-reverse-proxy.md` (цифры со старого удалённого стенда)
- nginx-стенд 2026-11-25: бэк — `Practice/nginx/app/backend/` (свой `go.mod`/`go.sum`, `module app`; `server/main.go` с `/tanks` и `Run("localhost:80")`; multi-stage `Dockerfile` `golang:latest` → `scratch`, не собирался); в compose не подключён
- nginx-стенд 2026-12-01 (`HELL-7`): TLS — self-signed `Di.crt`/`dimok.key` в `Practice/nginx/dimok_certs/`, SAN `DNS:localhost,DNS:DI,IP:127.0.0.1`; `nginx.conf` — `listen 443 ssl` + `return 301 https://$host:8443$request_uri`, порт `8443:443`; OpenSSL 4.1.0 — `-nodes` deprecated alias, использовать `-noenc`; `openssl verify -CAfile ... -verify_hostname` OK, mismatch `62`; ключ не в `.gitignore` — в коммит не включать
- Docker Deep Dive (Poulton): примеры книги — клон `github.com/nigelpoulton/ddd-book` в `Practice/Docker_Paulton/ddd-book` (свой `.git`; в vault не коммитится, исключён `.gitignore`); практика по примерам не начата. С 2026-11-26 — фокус свободного слота, этап 3 «Containers» считается начатым досрочно (статус в [[DevOps/Roadmap|Roadmap]])
- minikube: кластер `digradation_in_kube` (отдельный репозиторий, работа по выходным вне vault); rabbit 1/1 Ready (readiness-фикс), redis применён, цепочка Service→DNS→endpoints закрыта; дубли сервисов и nginx-deployment — на решение пользователя
- docker MCP gateway → MCP_DOCKER (профиль в `~/.config/opencode/opencode.json`)
- Telegram-пайплайн (`AgentStuff/DevOps/harness/telegram_bot.py`, `telegram-morning.sh`): `devops-telegram-morning.timer` 05:00 (заменяет утренний ритуал) + `telegram-bot.service` (long polling). Требует прокси — Throne на `127.0.0.1:2080`, прямой доступ к `api.telegram.org` блокируется. Токен в `private/.env`, в окружение агента не передаётся. Пропущенное сводится в `DevOpsNotes/DevOps/Missed.md` (`missed.py`: Review Queue + Board «Отложено» + фактчек), бот отдаёт его по `/missed`. Рядом — `devops-jira-reminder.timer` 07:00 (`jira_reminder.py`: Jira REST по JQL → Telegram, квоту Automation не тратит)
- Ритуал: `telegram-morning.sh` (05:00) вызывает `run.sh morning`, `devops-ritual-evening.timer` (21:00) — `run.sh evening`; оба юнита `Persistent=true` — после простоя догон срабатывает при старте, и утро с вечером могут прийти в один ход одной сессии (2026-11-29 06:20: догон вечера 11-28 + утро 11-29)
- Ритуал после фикса 2026-11-29 (`8895db84`): `devops-ritual-evening.timer` `Persistent=false`, `devops-telegram-morning.timer` `Persistent=true`; `flock` в `run.sh` (утро/вечер не пишут Board одновременно); ротация ритуальной сессии по дате `session-date`. Строка выше описывает состояние до фикса (не переписана)
- nginx-стенд 2026-12-02 (`HELL-8`): `proxy_read_timeout 2s` в `location /api/`, `/slow` (`time.Sleep(5s)`) в `app/backend/server/main.go` — оба закоммичены (`6c072d1d`); замеры 502 `0.0167 s` (`connect() failed (111)`, закрытый порт `backend:8081`) и 504 `2.021 s` (`upstream timed out (110)`). `113 No route to host` = бэк остановлен, IP исчез; при `stop backend` был не RST, а `upstream prematurely closed connection` на fake-ip `198.18.0.31` (Docker DNS без ответа → внешний резолвер). Bind-mount одного файла + rename в nvim = старый inode → `--force-recreate` (надёжнее монтировать каталог). `error.log` в контейнере — симлинк на `/dev/stderr`, смотреть `docker compose logs client`. `dimok.key` закрыт `.gitignore` внутри `dimok_certs/`

## Jira (<site>.atlassian.net)

- Карта интерфейса и пространств: [[DevOps/Notes/Tools/Jira]] — HELL (service_desk, team-managed), KAN (software), SAM1 (демо)
- Change-цикл: approval-гейт на Review снят; `transitionJsmRequest` для team-managed не работает (HTTP 500) — переходы только через `transitionJiraIssue`
- Опция `Change type` = `Standard` (была `Standart`; customfield_10054/id 10103) — переименована 2026-11-20
- HELL: остались `HELL-6`…`HELL-10` (план nginx); `HELL-1`–`HELL-5` удалены в UI; `Due date` проставлены 2026-11-27 (30.11 → 04.12), правило `Triage AND duedate <= now()` до 2026-12-01 матчит 0 тикетов, `HELL-6` в `Implementing` под него не попадает — агентское закрытие зачётом не считается
- Миграция в company-managed отложена: team-managed хватает; процедура bulk move — в [[DevOps/Notes/Tools/Jira]]
- `HELL-6` — **Completed** 2026-11-30 (transition 9028): `Practice/nginx/` end-to-end, `nginx -t` OK, `/` → 200, `/api/tanks` → 200 JSON; подробности — [[DevOps/Weekly Review 2026-11-30]]
- `HELL-7` — **Completed** 2026-12-01: TLS на `Practice/nginx/` (self-signed + 301→8443); transition 9028 API не подтверждён; детали — Board/Learning Log
- `HELL-8` — **Completed** 2026-12-02: 502 (`RST`/`111`, 0.0167 s) и 504 (`timed out`, 2.021 s) на `Practice/nginx/`, комментарий с замерами
- `HELL-9` — **Completed** 2026-12-03: 504 `while connecting` (`2.018 s`, `10.255.255.1`) vs `while reading response header` (`2.026 s`, `/api/slow`); конфиг очищен, `/api/tanks` 200
- `HELL-10` — **Completed** 2026-12-03: `ab -n 500 -c 50 -k` `/api/tanks` — `keepalive 0` → 501 `TIME_WAIT` на client, `ESTAB` 1, RPS 2885; default `keepalive 32` → 0 `TIME_WAIT`, 38 `ESTAB`, RPS 2683; проверка в netns client (`netshoot`)
- `HELL-11` — заведён 2026-12-03 (`Due date` 2026-12-04): nginx как LBR, 2–3 бэка, пассивные health checks (`max_fails`/`fail_timeout`), `proxy_next_upstream`, keepalive, таймауты; DoD — 0 5xx при остановке одного бэка

## Заметки-правила

- Формат заметки — карточка (Источники/Воспроизведение/Вопросы/Разбор/[!check]); пересказ теории не пишем; ссылки URL — только `[!check]` и `## Источники`
- Board — только учебный контур: digradation и harness туда не попадают
- Личное расписание занятий — только в `AgentStuff/DevOps/private/` (вне git). В заметках, Board и отчётах его содержимое не цитируется: ни курсы, ни время пар, ни аудитории. В публичных файлах допустимы только производные оценки нагрузки («2–3 ч в день с парами»)
- Повторный факт — сначала `rg` на дубль, потом запись
