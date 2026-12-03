---
type: moc
status: growing
topic: roadmap
difficulty: 1
created: 2026-11-06
review_at: 2026-12-03
verified: true
last_verified: 2026-11-26
tags: [devops, roadmap]
---

# DevOps Roadmap

> [!summary] Этапный план практики поверх имеющейся теории. Порядок этапов фиксирован, темп свободный. Этап закрыт выходным критерием (артефакт + проверка), а не временем. Дневные цели — минимум/максимум, не часы.

> [!info] Диагностика 2026-11-06: **20/30 (67%)**. Сильные — IaC/CI-CD и сети (теория); приоритет — Linux internals, containers, Kubernetes, security. Git пропущен (learngitbranching + практика).

> [!note] Добавлено агентом — позиция на 2026-11-26 (ревизия плана)
> **Где я сейчас.** Текущий этап — **2 «Сеть»**. Этап 1 пройден на 4/8 (Д1–Д4, 10–14.11); Д5–Д8 (OOM, `Type=notify`, LVM, runbook диагностики) запаркованы — см. ниже.
> **Почему так, а не иначе.** Последняя неделя ушла на nginx-стенд своими руками (`HELL-6`…`HELL-10`). Это содержание этапа 2, а не этапа 1. Правится не факт, а план: он подтягивается к тому, что реально делается.
> **Живой поток один.** Основной этап + два фоновых: Go 15–20 мин и повторение из [[DevOps/Review Queue|Review Queue]]. Новый поток не открывается, пока этап не закрыт по DoD.
> **Бюджет дня:** 2–3 ч в день с парами, 5–6 ч в понедельник и в свободные утра. «7 часов в день» — не норма, а верхняя граница для понедельника. Точные окна считаются по личному расписанию, которое лежит вне репозитория.
> **Причина прошлой хаотичности.** Три вещи: этап 1 был расписан по дням, этапы 2–8 — одной строкой; работа шла на неделю вперёд плана; пять потоков делили 2–3 свободных часа.

## Как работать с планом

**Потоки** (параллельные, у каждого своя дорожка в [[DevOps/Board|Board]]):

| Поток | Что это | Слоты |
|---|---|---|
| А — книга | Таненбаум: книга прочитана; квиз по гл. 7–8 (теория + практика) | 1 слот на квиз, затем закрыт |
| Б — этапы | Основной трек практики, порядок ниже | 2 слота/день |
| В — реальные задачи | SadServers / KodeKloud Engineer, bash/awk на задачах | 2–3 слота/нед |
| Г — тренды и сертификаты | platform engineering, AIOps, SPE; Terraform Associate, KCNA | 1 слот/нед |
| Д — Go | Фазы 1–4, см. ниже | 1 слот/день |

> [!note] Добавлено агентом — что с потоками после ревизии 2026-11-26
> | Поток | Статус | Решение |
> |---|---|---|
> | А — книга | закрыт 2026-11-18 | остаётся как история; слот не занимает |
> | Б — этапы | живой, единственный основной | текущий — этап 2 |
> | В — реальные задачи | вплетён в Б | утренний KodeKloud идёт по теме текущего этапа; отдельной дорожки нет |
> | Г — тренды и сертификаты | понедельник, по остатку сил | 30 мин consolidation, а не слот |
> | Д — Go | фоновый | 15–20 мин после MIN; этап не блокирует |
>
> В [[DevOps/Board|Board]] — одна дорожка «Сегодня». Отдельные очереди по потокам больше не ведутся: статусы и дедлайны живут в Jira, учебная бухгалтерия — в vault.

**Типы дня** (определяется утром):

- **FULL** — свободный день: MIN + MAX.
- **SHORT** — учёба/жизнь забрала день: только MIN. Это нормальный день, не провал.
- **REST** — день отдыха: только свободный слот (20–30 мин) и вечерняя регистрация в журнале. MIN не обязателен, переносов нет, день не считается провалом. Выходные (Сб, Вс) для vault — всегда REST.

**Правила:**

1. **Минимум первым.** MIN делается до всего остального; сделан MIN — день засчитан.
2. Порядок этапов жёсткий, внутри этапа темы можно менять местами.
3. Тема знакома → теория сжимается в повторение, сразу лаба. Пробел всплыл → карточка в [[DevOps/Review Queue|Review Queue]], без прыжков.
4. Сравнение с решениями (SadServers/KodeKloud) — не на идентичность, а на работоспособность и понимание расхождения.
5. Уровень в [[DevOps/Skills Matrix|Skills Matrix]] растёт только от артефакта.
6. **Свободный слот — можно, но с регистрацией.** Один слот в день можно потратить не на MIN/MAX, а на то, что хочется, если это по теме текущего этапа или по книге, которая к нему ведёт. Условие одно: вечером строка в [[DevOps/Learning Log|Learning Log]] — что делал, чем это связано с этапом, что осталось. Не зарегистрировал — считай, слота не было.

> [!note] Добавлено агентом — 2026-11-26
> Свобода не запрещена, но обязана оставлять след. Признак дрейфа — не «выбрал не то», а «два дня подряд свободный слот уходит мимо темы и в заметках этого нет». Тогда тема переезжает в «Парковку», а день возвращается к MIN.

## Структура дня (без часов — последовательность)

Учтено: тренировка 60–90+ мин каждое утро; учёба в плавающие дни; сон нестабильный, энергия растёт к вечеру.

1. **После тренировки — лёгкий слот** (поток А или повторение): не требует холодной головы.
2. **День/вечер — тяжёлые слоты** (поток Б этап, поток Д Go): на пик энергии.
3. **Вечер — ритуал отчёта** (5 минут): [[DevOps/Board|Board]] + строка в [[DevOps/Learning Log|Learning Log]].
4. Учёба-день → SHORT: слоты 1–2 исчезают, MIN остаётся.

Понедельник — consolidation: повторение, фактчек, [[Templates/Weekly Review|Weekly Review]], без новой теории.

> [!note] Добавлено агентом — 2026-11-26
> Суббота и воскресенье — не учебные дни vault: только KodeKloud утром, этап и Go-слот не ставятся. Consolidation переехал на **понедельник** (день без пар): повторение, фактчек, Weekly Review. Окна под MIN/MAX — по личному расписанию вне репозитория.

## Поток А — книга (до закрытия)

> [!note] Добавлено агентом — статус на 2026-11-18
> Пункты 1–2 фактически закрыты: конспекты [[Networks/Таненбаум/Глава 7/Глава 7|Глава 7]] и [[Networks/Таненбаум/Глава 8/Глава 8|Глава 8]] есть, оба `verified: true`; квиз [[Networks/Таненбаум/Квиз 7–8|Квиз 7–8]] закрыт на уровне книги, практика P1–P5 выполнена в лабе [[DNS-TLS-ss|2026-11-11 DNS/TLS/ss]] (`verified: true`, 2026-11-18). Глубинные темы (anycast/BGP, ECS, ALG/FTP, `CertificateVerify`, QUIC loss) в зачёт книги не входят и вынесены в отдельный трек «статья → вопросы» — карточка в [[DevOps/Review Queue|Review Queue]] на 2026-11-25. Поток А закрыт, слот переходит потоку Д.

1. Заметка по главе 7 (прикладной уровень: DNS, HTTP, email, CDN) — 5 тезисов + схема. Пропущена при чтении.
2. Дочитать главу 8 (осталось ~50 стр. до стр. 959) → заметка: криптография, подписи, сертификаты/PKI, TLS. Станет базой этапа 7.
3. После закрытия — слот переходит потоку Д. Фоновое чтение: How Linux Works выборочно; TLPI — только справочник.

## Поток Б — этапы

| Этап | Тема                                                                    | Артефакт                                                       | Выходной критерий (DoD)                                                                                                                               |                                                                 |
| ---- | ----------------------------------------------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| 1    | **Linux internals — практика**: namespaces, cgroups v2, systemd, LVM    | Runbook «Диагностика зависшего сервиса»                        | 4 лабы выполнены, заметки Namespaces/cgroups, 10 открытых вопросов по man7/docs                                                                       |                                                                 |
| 2    | **Сеть — из теории в руки**: netns, veth, NAT, tcpdump, DNS, TLS, nginx | Схема стенда + runbook «Недоступен сервис — проверка по слоям» | netns-лаба сквозная, tcpdump-выводы разобраны, nginx+TLS стенд, quiz HTTP-статусы                                                                     |                                                                 |
| 3    | **Containers — Docker всерьёз**: слои/кэш, PID 1, volumes, compose      | Минимальный образ + Compose-стенд nginx+app+db                 | кэш-эксперименты задокументированы, PID 1/зомби разбор, аудит Dockerfile'ов digradation                                                               |                                                                 |
| 4    | **IaC — Terraform + Ansible**                                           | Стенд разворачивается кодом                                    | `terraform validate/plan`, `ansible-playbook --syntax-check --check` зелёные, роль «первичная настройка сервера»                                      |                                                                 |
| 5    | **CI/CD — усиление digradation**                                        | CD до compose-стенда                                           | скан (trivy), кэш, артефакты, секреты, деплой по мержу на 8 существующих workflows                                                                    |                                                                 |
| 6    | **Kubernetes — kind/k3s**                                               | Helm-чарт digradation в кластере                               | Service/Secret/RBAC/probes/NetworkPolicy лабы, 3 break/fix-разбора. **Старт досрочно: 2026-11-15–16** — реальное подключение digradation к Kubernetes | (см. [[DevOps/Board]]); артефакты выходных засчитываются в этап |
| 7    | **Observability + Security**                                            | Дашборд + алерты на свой стенд                                 | алерт срабатывает на сломанный сервис, security-чеклист стенда, least privilege                                                                       |                                                                 |
| 8    | **Capstone**                                                            | Полный стенд + портфолио                                       | Terraform→Ansible→CI/CD→K8s→obs end-to-end, 2–3 разбора инцидентов, mock-интервью                                                                     |                                                                 |

Ставить kubectl/terraform/trivy/dive — в начале соответствующего этапа. Ставка инструментов этапа 1 (на хосте отсутствуют): `stress-ng`, `strace`, `lvm2` — в день 1. Ansible уже есть в `Practice/.venv` (pip), системного нет.

> [!note] Добавлено агентом — статус этапов на 2026-11-26
> | Этап | Статус | Что осталось до DoD |
> |---|---|---|
> | 1 Linux internals | 4/8, хвост запаркован | runbook диагностики вернётся после этапа 2, когда будет чем диагностировать |
> | 2 Сеть | **текущий**, старт 2026-11-26 | nginx-стенд (`HELL-6`…`HELL-10`), tcpdump, DNS, квиз HTTP-статусы, runbook «Недоступен сервис» |
> | 3 Containers | **начат досрочно** 2026-11-23 | книга Poulton «Docker Deep Dive»: примеры склонированы в `Practice/Docker_Paulton/ddd-book`, практика не начата; до DoD — compose-стенд, слои/кэш, PID 1, аудит Dockerfile'ов |
> | 4–8 | не начаты | детализация — в день старта, не раньше |
>
> Детальный план этапа 2 лежит ниже — он и есть «раскладка в день старта» по правилу детализации.

**Правило детализации:** этап, на который заходим, раскладывается на дни (MIN/MAX) в момент старта — так план не протухает. **Каждый день начинается с теоретического блока** (один источник + 3–5 тезисов своими словами, ≤30 мин): лаба без теории — это набор команд. Источники-минимум на этап указываются при старте этапа; если темы нет в книгах — man 7 / official docs / kernel docs. Детальный план этапа 1 ниже; этапы 2–8 раскладываются по той же схеме.

### Этап 1 — детальный план (8 дней)

> [!note] Добавлено агентом — статус 2026-11-26
> Д1–Д4 закрыты (10–14.11). Д5–Д8 запаркованы и в план дня не берутся: OOM/journald, `Type=notify`, LVM-лаба и runbook «Диагностика зависшего сервиса» — это диагностика, её лучше ставить после этапа 2, когда есть сеть и стенд. План сохранён как справка, порядок в нём не переигрывается: при возврате берём сверху вниз.

Источники-минимум этапа: `man 7 namespaces`, `man 7 pid_namespaces`, `man 1 unshare`, `man 1 nsenter` (дни 1–3); `man 5 systemd.resource-control`, `man 1 systemd-cgtop` (дни 4–5); `man 5 systemd.service`, freedesktop sd_notify (день 6); `man 8 lvm` / Red Hat LVM admin guide (день 7). Kerrisk, LWN «Namespaces in operation»: [p1](https://lwn.net/Articles/531114/), [p3](https://lwn.net/Articles/531419/), [p5](https://lwn.net/Articles/532593/), [p7](https://lwn.net/Articles/580893/).

| День | Теория-минимум | MIN | MAX |
|---|---|---|---|
| 1 | mental model ns + 3 syscall (clone/unshare/setns) | `lsns`; `unshare --user --map-root-user --pid --fork --mount-proc bash`; сравнить `ps -ef` и `readlink /proc/$$/ns/pid` внутри/снаружи | + `nsenter` обратно; начать `Notes/Linux/Namespaces.md` |
| 2 | типы ns: за что отвечает каждый (таблица из man 7) | Второй терминал: `unshare --net`, сравнить `ip link` внутри/снаружи | пройтись по mnt/uts/user/ipc; дописать заметку |
| 3 | user ns как граница привилегий; CVE-паттерн «userns + баг ядра = escape» | 5 открытых вопросов по namespaces (проверка по man7.org) | заметка до `evergreen`, `review_at`, карточка в Review Queue |
| 4 | cgroups v2: единая иерархия, контроллеры, `systemd` как API | `sudo pacman -S --needed stress-ng strace lvm2`; `systemd-run --property=MemoryMax=50M --property=CPUQuota=20% stress-ng ...`; наблюдать в `systemd-cgtop`, `/sys/fs/cgroup` | + `IOReadIOPSMax=`/`IOWriteIOPSMax=` (io.max в cgroup v2); заметка `cgroups v2.md` |
| 5 | OOM killer: как выбирает жертву, что пишет journald | OOM-эксперимент: лимит и превышение, что пишет journald | разбор `docker-compose.override.yml.memlim` из digradation: какие лимиты и почему |
| 6 | Типы юнитов и `Type=`: кто сигнализирует о готовности и почему это важно | Порт `Systemd-unit.md` на `Type=notify` + `sd_notify` | сравнение simple/exec/notify на своём сервисе, разбор в journald |
| 7 | LVM: PV/VG/LV, snapshot как CoW | LVM-лаба: snapshot, resize | восстановление из snapshot; заметка (у тебя уже есть база — эксперименты были) |
| 8 | Метод диагностики: от симптома к слою (proc → fd → syscall → cgroup → лог) | Черновик runbook «Диагностика зависшего сервиса» (ps → lsof → strace → journalctl → systemd-cgtop) | прогнать runbook на живом случае + фактчек + модульный квиз 10 открытых вопросов |

### Этап 2 — детальный план (сеть, старт 2026-11-26)

> [!note] Добавлено агентом — детализация в день старта этапа
> Источники-минимум: `man 8 ip-netns`, `man 8 ip-route`, `man 8 tcpdump`, `man 7 tcp`, `man 5 resolv.conf`, `man 5 nsswitch.conf`; docs nginx — `ngx_http_proxy_module`, `ngx_http_ssl_module`, `ngx_http_upstream_module`; RFC 9110 (HTTP semantics).
> Первые четыре дня — nginx-стенд своими руками: он же `HELL-6`…`HELL-10`, работа уже начата, начинать этап с теории «с нуля» незачем. Дальше — то, чего в стенде нет: изоляция, маршрутизация, пакеты, резолв.

| День | Теория-минимум                                                                                                                          | MIN                                                                                                                                                                                                           | MAX                                                                                                                                                                                                                     |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | `proxy_pass` и URI: что делает завершающий слэш, зачем `proxy_set_header Host`                                                          | Статика: свой `nginx.conf` (`listen 80`, `root`, `index`), `docker compose up -d client`, `docker compose exec client nginx -t`, `curl -I localhost:8080/` → 200 (`HELL-6`)                                   | Сервис `app` в compose + `location /api/ { proxy_pass http://app:8080/; }`, `curl localhost:8080/api/tanks` → 200 JSON (`HELL-6` DoD)                                                                                   |
| 2    | TLS: цепочка, SAN, чем hostname verification отличается от проверки подписи                                                             | `openssl req -x509 -newkey rsa:2048 -nodes -keyout lab.key -out lab.crt -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"`; `openssl verify -CAfile lab.crt lab.crt` → `OK` | `listen 443 ssl` + редирект 80→443, `curl --cacert lab.crt https://localhost:8443/` → 200; `openssl s_client -connect localhost:8443 -servername localhost -verify_hostname wrong.local` → hostname mismatch (`HELL-7`) |
| 3    | 502 и 504: RST против таймаута чтения, какой таймаут какой код даёт                                                                     | Остановить upstream → 502 за миллисекунды + `connect() failed (111: Connection refused)` в `error.log` (`HELL-8`)                                                                                             | Медленный upstream + `proxy_read_timeout 2s` → 504 ровно через 2 с + `upstream timed out (110) while reading response header` (`HELL-8`, `HELL-9`)                                                                      |
| 4    | keepalive к upstream: `proxy_http_version 1.1` и пустой `Connection` — обязательны до nginx 1.29.7, начиная с неё HTTP/1.1 по умолчанию | Базовый прогон: `seq 1 500 \| xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/api/`; `ss -tan` до/после; `docker stats --no-stream` (`HELL-10`)                               | `upstream { server app:8080; keepalive 16; }` + `proxy_http_version 1.1` + `proxy_set_header Connection ""`, повтор прогона, таблица до/после: ESTABLISHED/TIME_WAIT, `urt=` из access.log (`HELL-10`)                  |
| 5    | netns + маршрутизация: чем `ip netns` отличается от `unshare --net`, кто делает NAT                                                     | `ip netns add n1` + veth-пара, адреса `10.0.0.1/24` / `10.0.0.2/24`, `ip netns exec n1 ping -c3 10.0.0.1`                                                                                                     | NAT: `iptables -t nat -A POSTROUTING -s 10.0.0.0/24 -o <wan-if> -j MASQUERADE` при `net.ipv4.ip_forward=1`; проверить `ip netns exec n1 ping -c3 1.1.1.1`, затем `ip route get` внутри и снаружи                        |
| 6    | TCP-хендшейк и где его видно; RST против FIN                                                                                            | `tcpdump -ni any 'tcp port 8080' -c 20` при одном `curl` → SYN / SYN-ACK / ACK, разобрать номера                                                                                                              | Поймать RST при остановленном upstream; `ss -i` — `rtt`, `retrans`, `cwnd`; объяснить, почему 502 приходит мгновенно                                                                                                    |
| 7    | DNS: `resolv.conf` против `nsswitch.conf`, TTL и кэш                                                                                    | `dig +trace example.com`, `dig A`/`AAAA`, `getent hosts example.com` — сравнить источники ответа                                                                                                              | Сломать резолв в контейнере (`--dns`/`resolv.conf`), зафиксировать, что показывают `getent` и `curl` (код 6 против 502)                                                                                                 |
| 8    | HTTP-статусы: кто отвечает 4xx, кто 5xx, что видит клиент при отказе прокси                                                             | 10 открытых вопросов по RFC 9110: 1xx–5xx, когда какой и кто его ставит                                                                                                                                       | Черновик runbook «Недоступен сервис — проверка по слоям»: `curl -v` → `getent hosts` → `ss -ltnp` → `tcpdump` → `error.log`; фактчек                                                                                    |
|      |                                                                                                                                         |                                                                                                                                                                                                               |                                                                                                                                                                                                                         |

## Парковка — справочный блок

> [!note] Добавлено агентом — 2026-11-26
> Это не «заморозка» и не провал: темы не блокируют этап 2 и возвращаются по триггеру, а не по дате.
>
> | Тема | Триггер возврата |
> |---|---|
> | OOM killer + journald | первое попадание в memory limit на стенде (или этап 3, PID 1) |
> | `Type=notify` + `sd_notify` | когда пишем свой unit для сервиса этапа 3 |
> | `io.max` / `IOReadIOPSMax` | когда появится дисковая нагрузка на стенде |
> | LVM snapshot | перед этапом 4, когда понадобится «откатить сервер» |
> | runbook «Диагностика зависшего сервиса» | конец этапа 2: без сети метод неполный, дописывается после tcpdump |

## Поток В — реальные задачи

- [SadServers](https://sadservers.com) — инцидент-сценарии на сломанных серверах. С этапа 1.
- [KodeKloud Engineer](https://kodekloud-engineer.com) — бесплатные задачи с автопроверкой. С этапа 1.
- [100 Days of DevOps](https://kodekloud.com/100-days-of-devops) — пул задач по текущему этапу, не подряд.
- bash/awk прикреплять сюда: задачи на обработку логов/вывода (плюс подготовка к этапу 7).
- Ритуал: решил сам → сравнил с решением → расхождение зафиксировал в заметке/Board.

## Поток Г — тренды и сертификаты

- Тренды 2026 (1 слот/нед, без углубления): platform engineering / IDP, AIOps, DevSecOps, GitOps, FinOps.
- SPE (Systems Performance Engineering) — специализация после этапа 3: метод USE, flamegraphs, eBPF, Brendan Gregg. Естественное продолжение Linux-крена, не отдельный поток сейчас.
- Сертификаты (маршрут из сессии 2026-11-07): Terraform Associate ($70.50, [hashicorp](https://developer.hashicorp.com/certifications/terraform-associate)) — после этапа 4; KCNA ($250, [cncf](https://www.cncf.io/training/certification/kcna)) — после этапа 6; бесплатно: SFC → SODFC ([SCRUMstudy](https://www.scrumstudy.com/certification/scrum-for-ops-and-devops-fundamentals-certified): Scrum Fundamentals → Scrum for Operations & DevOps Fundamentals, 1 вечер), LFS158 перед KCNA ([Linux Foundation](https://training.linuxfoundation.org/training/introduction-to-kubernetes)).

## Поток Д — Go

Go — язык экосистемы DevOps (Docker, Kubernetes, Terraform, Prometheus). Python не трогаем (digradation остаётся на Python).

| Фаза                           | Содержание                                                                                                                   | Артефакт                                   |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| 1. База                        | [A Tour of Go](https://go.dev/tour/welcome/1) + [Go by Example](https://gobyexample.com): синтаксис, stdlib, горутины/каналы | решение задач из Tour в репо `go-practice` |
| 2. С тестами                   | [Learn Go with Tests](https://github.com/quii/learn-go-with-tests) (TDD)                                                     | пакет с тестами по книге                   |
| 3. Мост в практику             | переписать свои bash/awk-скрипты и `analyze.py` (livecoding-метрики) на Go                                                   | CLI-тулза с тестами — портфолио            |
| 4. DevOps-мост (после этапа 6) | мини-сервис `net/http`, клиент Kubernetes API, чтение исходников kubectl                                                     | утилита поверх K8s API                     |

Ритм: 1 слот/день, слот атомарен, с этапом дня не смешивается. При сжатом дне режутся слоты В, затем А — но не этап и не Go.

## Режимы недели

**Базовый (сейчас, ~7 ч/день):**

| День  | Слоты                                                                           |
| ----- | ------------------------------------------------------------------------------- |
| Пн    | consolidation: повторение, фактчек, Weekly Review → этап (2 слота)               |
| Вт–Пт | лёгкий (А/повторение) → этап (2 слота) → Go → по остатку В                      |
| Сб    | не учебный день vault: только KodeKloud утром                                   |
| Вс    | не учебный день vault: только KodeKloud утром                                   |

> [!note] Добавлено агентом — 2026-11-27
> Таблица приведена к правилу от 2026-11-26: выходные — вне vault-трека, consolidation — в понедельник. Раньше здесь стояли «Сб — build day» и «Вс — consolidation».

> [!note] Добавлено агентом — 2026-11-30
> KodeKloud не трекается: это утреннее напоминание в сообщении ритуала, а не карточка Board. Слоты под него не ставятся, просрочка и «Отложено» по нему не считаются; SadServers остаётся заданием.

**Рабочий (после выхода на эникей):**

| День     | Слоты                  |
| -------- | ---------------------- |
| Пн       | этап (1–2 слота), короткий consolidation |
| Ср/Пт    | этап (1–2 слота)       |
| Вт/Чт    | Go (1–2 слота)         |
| Сб/Вс    | вне vault              |

Практика с работы (Linux, тикеты, пользователи) фиксируется в Learning Log — это тоже доказательства для Skills Matrix.

## Ритуалы и уведомления

- **Утро (07:00)** — systemd user timer `devops-ritual-morning.timer` → `AgentStuff/DevOps/harness/run.sh morning`: брифинг из Board/Roadmap/Review Queue/Learning Log, ставит MIN/MAX в «Сегодня».
- **Вечер (21:00)** — `devops-ritual-evening.timer` → `run.sh evening`: фиксирует день по фактам (git, изменённые заметки, журнал), обновляет Board, Learning Log, Review Queue. Вопросов не задаёт: `opencode run` неинтерактивен, вызов `question` там отменяется.
- Оба ритуала идут в одной сессии «DevOps ритуал — утро и вечер»; id — `~/.local/state/devops-ritual/session-id`. Ручное продолжение: `opencode -s "$(cat ~/.local/state/devops-ritual/session-id)"`.
- `Persistent=true` догоняет пропуск при следующем входе, поэтому «пропустил» не теряется, но может отработать не в свой час. Вручную: `run.sh morning|evening`. Разбор — [[AgentStuff/DevOps/harness/README|harness]].
- **Коммит — только вечером**: `AgentStuff/DevOps/harness/commit.sh` → `docs(devops): итоги дня — YYYY-MM-DD`, stage только разрешённых путей. Утренний прогон не коммитит.
- Канбан-правило: карточка без движения 3 дня → либо режется на две, либо снимается.

## Проверка знаний

- По умолчанию — открытые вопросы: объясни своими словами, предскажи результат, найди ошибку, напиши команду или конфиг.
- Multiple choice — только для быстрой проверки; правильный вариант не ставится первым.
- Каждый вопрос и эталонный ответ проверяются по официальному источнику; источник указывается.
- Практические задания проверяются выполнением: запуск, тест, линтер, валидатор.

## Связанное

- [[DevOps/Board|Board]] — канбан недели
- [[DevOps/Learning Log|Learning Log]] · [[DevOps/Skills Matrix|Skills Matrix]] · [[DevOps/Review Queue|Review Queue]] · [[DevOps/Sources|Sources]] · [[DevOps/Fact Check Queue|Fact Check Queue]]

> [!check] Проверено
> - Дата: 2026-11-07
> - Окружение: Arch Linux, kernel 7.2.14-arch1-1, systemd 262.1-1, Docker 29.9.2
> - Источники: man7.org (namespaces), man systemd.resource-control, docs freedesktop (systemd), [go.dev/tour](https://go.dev/tour/welcome/1), [gobyexample.com](https://gobyexample.com/), [quii/learn-go-with-tests](https://github.com/quii/learn-go-with-tests), [sadservers.com](https://sadservers.com), [kodekloud-engineer.com](https://kodekloud-engineer.com), цены сертификатов — hashicorp/cncf/linuxfoundation/scrumstudy (проверено 2026-11-07)
> - Проверенные команды: `lsns`, `nsenter`, `systemd-run --property`, флаги `unshare --user --map-root-user --pid --fork --mount-proc` — на этом хосте 2026-11-07; `unshare --pid` без user namespace даёт Operation not permitted (воспроизведено)
> - Фактчек: прогон верификатором 2026-11-07, риск low; исправлены `cgtop`→`systemd-cgtop`, несуществующее `IOMax`→`io.max`/`IOReadIOPSMax=`, добавлены отсутствующие инструменты этапа 1 (stress-ng, strace, lvm2)
> - Не проверено: наличие kubectl/terraform/dive/trivy (не установлены — установка внутри своих этапов); SadServers/KodeKloud — доступность и формат задач сверить при первом заходе; TLPI — файл в Books отсутствует, только справочник по необходимости

> [!check] Проверено — ревизия плана 2026-11-26
> - Дата: 2026-11-26
> - Окружение: Arch Linux, docker 29.10.0, nginx 1.30.8, curl 8.23.0, OpenSSL 4.1.0; инструменты этапа 2 на хосте: `ip`, `tcpdump`, `dig`, `ss`, `iptables`, `openssl` — установлены, `net.ipv4.ip_forward=1`
> - Источники: личное расписание занятий (вне репозитория), docs nginx (`ngx_http_proxy_module`, `ngx_http_ssl_module`, `ngx_http_upstream_module`), `man 8 ip-netns`, `man 8 ip-route`, `man 8 tcpdump`, `man 7 tcp`, `man 5 resolv.conf`, `man 5 nsswitch.conf`, RFC 9110
> - Проверенные команды: `openssl req -x509 -newkey rsa:2048 -nodes -keyout lab.key -out lab.crt -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"` и `openssl verify -CAfile lab.crt lab.crt` → `lab.crt: OK` (временный каталог, 2026-11-26); `openssl s_client -verify_hostname` присутствует в 4.1.0; `proxy_pass` с URI внутри `location /api/` отрезает префикс — семантика из nginx.org; с nginx 1.29.7 `proxy_http_version 1.1` и пустой `Connection` для keepalive — уже дефолт
> - Не проверено: NAT-цепочка этапа 2 в изолированном netns целиком не прогонялась; `proxy_read_timeout 2s` и тайминг 504 — ожидание, стенд не запущен; `curl -I` на статике вернёт 200 только при существующем `index.html`; в `HELL-7` шаг 6 указывает `curl -verify_hostname` — такого флага у curl нет (hostname mismatch проверяется `openssl s_client -verify_hostname` или `curl --resolve`); поля `Due date` у тикетов пустые
