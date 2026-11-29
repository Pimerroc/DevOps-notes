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

Обновлено: 2026-11-28. Всего: 16.

## Просроченные повторения (13)

- [ ] повтор 5 дн. — Linux internals: namespaces, systemd, overlayfs · DevOps/Diagnostics/2026-11-06
- [ ] повтор 5 дн. — Containers: layers, PID 1, volumes · DevOps/Diagnostics/2026-11-06
- [ ] повтор 5 дн. — Kubernetes: Service, Secret, RBAC · DevOps/Diagnostics/2026-11-06
- [ ] повтор 5 дн. — Security: least privilege, secrets at rest · DevOps/Diagnostics/2026-11-06
- [ ] повтор 5 дн. — 504 vs 502 vs 503 vs 301/308 — пробел диагностики · HTTP-статусы
- [ ] повтор 5 дн. — Network namespace: `unshare --net`, veth, перенос интерфейса, cleanup (Д2) · DevOps/Notes/Linux/Network namespace
- [ ] повтор 5 дн. — Go: Tour of Go — Basics; functions/multiple-results/named-results сделаны, flow control (`flow.go`) pending
- [ ] повтор 5 дн. — 8 типов ns, mnt/uts/ipc/user, uid_map — active recall · DevOps/Notes/Linux/Namespaces
- [ ] повтор 5 дн. — bash: pipes, awk/sed/grep/xargs, exit codes · Linux/Сценарии Bash (кратко)
- [ ] повтор 5 дн. — pipeline drills #1–10: nginx logs, awk/jq · pipelines
- [ ] повтор 5 дн. — boot/systemd, processes, memory, fs — 5 вопросов · How Linux Works (PDF)
- [ ] повтор 3 дн. — Сеть в эксплуатации: anycast vs DNS, ECS, ALG/FTP, CertificateVerify, QUIC loss — отдельный трек «статья → вопросы» · Квиз 7–8
- [ ] повтор 5 дн. — cgroups v2: «Как работает», io.max, разбор Q1/Q3 — «лимит принадлежит группе» · DevOps/Notes/Linux/Cgroups

## Отложено (3)

- [ ] стенд `HELL-6`, шаг 1 — статика: `nginx/nginx.conf` (`server { listen 80; root /usr/share/nginx/html; index index.html; }`), `docker compose up -d client`, `nginx -t`, `curl -I localhost:8080/` → 200.
- [ ] шаг 2 — бэк в compose: сервис `app` (`build: ./app/backend`, без `ports:`), `location /api/ { proxy_pass http://app:8080/; }`, `curl localhost:8080/api/tanks` → 200 JSON.
- [ ] 504 по `proxy_read_timeout` (`HELL-9`); повтор DevOps/Diagnostics/2026-11-06; Weekly Review.

## Долги фактчека (0)

- пусто
