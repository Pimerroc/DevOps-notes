---
type: moc
status: growing
topic: kanban
difficulty: 1
created: 2026-11-07
review_at:
verified: true
last_verified: 2026-11-07
tags: [devops, kanban]
---

# Board

> [!summary] Канбан недели. Утром automation ставит MIN/MAX в «Сегодня». Вечером — отчёт: галочки, строка в «Отчёты», строка в [[DevOps/Learning Log|Learning Log]]. Голова не хранилище — тут всё.

**Правила:**

- MIN первым. Сделан MIN — день засчитан, что бы ни было дальше.
- Карточка без движения 3 дня → режется на две или снимается.
- Учёба-день → тип SHORT, делаем только MIN.
- REST-день → только свободный слот (20–30 мин) + строка в Learning Log; MIN не ставится, переносов нет.
- В конце недели карточки из «Готово» исчезают (архив — Learning Log).

## Сегодня — 2026-12-03 (Чт)

> [!note] Добавлено агентом — 2026-12-03
> План пересобран от 10:00. `HELL-9` и `HELL-10` закрыты: 504-таймауты и keepalive. Go-слот снят по решению пользователя (`for` в Go синтаксически близок к C, отдельного урока не даёт). Остался повтор HTTP-статусов. Дальше — переход к production-like стенду, а не к одиночному nginx с игрушечным беком. `HELL-8` — Completed (02.12), отчёт закрыт.

- [x] **09:45–10:15 — MIN — devops:** `HELL-9` — connect timeout. Сделано 09:42–09:50: `location /api/blackhole { proxy_connect_timeout 2s; proxy_pass http://10.255.255.1/; }`; `curl --cacert … /api/blackhole` → `504 2.018 s`, лог `upstream timed out (110) while connecting to upstream`; рядом `/api/slow` → `504 2.026 s`, `while reading response header`; `/api/tanks` → `200`. Оба кода 504, причина разная.
- [x] **10:00–10:20 — MAX — devops:** `HELL-9` закрыт. Комментарий в Jira (`10004`): `while connecting` `2.018 s` vs `while reading` `2.026 s`; `location /api/blackhole` убран, `--force-recreate client`, `/api/tanks` → `200`. `HELL-9` → Completed (09:52).
- [x] **10:30–11:00 — лёгкий слот — devops-tutor:** *(перенос с 2026-12-02)* Review Queue, самый старый (`review_at` 2026-11-23): HTTP-статусы 504/502/503/301/308 — 5 вопросов, сверка с RFC 9110. Результат: 502/503/504 разобраны верно (RST → 502 мгновенно; DROP → 504 `while connecting`; read_timeout — пауза между чтениями, а не весь ответ; 503 от приложения виден по пустому error.log и `Retry-After`). Провал — 301/308: POST→GET, потеря тела, heuristically cacheable, замена на 308. `review_at` → 2026-12-06.
- [x] **11:10–12:40 — MAX — devops:** `HELL-10` закрыт. `ab -n 500 -c 50 -k` на `/api/tanks`: `keepalive 0` → RPS 2885, `TIME-WAIT` 501 на client, `ESTAB` 1; default `keepalive 32` → RPS 2683, `TIME-WAIT` 0, `ESTAB` 38, `urt` 0.012–0.013 s. `TIME_WAIT` — на client (nginx инициирует закрытие), на backend пассивное закрытие. Проверка — `netshoot` в netns client. Комментарий в Jira (`10005`), `HELL-10` → Completed (12:01).
- [x] **21:00 — закрытие — devops:** строка в [[DevOps/Learning Log|Learning Log]] + галочки в «Сегодня». *(вечерний ритуал 2026-12-03)*

**Отложено, не отменено** (обновлено 2026-12-03):
- нет.

> [!note] Контекст — 2026-12-03
> - `HELL-9` закрыт: read timeout (2.026 s, `while reading`) и connect timeout (2.018 s, `while connecting`); конфиг очищен, `/api/tanks` 200.
> - `HELL-10`: nginx 1.30.7 — keepalive к upstream включён по умолчанию (`keepalive 32 local`), `proxy_http_version` 1.1 по умолчанию, `Connection` очищается; `proxy_http_version`/`Connection ""` нужны только до 1.29.7. Эксперимент — `keepalive 0` vs дефолт.
> - `HELL-10` — Completed (03.12); nginx-серия `HELL-6`…`HELL-10` закрыта.
> - Направление дальше: production-like стенд — LBR (nginx/HAProxy) + пул бекендов + health checks + Prometheus/Grafana/Loki + k6 + chaos (stop backend, latency, DNS). Текущий стенд — учебный минимум, не «сложная система».
> - `HELL-8` — Completed (02.12); `HELL-9` — Completed (03.12); `HELL-10` — Completed (03.12).
> - `HELL-11` заведён (12:09, `Due date` 2026-12-04): nginx как LBR — пул 2–3 бекендов, пассивные health checks (`max_fails`/`fail_timeout`), `proxy_next_upstream`, keepalive, таймауты. DoD — 0 5xx при остановке одного бекенда. Observability — вне scope, этап 7.
> - Review Queue: 13 просроченных, самый старый 2026-11-23 — в лёгком слоте.

Открыто: 0, закрыто: 5, MIN-строк: 1

## Заморозка (вскрытие пакетом 2026-11-23)

Заморозка ≠ провал: хвост уезжает за главной нитью и вскрывается всё разом, не по карточке.

> [!note] Снято 2026-11-18: разбор лабы DNS/TLS и повтор T1–T6 — закрываются сегодня, вне пакета. Остальное вскрывается 2026-11-23.

> [!note] Добавлено агентом — 2026-11-26
> Секция не вскрыта 23.11. Пункт «Д5–Д8 этапа 1» переехал в «Парковку» Roadmap: возврат по триггеру (OOM при memory limit, unit в этапе 3, LVM перед этапом 4, runbook после tcpdump), а не по дате. Остальные пункты остаются как есть.

- [x] Фактчек `Cgroups.md` + блок `[!check]` + заполнение «Как работает» (закрыто 2026-11-19)
- [ ] Повтор Diagnostics 2026-11-06 (интервал сброшен на 2026-11-23 — догонять не нужно)
- [ ] Д5–Д8 этапа 1: OOM+journald, разбор compose-override с `mem_limit`, Type=notify, LVM-лаба, runbook «Диагностика зависшего сервиса»
- [ ] SadServers — первый сценарий (уместнее после этапа 2 — сеть)
- [ ] io.max (15 мин): unit `cgio` с `IOReadIOPSMax`/`IOWriteIOPSMax` на `/dev/sda`; отказ ядра на устройстве — тоже результат
- [ ] Go: `flow.go`, фаза 2 (Learn Go with Tests), goroutines/channels — Basics не дедлайн

## Очередь — Этап 1 (Linux internals: практика)

- [x] Д2: netns-лаба выполнена (`ip netns add` + veth-пара, сквозной пинг), cleanup полный; заметка [[DevOps/Notes/Linux/Network namespace]] финализирована
- [x] Д3: 5 открытых вопросов по namespaces; заметка → evergreen (2026-11-10)
- [x] Д4: cgroups v2 — cgtest/cghigh/cgoom (2026-11-14); io.max → «Заморозка»
- Д5–Д8 → «Заморозка» до 2026-11-23
- В: SadServers → «Заморозка» (после этапа 2)

## Очередь — Сети (Таненбаум)

- [x] Квиз 7–8 закрыт на уровне книги (2026-11-18); глубинные темы — anycast/BGP, ECS, ALG/FTP, `CertificateVerify`, QUIC loss — вынесены отдельным треком «статья → вопросы».
- [x] Практика: P4 пересдан 2026-11-18 (`x509 -text`, `verify -show_chain`, `pathlen:0`, hostname mismatch), «Что сломалось» заполнено, лаба `verified: true`.

## Очередь — Поток В (bash/логи)

- Pipeline drill #1 → «Заморозка» (без движения с 2026-11-10)

## Очередь — Go (поток Д)

- [ ] Фаза 1: Tour of Go — основы *(частично: 5 файлов Basics; `flow.go` в «Заморозке»)*
- [ ] Фаза 1: Go by Example — goroutines/channels → «Заморозка» до 2026-11-23
- [ ] Фаза 2: Learn Go with Tests — старт → «Заморозка»
- [ ] Фаза 3: порт `analyze.py` на Go — CLI с тестами → «Заморозка»

## Готово (неделя)

- [x] План этапов + канбан (2026-11-07)
- [x] `HELL-7` — TLS на стенде: self-signed с SAN, редирект 80→443, hostname mismatch (2026-12-01)
- [x] `HELL-8` — 502/504: RST (`111`) и `timed out (110)` с таймингами; комментарий в Jira, статус Completed (2026-12-02)
- [x] `HELL-9` — 504: `while connecting` vs `while reading`, оба ≈2 s; комментарий в Jira, Completed (2026-12-03)
- [x] `HELL-10` — нагрузка/keepalive: `keepalive 0` → 501 `TIME_WAIT`, default 32 → 0 `TIME_WAIT` / 38 `ESTAB`; Completed (2026-12-03)
- [x] `HELL-8` замеры: 504 `2.021 s` (`upstream timed out (110)`), 502 `0.0167 s` (`connect() failed (111)` через закрытый порт `backend:8081`); стенд возвращён на `8080`, `/api/tanks` → 200

## Отчёты недели

| Дата       | Тип  | MIN | Что сделано                                                                                                                                                                                                                                                                                       | Пробел                                                                                                                |
| ---------- | ---- | --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| 2026-11-07 | FULL | ☑   | план этапов зафиксирован, канбан заведён                                                                                                                                                                                                                                                              | —                                                                                                                     |
| 2026-11-07 | FULL | ☑   | namespaces-лаба (lsns, unshare, nsenter), черновик Namespaces.md, Таненбаум гл. 8                                                                                                                                                                                                                 | Go-слот                                                                                                               |
| 2026-11-08 | FULL | ☑   | *вечер, после ритуала:* netns-лаба (ip netns + veth, сквозной пинг, cleanup ✓); квиз Q1–Q4 (Q2 неверно: адрес не переезжает с интерфейсом; Q3 с ошибкой: veth-пара удаляется целиком — исправлено 2026-11-09); первый фактчек заметок пройден; наблюдение: firefox contentproc в отдельных net ns | Go-слот; mnt/uts/ipc + Namespaces.md → evergreen (в Д3)                                                               |
| 2026-11-09 | FULL | ☐   | namespaces Д3: лабы mnt/uts/user/ipc (tmpfs, hostname, `ipcs`/`ipcmk`, `uid_map`) + черновик Q1–Q5 в `Namespaces.md`; Go: 3 файла в `DevOpsNotes/Practice/Go_lang/basic/`; создан `Practice/DevOps/drills/pipelines.md` (10 задач); обновлены Skills Matrix и Roadmap                             | Q1/Q2/Q4 не сверены с man (`verified: false`), evergreen не закрыт; Go Basics не завершён; лёгкий слот не подтверждён |
| 2026-11-10 | FULL | ☑   | Д3 закрыт: `Namespaces.md` → `status: evergreen` (`verified: true`, last_verified 2026-11-09), карточка фактчека в Review Queue → `done`, Д3 в Board `[x]`; Board переписан под закрытие хвостов (сети, В, Д, HTTP-статусы), cgroups перенесён на 2026-11-11                                                                                                         | квиз 7–8, drill #1, `flow.go`, HTTP-статусы не начаты — доказательств нет; cgroups не сделан                   |
| 2026-11-11 | FULL | ☐   | Квиз Таненбаум 7–8: теория T1–T6 + добор сдана, разбор и эталоны — в `DevOpsNotes/Networks/Таненбаум/Квиз 7–8.md`; проверены реальные `dig +trace` и `dig +dnssec`: resolver 192.168.0.1 не валидирует DNSSEC, 1.1.1.1/8.8.8.8/9.9.9.9 валидируют; Go: `imports.go`, `exported-names.go`, `functions.go`, `multiple-results.go`, `named-results.go`, `.golangci.yml` | cgroups v2 (MIN и MAX) не сделан — лабы и `cgroups v2.md` нет; `flow.go` (flow control) не сделан; pipeline drill #1 и лёгкий слот не сделаны |
| 2026-11-12 | FULL | ☐   | Практика квиза 7–8 P1–P5 выполнена: `dig +trace` (делегирование), `dig +dnssec` (+ `dnssec-failed.org`, `+cd`), `curl -vI`, `openssl s_client`/`x509`, `ss`; выводы 3–6 предложений и разборы — в лабе `DevOpsNotes/Practice/networks/2026-11-11-dns-tls-ss.md`; в «Самое важное» добавлены ссылки Cloudflare по DNSSEC/anycast | cgroups v2 (MIN и MAX) не сделан — лабы и `cgroups v2.md` нет; `flow.go` не сделан; лёгкий слот и drill #1 не сделаны; лаба `status: seed`, `verified: false`, frontmatter повреждён; файлы вне разрешённых путей — не в git |
| 2026-11-13 | SHORT | ☐   | Разбор практики P1–P5: 5 контрольных ответов проверены (2.2/5) — P5 почти зачёт, P1/P2/P3 половина, P4 пересдать; в лабе исправлен `review_at`, добавлены выводы P1 (`dig +trace +comments edu.vsu.ru`) | повтор T1–T6 не подтверждён; `flow.go`, drill #1 и «Что сломалось» в лабе не сделаны |
| 2026-11-14 | FULL | ☑   | cgroups v2 MIN: unit `cgtest` (`memory.max=52428800`, `cpu.max=20000 100000`, путь `/sys/fs/cgroup/system.slice/cgtest.service`), `cghigh` (`MemoryHigh=30M`), `cgoom` (OOM kill, `Failed with result 'oom-kill'`); создана заметка `Cgroups.md` (`status: seed`) | `io.max` не проверен; в `Cgroups.md` пусты «Как работает», «Ошибки», «Проверка себя» и блок `[!check]`; `flow.go`, drill #1, повтор T1–T6 и лёгкий слот не сделаны |
| 2026-11-17 | SHORT | ☐   | `Cgroups.md` — заполнен раздел «Как работает» (юниты service/scope/slice, контроллеры cgroups v1/v2, `/proc/self/cgroup`, `systemd-cgtop`), исправлен frontmatter (`topic: linux-cgroups`, `created: 2026-11-14`, `tags`) | `Cgroups.md` — 6 lint warnings (пустой `review_at`, `[!check]`) |
| 2026-11-18 | FULL | ☑   | Квиз 7–8 закрыт на уровне книги (T1–T6 без полного повтора; глубинные темы — в отдельный трек «статья → вопросы»); P4 пересдан: `x509 -text` по цепочке, `verify -show_chain` (anchor — `depth=2`), `pathlen:0`, hostname mismatch `error 62`; лаба DNS/TLS и квиз `verified: true`, поток А Roadmap закрыт | `devops-verifier` не прогнан (квота провайдера) — фактчек сделан локально `devops`; формулировка «cert3.pem — anchor» в лабе исправлена |
| 2026-11-19 | FULL | ☑   | `io.max`: `cgio-b` без лимита — 0.0767 s (342 MB/s) против `cgio2` с `IOWriteIOPSMax=/dev/sda 50` — 7.88 s (3.3 MB/s); `io.max` → `8:0 … wiops=50`, `io.stat` → `wios=5 wbytes=327680`; `dsync` при том же лимите — 43.18 s; `Cgroups.md`: «Ошибки и подводные камни», «Разбор» (10 поправок), «Источники», 5 вопросов «Проверка себя»; лаба DNS/TLS перенесена в vault (`Notes/Networks/DNS-TLS-ss.md`), ссылки в квизе и Review Queue обновлены | MAX не закрыт: нет ответов на «Проверка себя», пустые `[!check]`, `review_at`, `status: seed`/`verified: false` |
| 2026-11-20 | FULL | ☑   | nginx-стенд `Practice/nginx/` (static + reverse proxy, `/healthz`, 200 на `/` и `/api/`), TLS self-signed с SAN (verify OK, TLSv1.3/HTTP2, hostname mismatch 62, HSTS), 502/504 измерены (0.001 s RST против 2.003 s connect-timeout), runbook `nginx: 502 и 504`; Jira: эпик `KAN-4`, `KAN-6`/`KAN-7` → Done, `KAN-8` → In Progress (тикеты `KAN-4`…`KAN-8` удалены в UI 2026-11-22) | `HELL`: change-тикет не создаётся — `Change type` required без опций; 504 по `proxy_read_timeout` не воспроизведён; `KAN-5` не закрыт |
| 2026-11-21 | — | ☐ | Учебной работы в vault нет: файлов, изменённых за день, нет (кроме Board утром), коммитов за 2026-11-21 нет; стенд `Practice/nginx/` не запущен, runbook без секции 504 по read-timeout, nginx-план в Jira не начат | День без MIN: 504 по `proxy_read_timeout` не воспроизведён, фактчек runbook не прогнан, `HELL-6`…`HELL-10` — без движения |
| 2026-11-22 | FULL | ☐ | Сверка vault ↔ Jira ↔ стенд: `HELL-2`…`HELL-5` и `KAN-4`…`KAN-8` удалены в UI — ссылки на них убраны из заметок; runbook переписан на «схема опыта + снятые цифры», `[!check]` обновлён 2026-11-22 (источники nginx.org); `Notes/README` → `Networks/`; `vault-lint` 0/0 | MIN не выполнен (повтор cgroups), Weekly Review не создан, прогон `devops-verifier` не зафиксирован, 504 по read-timeout не воспроизведён |
| 2026-11-23 | SHORT | ☐ | Лёгкий слот закрыт: повтор cgroups «Наследование лимитов» (`[x]` в Board 17:24); склонированы примеры Docker Deep Dive (`github.com/nigelpoulton/ddd-book`) в `Practice/Docker_Paulton/ddd-book` — свой `.git`, в vault не коммитится | MIN/MAX не выполнены: стенд не запущен, 504 по read-timeout не воспроизведён, runbook не менялся; детали повтора и практика по книге не зафиксированы |
| 2026-11-24 | — | ☐ | Доказательств нет: за 2026-11-24 в vault не изменён ни один файл, коммитов нет; Board остался на 2026-11-23 | День без MIN: стенд `HELL-6`, 504 по `HELL-9` и Weekly Review — без движения |
| 2026-11-25 | SHORT | ☐ | Бэк nginx-стенда вынесен в отдельный модуль `Practice/nginx/app/backend/`: свой `go.mod`/`go.sum` (`module app`), `server/main.go` (код идентичен старому `app/main.go` — перенос, не правка), multi-stage `Dockerfile` (`golang:latest` → `scratch`); старые `app/main.go`, `go.mod`, `go.sum` удалены | MIN не выполнен: `nginx/nginx.conf` — 0 байт, стенд не запущен (`curl localhost:8080` → connection refused); MAX не закрыт: бэк не в compose, `Run("localhost:80")` не исправлен, `location /api/` нет, образ не собирался; лёгкий слот (HTTP-статусы) без доказательств |
| 2026-11-26 | FULL | ☑ | Восстановлено задним числом (вечерний ритуал упал). Личные данные убраны из публикуемых файлов: hostname и имя сайта заменены плейсхолдерами, расписание занятий выведено из git; Roadmap: этап 1 → «Парковка», этап 2 «Сеть» детализирован, добавлено правило «свободный слот с регистрацией»; Jira: напоминания сведены к одному правилу с одним запуском в сутки; Сб/Вс — только KodeKloud | День не попал в журнал и отчёты вовремя; правило в Jira не создано; `Due date` у `HELL-6`…`HELL-10` пуст |
| 2026-11-27 | REST | ☐ | Внесено задним числом (вечерний прогон 2026-11-29). Учебной работы нет: день вне учебного контура, детали — в Learning Log | `HELL-6` шаг 1 не начат; 504 по `proxy_read_timeout` (`HELL-9`) не воспроизведён |
| 2026-11-28 | REST | ☐ | Учебной работы нет: суббота — выходной; KodeKloud и свободный слот Poulton (гл. 9, PDF стр. 124) доказательств не имеют | `HELL-6` шаг 1 не начат; повтор [[DevOps/Diagnostics/2026-11-06]] и Weekly Review — на Пн 2026-11-30 |
| 2026-11-29 | REST | ☐ | REST-день: учебной работы нет; опциональный свободный слот Poulton (гл. 9 «Multi-container apps with Compose») и `ai-compose/` без доказательств; день закрыт вечерним ритуалом, опциональные пункты остаются открытыми; вечерняя строка в Learning Log добавлена | свободный слот без подтверждения; MIN не ставится, переносов нет |
| 2026-11-30 | consolidation | ☑   | `HELL-6` шаги 1–5: `Practice/nginx/compose.yaml`, `Practice/nginx/nginx/nginx.conf`, `Practice/nginx/app/backend/Dockerfile`, `Practice/nginx/src/index.html`; `docker compose config`/`nginx -t` OK; `curl -I localhost:8080/` → 200; `curl localhost:8080/api/tanks` → 200 JSON; Jira `HELL-6` → Completed (transition 9028); повторение 4 [[DevOps/Diagnostics/2026-11-06]] + `nginx 502/504`; [[DevOps/Weekly Review 2026-11-30|Weekly Review — 2026-11-30]] | `HELL-9` 504 по `proxy_read_timeout` не воспроизведён; `HELL-7`…`HELL-10` — Triage; фактчек-долги `Weekly Review` не закрыты здесь; `Fact Check Queue` пуста; `Review Queue` сдвигается по повторённым карточкам |
| 2026-12-01 | FULL | ☑ | `HELL-7` TLS на стенде `Practice/nginx/`: self-signed `Di.crt` с SAN `DNS:localhost,DNS:DI,IP:127.0.0.1`, `openssl verify -CAfile … -verify_hostname localhost` → OK; `nginx.conf` — `listen 443 ssl` + `return 301 https://$host:8443$request_uri`, `compose.yaml` — `8443:443` + монтирование `./dimok_certs`; `nginx -t` OK; `curl --cacert` → 200 (localhost и 127.0.0.1), `s_client -verify_hostname localhost` → 0 (ok), mismatch `wrong.local` → 62; Jira `HELL-7` → Completed по журналу (transition 9028 API не подтверждён) | Go-слот `for.go` не сделан (не переносить); утренние слоты 05:20–08:30 не выполнены; лёгкий слот снят — 13 повторов просрочены; 504 `proxy_read_timeout` (`HELL-9`) не воспроизведён; runbook `nginx 502/504` удалён без переноса; `dimok.key` в `Practice/nginx/dimok_certs/` не в `.gitignore` — приватный ключ в области коммита |
| 2026-12-02 | FULL | ☑ | `HELL-8` 502/504 на стенде `Practice/nginx/`: 504 `2.021 s` (`upstream timed out (110) while reading response header`, upstream `172.18.0.2:8080`), 502 `0.0167 s` (`connect() failed (111)`) через `server backend:8081 resolve` при живом бэке с закрытым портом; `113 No route to host` — при остановленном бэке (IP исчез); `error.log` в контейнере — симлинк на `/dev/stderr` (`docker compose logs client`); bind-mount одного файла + rename = старый inode, лечится `--force-recreate`; `/slow` в `main.go` и `proxy_read_timeout 2s` закоммичены (`6c072d1d`); `HELL-8` → Completed, комментарий с замерами | не сделаны Go `for.go` и лёгкий слот (HTTP-статусы висят с 2026-11-23); runbook `nginx 502/504` не пересоздан; fake-ip (`198.18.0.31`) при `resolve` и отсутствии ответа Docker DNS — причина не доказана |
| 2026-12-03 | FULL | ☑ | `HELL-9` закрыт: connect timeout `504 2.018 s` (`while connecting to upstream`, `10.255.255.1`), read timeout `504 2.026 s` (`while reading response header`, `/api/slow`); `/api/tanks` → 200, конфиг очищен, комментарий в Jira (`10004`), Completed. `HELL-10` закрыт: `ab -n 500 -c 50 -k` на `/api/tanks` — `keepalive 0` → RPS 2885, `TIME_WAIT` 501 на client, `ESTAB` 1; default `keepalive 32` → RPS 2683, `TIME_WAIT` 0, `ESTAB` 38; проверка в netns client (`netshoot`), комментарий в Jira (`10005`), Completed. Повтор HTTP-статусов (devops-tutor): 502/503/504 уверенно, провал 301/308 (POST→GET, потеря тела, кэшируемость) — `review_at` → 2026-12-06. `HELL-11` заведён (`Due date` 2026-12-04, LBR). | Go-слот снят по решению пользователя; runbook `nginx 502/504` не пересоздан; 13 просроченных карточек Review Queue; фактчек-долги не закрыты |

## Связи

- [[DevOps/Roadmap|Roadmap]] · [[DevOps/Learning Log|Learning Log]] · [[DevOps/Review Queue|Review Queue]]
