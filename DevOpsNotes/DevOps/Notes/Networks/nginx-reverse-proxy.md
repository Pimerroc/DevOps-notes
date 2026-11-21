---
type: runbook
status: growing
topic: nginx
difficulty: 3
created: 2026-11-20
review_at: 2026-12-04
verified: true
last_verified: 2026-11-20
tags: [devops, nginx, reverse-proxy, runbook]
---

# nginx: 502 и 504 за reverse proxy

> [!summary] Симптом «клиент получает 502 или 504, а бэкенд вроде живой» разбирается за минуту, если смотреть код ответа, `time_total` и строку из `error.log`: 502 — соединение отклонено (RST), 504 — соединение не установилось за `proxy_connect_timeout` или ответ не пришёл за `proxy_read_timeout`.

## Источники

- [ngx_http_proxy_module: proxy_connect_timeout](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_connect_timeout) — таймаут установления соединения с upstream
- [ngx_http_proxy_module: proxy_read_timeout](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_read_timeout) — таймаут чтения ответа
- [ngx_http_proxy_module: proxy_pass](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass) — как задаётся upstream и что происходит с URI
- [ngx_http_core_module: error_page](https://nginx.org/en/docs/http/ngx_http_core_module.html#error_page) — подмена тела ответа при 502/504
- [ngx_http_log_module: log_format](https://nginx.org/en/docs/http/ngx_http_log_module.html#log_format) — `$request_time`, `$upstream_response_time`
- [Официальный образ nginx в Docker](https://hub.docker.com/_/nginx) — логи контейнера идут в stdout/stderr
- Стенд: `DevOpsNotes/Practice/nginx/` (nginx 1.31.7, `nginx:alpine`, Docker 29.10.0, compose 5.8.0)

## Воспроизведение

```bash
cd DevOpsNotes/Practice/nginx
docker compose up -d
curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:8080/api/     # 200

# 504 — upstream не отвечает на SYN
docker stop -t 1 nginx-lab-api
curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' http://localhost:8080/api/

# 502 — upstream поднялся, но порт ещё не слушает
docker start nginx-lab-api
curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' http://localhost:8080/api/
```

Фактический вывод 2026-11-20 (nginx 1.31.7, `proxy_connect_timeout 2s`):

| Состояние upstream | Код | Время ответа |
|---|---|---|
| контейнер остановлен | `504` | `2.003` с |
| контейнер только что запущен, порт не слушает | `502` | `0.0009` с |
| контейнер работает | `200` | — |

## Разбор

> [!note] Добавлено агентом
> Строки из `docker logs nginx-lab-web`, снятые на этом стенде:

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

### Ловушка официального образа

В `nginx:alpine` файлы логов — симлинки:

```text
/var/log/nginx/access.log -> /dev/stdout
/var/log/nginx/error.log  -> /dev/stderr
```

`docker exec nginx-lab-web tail /var/log/nginx/error.log` **зависает** (tail ждёт данных от `/dev/stdout`). Логи читаются через `docker logs nginx-lab-web`, а файл в контейнере — только если в конфиге переопределён `access_log`/`error_log` на реальный путь.

### TLS на этом же стенде

```bash
openssl verify -CAfile certs/lab.crt certs/lab.crt                    # OK
curl -sS -o /dev/null -w '%{http_code}\n' --cacert certs/lab.crt https://localhost:8443/   # 200
echo | openssl s_client -connect localhost:8443 -verify_hostname wrong.local                 # 62 (hostname mismatch)
```

`Verify return code: 18 (self-signed certificate)` — нормальный результат для self-signed без `-CAfile`/`--cacert`. `server_tokens off` убирает версию, но заголовок `server: nginx` остаётся.

## Вопросы

1. Клиент получает 504 за 2 секунды, бэкенд-контейнер в статусе `Up`. Где смотреть в первую очередь?
   **Ответ:**
2. Чем `proxy_connect_timeout` отличается от `proxy_read_timeout` по симптому в логах?
   **Ответ:**
3. Почему `docker exec ... tail /var/log/nginx/error.log` на официальном образе не даёт вывода?
   **Ответ:**

## Связи

- [[DevOps/Board|Board]] · [[DevOps/Notes/Tools/Jira|Jira]]
- Стенд: `DevOpsNotes/Practice/nginx/`

> [!check] Проверено
> - Дата: 2026-11-20
> - Окружение: Docker 29.10.0, Docker Compose 5.8.0, `nginx:alpine` = nginx/1.31.7, OpenSSL 4.1.0, хост Linux
> - Источники: nginx.org (proxy_connect_timeout, proxy_read_timeout, proxy_pass, error_page, log_format), docs Docker Hub для образа nginx
> - Проверенные команды: `docker compose up -d`, `nginx -t`, `curl` (200/200), `openssl req`/`x509`/`verify`/`s_client`, `docker stop`/`start`, `docker logs`, `ls -l /var/log/nginx`
> - Не проверено: поведение под нагрузкой и keepalive к upstream; 504 по `proxy_read_timeout` на медленном приложении (в лабе воспроизведён только connect-таймаут). Внешний фактчек `devops-verifier` не прогонялся — сессия отменена, проверка локальная (запуски + nginx.org).
