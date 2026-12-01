---
type: review
status: seed
topic: weekly-review
difficulty: 1
created: 2026-11-30
review_at: 2026-12-07
verified: true
last_verified: 2026-12-01
tags: [devops, review]
---

# Weekly Review — 2026-11-30

> [!note] Добавлено агентом — 2026-11-30
> Первый Weekly Review в vault. Собран из Board «Отчёты недели» (23–29.11), [[DevOps/Learning Log|Learning Log]], [[DevOps/Review Queue|Review Queue]], [[DevOps/Skills Matrix|Skills Matrix]] и `git log --since=2026-11-23`. Оценки — по фактам, без «старался».

## Победы

- `HELL-6` закрыт end-to-end 30.11: свой `compose.yaml` (frontend + backend), свой `nginx.conf` с `resolver`/`upstream … resolve`, фронтенд сведён с контрактом бэкенда. `nginx -t` OK, `/` и `/api/tanks` → 200, Jira → Completed.
- Разобран 502 на своём стенде: nginx резолвит имя upstream один раз при старте; по гипотезе, внешний резолвер вернул fake-ip `198.18.0.46` — отсюда «upstream prematurely closed connection». Решение — Docker DNS `127.0.0.11` + `resolve`, проверено на 1.30.7.
- Harness: устранён рассинхрон утро/вечер (`Persistent=false`, `flock` с кодом 75, ротация сессии по дате); ротация проверена smoke-тестом. KodeKloud выведен из трекинга — напоминание вместо карточки.
- Инфраструктура за неделю: Jira-таймер с тремя JQL, `/missed` из трёх источников, `/sources` в одну сессию, алерт при падении ритуала; 26.11 — PII-чистка публикуемых файлов.

## Пробелы

- **Containers:** кэш слоёв и `COPY` — повторный провал; PID 1 не разбирался. Named volumes vs bind mounts — закрыто.
- **Kubernetes:** Service описан как «имя каждому поду» — фактически ошибка; Secret/base64 и namespace-scoped Role — верно.
- **Security:** encryption at rest перевёрнут (думал, что без настройки etcd уже шифрует); least privilege — без ответа.
- **Linux internals:** `pid` ns нельзя перенести процессом (`setns` действует на детей), вложенность ns — не усвоена.
- **Регулярность:** 24.11 — ноль изменений; 27–29.11 — REST. MIN закрыт 26.11 и 30.11. Go-слот стоит три недели (`flow.go` в «Заморозке»). Live не было с 2026-11-06.

## Квиз

- Результат: 4 карточки Diagnostics + nginx; из 6 отвеченных пунктов верно/частично — 4.
- Слабые темы: Service vs pod DNS, encryption at rest, `COPY`/кэш слоёв, `setns` для `pid` ns.
- `review_at` сдвинут: containers/k8s/security/Linux internals — 01.12, nginx — 02.12.

## Заметки

- Создано: этот отчёт; `Missed.md` (генерируется `missed.py`).
- Обновлено: [[DevOps/Notes/Linux/Cgroups|Cgroups]], [[DevOps/Notes/Linux/Namespaces|Namespaces]], [[DevOps/Notes/Tools/Jira|Jira]], Board, Roadmap, Review Queue.
- Требует фактчека: `Namespaces.md` — Q1/Q2/Q4 (`uid_map`, `--fork`, `--mount-proc`), лабы mnt/uts/ipc помечены `verified: false`.

## Следующая неделя

- **Фокус:** этап 2 «Сеть» — `HELL-7` (TLS, 01.12), затем `HELL-8` (02.12), `HELL-9` (03.12), `HELL-10` (04.12).
- **Лабораторная:** воспроизвести 504 на своём стенде (`proxy_read_timeout`), снять `error.log` и цифры, дописать runbook [[DevOps/Notes/Networks/nginx-reverse-proxy|nginx: 502 и 504]].
- **Проект:** `HELL-7`/`HELL-8` по срокам 01–02.12; стенд `Practice/nginx` — единственный рабочий, не ломать.
- **Что проверить:** повторы 01.12–03.12; разморозить `flow.go` как атомарный Go-слот; 1–2 live-сессии `/live go` (последняя 2026-11-06).

## Связи

- [[DevOps/Board|Board]] · [[DevOps/Learning Log|Learning Log]] · [[DevOps/Review Queue|Review Queue]] · [[DevOps/Skills Matrix|Skills Matrix]] · [[DevOps/Roadmap|Roadmap]]

> [!check] Проверено
> - Дата: 2026-11-30 – 2026-12-01
> - Окружение: vault `~/DevOps_Notes`, git `b890f694` + рабочее дерево; стенд `Practice/nginx` — nginx 1.30.7 (`nginx:1.30`), Docker 29.10.1, Docker Compose 5.8.1; `nginx:alpine` — 1.31.7
> - Источники: Jira `getJiraIssue HELL-6` + changelog, `searchJiraIssuesUsingJql(project = HELL)`; nginx.org — `ngx_http_upstream_module` (`resolve`, `resolver` в `upstream` с 1.27.3), `ngx_http_proxy_module` (`proxy_connect_timeout` 60s, «usually cannot exceed 75 seconds», `proxy_read_timeout` 60s, `proxy_pass`); Board «Отчёты недели» 23–30.11, Learning Log, Review Queue, Missed.md
> - Проверенные команды: `docker version` → 29.10.1; `docker compose version` → 5.8.1; `docker compose config`; `docker compose exec client nginx -t`; `docker exec client nginx -v` → 1.30.7; `curl -I localhost:8080/` → 200; `curl localhost:8080/api/tanks` → 200 JSON; `curl -I localhost:8080/api/tanks` → 404 (HEAD не зарегистрирован в Gin); `getent hosts backend` → 172.18.0.2; `nginx -t` с `resolver` в `server {}` → `no resolver defined to resolve names at run time`; `nginx -t` с `resolver` в `upstream` → OK; `ss -lnup` на хосте — `127.0.0.11:53` не слушается; `git show 074eac98:…/compose.yaml`
> - Не проверено: transition `9028` — API не отдаёт id перехода (changelog: только `Implementing → Completed`, сейчас доступен `9082`); fake-ip `198.18.0.46` — гипотеза, конкретный адрес и событие не воспроизводимы; версия «`client` стартовал на 200 мс раньше `backend`» не подтверждена (текущий `docker inspect` показывает обратное, в compose `depends_on`); цифры 502/504 (2.003 s / 0.0009 s) заново не измерялись — старый стенд удалён; `Namespaces.md` Q1/Q2/Q4 и лабы mnt/uts/ipc не проверялись
