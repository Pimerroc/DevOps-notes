---
type: queue
status: growing
topic: review
difficulty: 1
created: 2026-11-06
review_at:
verified: true
last_verified: 2026-11-06
tags: [devops, review]
---

# Review Queue

> [!summary] Очередь повторения. Сюда попадают заметки и темы, которые нужно проверить через 1, 3, 7, 14 или 30 дней.

| Заметка | Тема | review_at | confidence 1-5 | Статус |
|---|---|---|---|---|
| [[DevOps/Diagnostics/2026-11-06]] | Linux internals: namespaces, systemd, overlayfs | 2026-12-01 | 1 | pending |
| [[DevOps/Diagnostics/2026-11-06]] | Containers: layers, PID 1, volumes | 2026-12-01 | 1 | pending |
| [[DevOps/Diagnostics/2026-11-06]] | Kubernetes: Service, Secret, RBAC | 2026-12-01 | 2 | pending |
| [[DevOps/Diagnostics/2026-11-06]] | Security: least privilege, secrets at rest | 2026-12-01 | 1 | pending |
| [[Networks/Таненбаум/Глава 7\|Глава 7]] | Прикладной уровень: DNS, HTTP, email, CDN | 2026-12-08 | 2 | pending |
| HTTP-статусы | 504 vs 502 vs 503 vs 301/308 — пробел диагностики; квиз 2026-12-03: 502/503/504 уверенно, провал на 301/308 (метод, кэш) | 2026-12-06 | 3 | pending |
| `nginx 502/504` | 502 = `connect() failed (111)` мгновенно (хост жив, порт закрыт), 504 = `upstream timed out (110)` по `proxy_read_timeout` на живом upstream; замеры на стенде 2026-12-02: 502 `0.0167 s`, 504 `2.021 s` (старый стенд: 0.001 s / 2.003 s); `113 No route to host` = хоста/IP нет; логи образа — симлинки на stdout/stderr | 2026-12-09 | 3 | pending |
| `resolver`/`resolve` в nginx | fake-ip: если Docker DNS не отвечает за имя, `resolve` уходит внешнему резолверу и получает `198.18.0.31`; лог при этом `upstream prematurely closed connection`, а не RST | 2026-12-03 | 1 | pending |
| [[AgentStuff/DevOps/harness/README\|harness]] | systemd timers → opencode run: одна сессия, `--auto`, Persistent | 2026-11-23 | 3 | pending |
| [[DevOps/Notes/Linux/Network namespace]] | Network namespace: `unshare --net`, veth, перенос интерфейса, cleanup (Д2) | 2026-11-23 | 3 | pending |
| — | Go: Tour of Go — Basics; functions/multiple-results/named-results сделаны, flow control (`flow.go`) pending | 2026-11-23 | 1 | pending |
| [[DevOps/Notes/Linux/Namespaces]] | 8 типов ns, mnt/uts/ipc/user, uid_map — active recall | 2026-11-23 | 2 | pending |
| [[DevOps/Notes/Linux/Namespaces]] | фактчек Q1/Q2/Q4: uid_map, `--fork`, `--mount-proc`; лабы mnt/uts/ipc — `verified: false` | 2026-11-10 | 1 | done |
| [[Linux/Сценарии Bash (кратко)]] | bash: pipes, awk/sed/grep/xargs, exit codes | 2026-11-23 | 2 | pending |
| [[pipelines]] | pipeline drills #1–10: nginx logs, awk/jq | 2026-11-23 | 1 | pending |
| How Linux Works (PDF) | boot/systemd, processes, memory, fs — 5 вопросов | 2026-11-23 | 2 | pending |
| Таненбаум гл. 7–8 | квиз: DNS/HTTP/TLS/DNSSEC/security | 2026-11-11 | 2 | done |
| [[Квиз 7–8]] | Квиз 7–8: повторные ответы T1–T6 + добор — закрыто на уровне книги | 2026-12-18 | 3 | done |
| [[Квиз 7–8]] | Сеть в эксплуатации: anycast vs DNS, ECS, ALG/FTP, CertificateVerify, QUIC loss — отдельный трек «статья → вопросы» | 2026-11-25 | 1 | pending |
| — | cgroups v2: `MemoryMax`, `CPUQuota`, `io.max`, `systemd-cgtop`, путь юнита в `/sys/fs/cgroup` — лаба выполнена 2026-11-14 (`cgtest`, `cghigh`, `cgoom`), `io.max` не проверен | 2026-11-14 | 1 | done |
| [[DevOps/Notes/Linux/Cgroups]] | cgroups v2: «Как работает», io.max, разбор Q1/Q3 — «лимит принадлежит группе» | 2026-11-23 | 1 | pending |
| [[DevOps/Notes/Linux/Cgroups\|Cgroups]] | Фактчек лабы cgroups v2: `cgtest`/`cghigh`/`cgoom`, `memory.max`, `cpu.max`, OOM; `io.max` проверен 2026-11-19 (`cgio-b`/`cgio2`, 342 → 3.3 MB/s); «Как работает» и «Ошибки» закрыты поправками; заметка финализирована 2026-11-19 — `verified: true`, `review_at: 2026-12-10` | 2026-11-23 | 1 | done |
| [[DevOps/Notes/Linux/Cgroups\|Cgroups]] | Наследование лимитов в дереве cgroups: ограничения родителя и ребёнка действуют одновременно и не суммируются; `io.max` есть на любом non-root узле, не только leaf | 2026-11-26 | 1 | pending |
| [[Practice/Kubernetes/Deployment/docs\|Kubernetes Deployment]] | Deployment: `replicas`, `selector.matchLabels`, `requests`/`limits`, rolling update; манифест не применялся | 2026-11-23 | 1 | pending |
| [[Квиз 7–8]] | Практика P1–P5: `dig +trace`, `dig +dnssec`, `curl -vI`, `openssl s_client`, HTTP→HTTPS | 2026-11-12 | 2 | done |
| [[DNS-TLS-ss]] | Лаба DNS/TLS: P4 пересдан 2026-11-18 (trust anchor `depth=2`, `pathlen:0`, hostname mismatch), «Что сломалось» заполнено, лаба `verified: true`; повтор через 14 дней | 2026-12-03 | 2 | done |
| — | Poulton «Docker Deep Dive» гл. 9 «Multi-container apps with Compose»: опциональный свободный слот REST 2026-11-29 без подтверждения; `Practice/Docker_Paulton/ddd-book/ai-compose/` не запускался | 2026-11-30 | 1 | pending |
| `HELL-7` TLS | self-signed cert с SAN, `openssl req -noenc` (OpenSSL 4.1.0), `verify -CAfile -verify_hostname` OK, nginx `listen 443 ssl` + 301→8443, `s_client` mismatch → 62 | 2026-12-02 | 2 | pending |

> [!note] Добавлено агентом — тримаж 2026-11-16: просроченные интервалы сброшены на 2026-11-23 (дата вскрытия «Заморозки» в Board). Догоняющего повторения нет: интервал начинается заново с даты вскрытия.

## Правила

- `review_at` ставится при создании заметки.
- Повторение = active recall: 5 вопросов или 1 задача без заметок, потом сверка с источником.
- Confidence 1–2 → интервал 1 день; 3 → оставить; 4–5 → следующий (1 → 3 → 7 → 14 → 30).
- Для практических тем (bash, livecoding) повторение — задача на время, не перечитывание.
- Если тема забыта — интервал сокращается.
- Просроченные заметки имеют приоритет.
- В недельное повторение включаются только заметки с `review_at <= сегодня`.
