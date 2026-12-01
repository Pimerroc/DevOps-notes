---
type: runbook
status: growing
topic: nginx
difficulty: 3
created: 2026-11-20
review_at: 2026-12-04
verified: true
last_verified: 2026-11-30
tags: [devops, nginx, reverse-proxy, runbook]
---

# nginx: 502 и 504 за reverse proxy

> [!summary] Симптом «клиент получает 502 или 504, а бэкенд вроде живой» разбирается за минуту, если смотреть код ответа, `time_total` и строку из `error.log`: 502 — отказ или обрыв на стороне upstream (RST, `upstream prematurely closed connection`), 504 — соединение не установилось за `proxy_connect_timeout` или ответ не пришёл за `proxy_read_timeout`.

## Источники

- [ngx_http_proxy_module: proxy_connect_timeout](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_connect_timeout) — таймаут установления соединения с upstream
- [ngx_http_proxy_module: proxy_read_timeout](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_read_timeout) — таймаут чтения ответа
- [ngx_http_proxy_module: proxy_pass](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass) — как задаётся upstream и что происходит с URI
- [ngx_http_core_module: error_page](https://nginx.org/en/docs/http/ngx_http_core_module.html#error_page) — подмена тела ответа при 502/504
- [ngx_http_log_module: log_format](https://nginx.org/en/docs/http/ngx_http_log_module.html#log_format) — `$request_time`, `$upstream_response_time`
- [Официальный образ nginx в Docker](https://hub.docker.com/_/nginx) — логи контейнера идут в stdout/stderr
- Стенд: цифры сняты 2026-11-20 на агентском стенде `DevOpsNotes/Practice/nginx/` (nginx 1.31.7, `nginx:alpine`, Docker 29.10.0, compose 5.8.0); тот стенд удалён, текущий `Practice/nginx/` — своя пересборка под `HELL-6`

## Воспроизведение

> [!note] Добавлено агентом
> Артефакты опыта (compose, `conf/snippets`, `certs/`) удалены вместе со старым стендом. Ниже — схема опыта и снятые значения; воспроизведение на своём стенде — задача `HELL-8`.

Схема: reverse proxy на `:8080`, `location /api/` → upstream-контейнер, `proxy_connect_timeout 2s`. Upstream гасится и поднимается (`docker stop` / `docker start`), после каждого шага — `curl -w '%{http_code} %{time_total}'`.

Фактический вывод 2026-11-20 (nginx 1.31.7, `proxy_connect_timeout 2s`):

| Состояние upstream | Код | Время ответа |
|---|---|---|
| контейнер остановлен | `504` | `2.003` с |
| контейнер только что запущен, порт не слушает | `502` | `0.0009` с |
| контейнер работает | `200` | — |

## Разбор

> [!note] Добавлено агентом
> Строки из `docker logs` web-контейнера (`nginx:alpine` 1.31.7):

```text
[error] upstream timed out (110: Operation timed out) while connecting to upstream,
        request: "GET /api/ HTTP/1.1", upstream: "http://172.18.0.2:80/", host: "localhost:8080"

[error] connect() failed (111: Connection refused) while connecting to upstream,
        request: "GET /api/ HTTP/1.1", upstream: "http://172.18.0.2:80/", host: "localhost:8080"
```

### Таблица решений

| Что видно | Что это значит | Куда смотреть |
|---|---|---|
| `502`, ответ мгновенный | SYN получил RST: процесс не слушает порт | `ss -ltnp` на upstream, `docker ps` |
| `504` за `proxy_connect_timeout` | SYN ушёл в никуда: IP есть, хоста за ним нет | сеть/маршрут, жив ли контейнер, firewall (DROP) |
| `504` за `proxy_read_timeout` | соединение есть, приложение молчит | логи приложения, `pg_stat_activity`, GC/локи |
| `502` после рестарта upstream | nginx держит старый IP из `proxy_pass` | `nginx -s reload` или `resolver` + переменная |

`upstream_response_time` в `access.log` показывает, сколько ждали бэкенд: `-` — до upstream дело не дошло, число больше `proxy_read_timeout` — таймаут чтения.

Дефолты по документации: `proxy_connect_timeout 60s`, `proxy_read_timeout 60s`; connect-таймаут «обычно не может превышать 75 секунд». На стенде оба уменьшены — иначе сбой ждать минуту.

### DNS upstream: адрес кэшируется на старте

> [!note] Добавлено агентом — 2026-11-30
> Случай со стенда `Practice/nginx/` (`HELL-6`), nginx 1.30.7, Docker 29.10.1.

`proxy_pass http://backend:8080/` с литеральным именем резолвится **один раз при загрузке конфига** и держится в памяти воркера. `resolver` на такое имя не влияет — он нужен только для `resolve` в `upstream` или для имён в переменных.

Что произошло: на момент инцидента сервиса `backend` в compose не было (`074eac98`, 26.11), имени `backend` в DNS Docker не существовало; запрос ушёл во внешний резолвер, тот вернул `198.18.0.46` (диапазон `198.18.0.0/15`, похоже на fake-ip прокси-клиента). nginx стартовал без ошибки и закэшировал чужой адрес:

```text
[error] upstream prematurely closed connection while reading response header from upstream,
        request: "GET /api/tanks HTTP/1.1", upstream: "http://198.18.0.46:8080/tanks", host: "localhost:8080"
```

Симптом отличается от `connection refused`: TCP кто-то принимает (TUN-прокси), но ответа нет. `docker compose restart client` лечит разово, `depends_on` — только порядок старта, но не смену IP.

Рабочая схема:

```nginx
resolver 127.0.0.11 valid=60s ipv6=off;   # встроенный DNS Docker, http-контекст

upstream api {
    zone api 128k;
    server backend:8080 resolve;
}

server {
    location /api/ { proxy_pass http://api/; }
}
```

Схема обобщённая: на стенде зона называется `dimok` (128k), upstream — `backend` (совпадает с именем контейнера).

Проверено `nginx -t`: `resolver` внутри `server {}` **не виден** блоку `upstream` (`no resolver defined to resolve names at run time`); рабочая зона — верх файла (`http`) или сам `upstream` (с 1.27.3). `127.0.0.11` существует только в netns контейнера, на хосте его никто не слушает.

Проверка: `docker compose exec client getent hosts backend`, `docker compose exec client nginx -t`, `curl -s localhost:8080/api/tanks`.

### Ловушка официального образа

В `nginx:alpine` файлы логов — симлинки:

```text
/var/log/nginx/access.log -> /dev/stdout
/var/log/nginx/error.log  -> /dev/stderr
```

`docker exec <web> tail /var/log/nginx/error.log` **зависает** (tail ждёт данных от `/dev/stdout`). Логи читаются через `docker logs <web>`, а файл в контейнере — только если в конфиге переопределён `access_log`/`error_log` на реальный путь.

## Вопросы

1. Клиент получает 504 за 2 секунды, бэкенд-контейнер в статусе `Up`. Где смотреть в первую очередь?
   **Ответ:**
2. Чем `proxy_connect_timeout` отличается от `proxy_read_timeout` по симптому в логах?
   **Ответ:**
3. Почему `docker exec ... tail /var/log/nginx/error.log` на официальном образе не даёт вывода?
   **Ответ:**

## Связи

- [[DevOps/Board|Board]] · [[DevOps/Notes/Tools/Jira|Jira]]
- Стенд: `DevOpsNotes/Practice/nginx/` — своя пересборка (`HELL-6`); цифры ниже — со старого, уже удалённого агентского стенда

> [!check] Проверено
> - Дата: 2026-12-01 (фактчек и DNS upstream), 2026-11-22 (сверка), измерения 502/504 — 2026-11-20
> - Окружение: Docker 29.10.1, `nginx:1.30.7` (стенд `Practice/nginx`), `nginx:alpine` 1.31.7 (старый стенд), Docker Compose 5.8.1, хост Linux
> - Источники: nginx.org (proxy_connect_timeout, proxy_read_timeout, proxy_pass, error_page, log_format; `ngx_http_upstream_module` — `resolve`, `zone`, `resolver` в upstream с 1.27.3), docs Docker Hub для образа nginx; внешний фактчек `devops-verifier` — 2026-12-01
> - Проверенные команды: `docker compose up -d`, `nginx -t`, `curl -I localhost:8080/` → 200, `curl -s localhost:8080/api/tanks` → 200 JSON, `curl -I localhost:8080/api/tanks` → 404 (HEAD не зарегистрирован в Gin), `docker stop`/`start`, `docker logs`, `ls -l /var/log/nginx`, `getent hosts backend`, `docker inspect -f '{{.State.StartedAt}}'`, `git show 074eac98:…/compose.yaml`
> - Не проверено: поведение под нагрузкой и keepalive к upstream; 504 по `proxy_read_timeout` на медленном приложении (воспроизведён только connect-таймаут); цифры 502/504 (2.003 s / 0.0009 s) заново не измерялись — старый стенд удалён. Принадлежность `198.18.0.46` к fake-ip прокси-клиента — гипотеза, механизм не подтверждён. Версия «`client` стартовал на 200 мс раньше `backend`» снята как неподтверждённая (текущий `docker inspect` показывает обратное, в compose `depends_on`).
