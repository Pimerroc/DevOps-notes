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

## Сегодня — 2026-11-19 (FULL, Cgroups снят с заморозки)

- [x] **MIN:** `io.max` — `cgio-b` без лимита: 0.0767 s (342 MB/s) против `cgio2` с `IOWriteIOPSMax=/dev/sda 50`: 7.88 s (3.3 MB/s); `io.max` → `8:0 rbps=max wbps=max riops=max wiops=50`, `io.stat` → `wios=5 wbytes=327680`; `dsync` при том же лимите — 43.18 s. Доказательства — «Практика» в [[DevOps/Notes/Linux/Cgroups|Cgroups]].
- [x] **MAX:** `Cgroups.md` → `verified: true`: «Ошибки» и «Как работает» закрыты поправками в «Разборе»; ответы на 5 вопросов проверены (1 неверно, 4 частично), `[!check]` заполнен, `review_at: 2026-12-10`, `status: growing`.
- [ ] **Лёгкий слот:** — (Review Queue: ближайшие карточки 2026-11-23).
- Go-слот и этап 1 (Д5–Д8) — в заморозке до 2026-11-23.

> [!note] Контекст дня — 2026-11-19
> - Поток А закрыт 2026-11-18. Cgroups снят с заморозки по решению пользователя: единственный артефакт с долгом — пустые «Ошибки», «Проверка себя», `[!check]`, `review_at` и непроверенный `io.max`.
> - Остальная заморозка без изменений: Diagnostics, Д5–Д8, SadServers, drill #1, Go.
> - Утренний черновик про трек «Сеть в эксплуатации» отложен: карточка снова на 2026-11-25.

> [!note] План дня — факт 2026-11-19
> - 10 мин — повтор: P4 без заметок — `s_client -showcerts` → `verify -show_chain` на другом хосте (`devops`) — сделано
> - 20 мин — чтение: статья Meta «IO Controller» (cgroup2): `io.max`, `io.stat`, `io.latency`, work-conserving; плюс раздел «With systemd» в Arch Wiki про `systemd-run` и `MemoryMax` — прочитано пользователем 2026-11-19
> - 60 мин — лаба `cgio`: лимит на `/dev/sda`, `io.max`/`io.stat` во время прогона, сравнение с прогоном без лимита (пользователь, сверка `devops`)
> - 20 мин — «Ошибки и подводные камни»: 5–7 пунктов из своих лаб, своими словами (пользователь)
> - 15 мин — «Проверка себя»: 5 открытых вопросов только по пройденному (`devops-tutor`)
> - 15 мин — `[!check]`, frontmatter, финализация (`devops`; фактчек `devops-verifier`)
> - 10 мин — Board, Review Queue, Skills Matrix (`devops`)
> Live-слот не ставим: поток Д в заморозке. Итого ~2 ч 30 мин.
> Статус: факт — MIN и MAX закрыты; `Cgroups.md` финализирован 2026-11-19 (`verified: true`, `review_at: 2026-12-10`).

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

## Связи

- [[DevOps/Roadmap|Roadmap]] · [[DevOps/Learning Log|Learning Log]] · [[DevOps/Review Queue|Review Queue]]
