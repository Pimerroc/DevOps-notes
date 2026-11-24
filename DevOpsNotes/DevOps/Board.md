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
- В конце недели карточки из «Готово» исчезают (архив — Learning Log).

## Сегодня — 2026-11-23 (Пн, nginx-стенд: запуск и read-timeout)

- [ ] **MIN:** запустить свой стенд `Practice/nginx/`: заполнить `nginx/nginx.conf` (static + `proxy_pass` на бэк), поднять бэк из `app/`, `nginx -t` OK, `curl -I localhost:8080/` → 200 — `HELL-6`.
- [ ] **MAX:** продолжить на том же стенде — 504 по `proxy_read_timeout`: upstream sleep 5 s, `proxy_read_timeout 2s`, `time_total` ≈ 2 s, строка `upstream timed out (110) while reading response header`; дописать раздел в runbook — `HELL-9`.
- [ ] **Go-слот:** — (Go в «Заморозке»; секция не вскрыта).
- [x] **Лёгкий слот (15 мин):** повторение — карточка [[DevOps/Notes/Linux/Cgroups|Cgroups]] «Наследование лимитов» (просрочена с 2026-11-20, перенос с 2026-11-22): 3 вопроса без заметок, сверка по «Разбору».
- **Перенесено с 2026-11-22:** Weekly Review — на 2026-11-24; повтор cgroups — в лёгкий слот.

> [!note] Контекст — 2026-11-23
> - Понедельник, этап 1 Roadmap; Д5–Д8 — в «Заморозке», секцию не вскрываю: её темы в план не беру, вскрытие — отдельным решением.
> - Хвост нити nginx: стенд собран, но не запущен (`nginx.conf` пуст, бэк `app/` вне compose); runbook описывает старый удалённый стенд, 504 по read-timeout не воспроизведён.
> - План в Jira: `HELL-6` (Implementing) → DoD сегодня, `HELL-7`…`HELL-10` в Triage.

> [!note] План дня — черновик
> - 07:10–07:25 — чтение: nginx.org, `ngx_http_proxy_module` — `proxy_pass`, `proxy_connect_timeout`, `proxy_read_timeout`, `error_page` (15 мин, `devops-tutor`)
> - 07:25–08:35 — практика: стенд `Practice/nginx/` — конфиг, бэк, `nginx -t`, `curl` 200 (70 мин, `devops`)
> - 08:35–09:35 — практика: 504 по `proxy_read_timeout` + раздел в runbook (60 мин, `devops`)
> - 09:35–09:50 — повтор: cgroups «Наследование лимитов» — 3 вопроса (15 мин, `devops-tutor`)
> - 21:00 — закрытие: отчёт
> Live-слот не ставим: Go в «Заморозке»; после вскрытия — `/live go` (30 мин). Итого 2 ч 40 мин.
> Статус: черновик. Подтверди или поправь в сессии `run.sh open`.

> [!note] Итог дня — факт 2026-11-23
> - Лёгкий слот закрыт: повтор cgroups «Наследование лимитов» отмечен `[x]` (17:24), детали повтора не зафиксированы.
> - Склонированы примеры Docker Deep Dive (`github.com/nigelpoulton/ddd-book`) в `Practice/Docker_Paulton/ddd-book` — свой `.git`, в vault не коммитится.
> - MIN/MAX не выполнены: стенд не запущен, 504 по read-timeout не воспроизведён, runbook не менялся (mtime 2026-11-22).

> [!note] Итог дня — факт 2026-11-24
> - Доказательств нет: за день в vault не изменён ни один файл, коммитов нет; Board остался на 2026-11-23.
> - Перенос: стенд `Practice/nginx/` (`HELL-6`), 504 по `proxy_read_timeout` (`HELL-9`) и Weekly Review — на 2026-11-25.

## Заморозка (вскрытие пакетом 2026-11-23)

Заморозка ≠ провал: хвост уезжает за главной нитью и вскрывается всё разом, не по карточке.

> [!note] Снято 2026-11-18: разбор лабы DNS/TLS и повтор T1–T6 — закрываются сегодня, вне пакета. Остальное вскрывается 2026-11-23.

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
| 2026-11-20 | FULL | ☑   | nginx-стенд `Practice/nginx/` (static + reverse proxy, `/healthz`, 200 на `/` и `/api/`), TLS self-signed с SAN (verify OK, TLSv1.3/HTTP2, hostname mismatch 62, HSTS), 502/504 измерены (0.001 s RST против 2.003 s connect-timeout), runbook [[DevOps/Notes/Networks/nginx-reverse-proxy\|nginx: 502 и 504]]; Jira: эпик `KAN-4`, `KAN-6`/`KAN-7` → Done, `KAN-8` → In Progress (тикеты `KAN-4`…`KAN-8` удалены в UI 2026-11-22) | `HELL`: change-тикет не создаётся — `Change type` required без опций; 504 по `proxy_read_timeout` не воспроизведён; `KAN-5` не закрыт |
| 2026-11-21 | — | ☐ | Учебной работы в vault нет: файлов, изменённых за день, нет (кроме Board утром), коммитов за 2026-11-21 нет; стенд `Practice/nginx/` не запущен, runbook без секции 504 по read-timeout, nginx-план в Jira не начат | День без MIN: 504 по `proxy_read_timeout` не воспроизведён, фактчек runbook не прогнан, `HELL-6`…`HELL-10` — без движения |
| 2026-11-22 | FULL | ☐ | Сверка vault ↔ Jira ↔ стенд: `HELL-2`…`HELL-5` и `KAN-4`…`KAN-8` удалены в UI — ссылки на них убраны из заметок; runbook переписан на «схема опыта + снятые цифры», `[!check]` обновлён 2026-11-22 (источники nginx.org); `Notes/README` → `Networks/`; `vault-lint` 0/0 | MIN не выполнен (повтор cgroups), Weekly Review не создан, прогон `devops-verifier` не зафиксирован, 504 по read-timeout не воспроизведён |
| 2026-11-23 | SHORT | ☐ | Лёгкий слот закрыт: повтор cgroups «Наследование лимитов» (`[x]` в Board 17:24); склонированы примеры Docker Deep Dive (`github.com/nigelpoulton/ddd-book`) в `Practice/Docker_Paulton/ddd-book` — свой `.git`, в vault не коммитится | MIN/MAX не выполнены: стенд не запущен, 504 по read-timeout не воспроизведён, runbook не менялся; детали повтора и практика по книге не зафиксированы |
| 2026-11-24 | — | ☐ | Доказательств нет: за 2026-11-24 в vault не изменён ни один файл, коммитов нет; Board остался на 2026-11-23 | День без MIN: стенд `HELL-6`, 504 по `HELL-9` и Weekly Review — без движения |

## Связи

- [[DevOps/Roadmap|Roadmap]] · [[DevOps/Learning Log|Learning Log]] · [[DevOps/Review Queue|Review Queue]]
