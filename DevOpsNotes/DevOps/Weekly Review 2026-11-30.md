---
type: review
status: seed
topic: weekly-review
difficulty: 1
created: 2026-11-30
review_at: 2026-12-07
verified: false
last_verified:
tags: [devops, review]
---

# Weekly Review — 2026-11-30

> [!note] Добавлено агентом — 2026-11-30
> Первый Weekly Review в vault. Собран из Board «Отчёты недели» (23–29.11), [[DevOps/Learning Log|Learning Log]], [[DevOps/Review Queue|Review Queue]], [[DevOps/Skills Matrix|Skills Matrix]] и `git log --since=2026-11-23`. Оценки — по фактам, без «старался».

## Победы

- `HELL-6` закрыт end-to-end 30.11: свой `compose.yaml` (frontend + backend), свой `nginx.conf` с `resolver`/`upstream … resolve`, фронтенд сведён с контрактом бэкенда. `nginx -t` OK, `/` и `/api/tanks` → 200, Jira → Completed.
- Разобран 502 на своём стенде: nginx резолвит имя upstream один раз при старте, внешний резолвер вернул fake-ip `198.18.0.46` — отсюда «upstream prematurely closed connection». Решение — Docker DNS `127.0.0.11` + `resolve`, проверено на 1.30.7.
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
- `review_at` сдвинут: containers/k8s/security — 01.12, nginx — 02.12, Linux internals — 03.12.

## Заметки

- Создано: этот отчёт; `Missed.md` (генерируется `missed.py`).
- Обновлено: [[DevOps/Notes/Linux/Cgroups|Cgroups]], [[DevOps/Notes/Linux/Namespaces|Namespaces]], [[DevOps/Notes/Tools/Jira|Jira]], Board, Roadmap, Review Queue.
- Требует фактчека: `Namespaces.md` — Q1/Q2/Q4 (`uid_map`, `--fork`, `--mount-proc`), лабы mnt/uts/ipc помечены `verified: false`.

## Следующая неделя

- **Фокус:** этап 2 «Сеть» — `HELL-9` (504 по `proxy_read_timeout`), дальше по `Due date` `HELL-7`…`HELL-10`.
- **Лабораторная:** воспроизвести 504 на своём стенде (`proxy_read_timeout`), снять `error.log` и цифры, дописать runbook [[DevOps/Notes/Networks/nginx-reverse-proxy|nginx: 502 и 504]].
- **Проект:** `HELL-7`/`HELL-8` по срокам 01–02.12; стенд `Practice/nginx` — единственный рабочий, не ломать.
- **Что проверить:** повторы 01.12–03.12; разморозить `flow.go` как атомарный Go-слот; 1–2 live-сессии `/live go` (последняя 2026-11-06).

## Связи

- [[DevOps/Board|Board]] · [[DevOps/Learning Log|Learning Log]] · [[DevOps/Review Queue|Review Queue]] · [[DevOps/Skills Matrix|Skills Matrix]] · [[DevOps/Roadmap|Roadmap]]

> [!check] Проверено
> - Дата: 2026-11-30
> - Окружение: vault `~/DevOps_Notes`, git `53e46969` + рабочее дерево; стенд `Practice/nginx` — nginx 1.30.7, Docker 29.10.1
> - Источники: Board «Отчёты недели» 23–29.11, Learning Log, Review Queue, `git log --since=2026-11-23`, Jira `HELL-6`
> - Проверенные команды: `git log --since`, `docker compose ps`, `docker compose exec client nginx -t`, `curl -I localhost:8080/`, `curl -I localhost:8080/api/tanks`, `getJiraIssue HELL-6`
> - Не проверено: `devops-verifier` не прогонялся (лимит free-tier); цифры 502/504 взяты из заметки-источника, заново не измерялись
