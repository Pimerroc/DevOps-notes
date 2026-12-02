---
type: queue
status: growing
topic: missed
difficulty: 1
created: 2026-11-27
review_at:
verified: false
last_verified:
tags: [devops, missed]
---

# Пропущенное

> [!summary] Один список вместо трёх очередей. Файл генерируется `AgentStuff/DevOps/harness/missed.py`; ручные правки перезаписываются.

Обновлено: 2026-12-02. Всего: 18.

## Просроченные повторения (16)

- [ ] повтор 1 дн. — Linux internals: namespaces, systemd, overlayfs · DevOps/Diagnostics/2026-11-06
- [ ] повтор 1 дн. — Containers: layers, PID 1, volumes · DevOps/Diagnostics/2026-11-06
- [ ] повтор 1 дн. — Kubernetes: Service, Secret, RBAC · DevOps/Diagnostics/2026-11-06
- [ ] повтор 1 дн. — Security: least privilege, secrets at rest · DevOps/Diagnostics/2026-11-06
- [ ] повтор 9 дн. — 504 vs 502 vs 503 vs 301/308 — пробел диагностики · HTTP-статусы
- [ ] повтор 0 дн. — 502 = RST (мгновенно), 504 = SYN без ответа за `proxy_connect_timeout`; замерено 2.003 s и 0.001 s на старом стенде; логи образа — симлинки на stdout/stderr; воспроизведение — `HELL-8` · `nginx 502/504`
- [ ] повтор 9 дн. — Network namespace: `unshare --net`, veth, перенос интерфейса, cleanup (Д2) · DevOps/Notes/Linux/Network namespace
- [ ] повтор 9 дн. — Go: Tour of Go — Basics; functions/multiple-results/named-results сделаны, flow control (`flow.go`) pending
- [ ] повтор 9 дн. — 8 типов ns, mnt/uts/ipc/user, uid_map — active recall · DevOps/Notes/Linux/Namespaces
- [ ] повтор 9 дн. — bash: pipes, awk/sed/grep/xargs, exit codes · Linux/Сценарии Bash (кратко)
- [ ] повтор 9 дн. — pipeline drills #1–10: nginx logs, awk/jq · pipelines
- [ ] повтор 9 дн. — boot/systemd, processes, memory, fs — 5 вопросов · How Linux Works (PDF)
- [ ] повтор 7 дн. — Сеть в эксплуатации: anycast vs DNS, ECS, ALG/FTP, CertificateVerify, QUIC loss — отдельный трек «статья → вопросы» · Квиз 7–8
- [ ] повтор 9 дн. — cgroups v2: «Как работает», io.max, разбор Q1/Q3 — «лимит принадлежит группе» · DevOps/Notes/Linux/Cgroups
- [ ] повтор 2 дн. — Poulton «Docker Deep Dive» гл. 9 «Multi-container apps with Compose»: опциональный свободный слот REST 2026-11-29 без подтверждения; `Practice/Docker_Paulton/ddd-book/ai-compose/` не запускался
- [ ] повтор 0 дн. — self-signed cert с SAN, `openssl req -noenc` (OpenSSL 4.1.0), `verify -CAfile -verify_hostname` OK, nginx `listen 443 ssl` + 301→8443, `s_client` mismatch → 62 · `HELL-7` TLS

## Отложено (2)

- [ ] `HELL-9` — 504 по `proxy_read_timeout` на медленном upstream — Triage, `Due date` 2026-12-03.
- [ ] `HELL-10` — нагрузка, `rt`/`urt`, ESTABLISHED/TIME_WAIT, keepalive — Triage, `Due date` 2026-12-04.

## Долги фактчека (0)

- пусто
