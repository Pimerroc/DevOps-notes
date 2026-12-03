# DevOps Vault — правила для OpenCode

## Роль

Ты работаешь в Obsidian-vault `~/DevOps_Notes`. Это учебный и рабочий контур по DevOps: заметки, лабораторные, runbook'и, разборы инцидентов и подготовка к работе.

Всегда отвечай по-русски. Технические термины можно оставлять на английском.

## Структура vault

- `DevOpsNotes/` — корень заметок.
- `DevOpsNotes/DevOps.md` — главный хаб.
- `DevOpsNotes/DevOps/` — учебный контур: roadmap, журнал, матрица навыков, очередь повторения, источники, фактчек.
- `DevOpsNotes/DevOps/Notes/` — тематические заметки по доменам.
- `DevOpsNotes/Practice/` — код-артефакты практик: Go, livecoding, grafana-стенд, ansible_quickstart.
- `DevOpsNotes/Practice Theory/` — заметки-лабы (Systemd-unit, настройка сервера, Ansible).
- `AgentStuff/DevOps/` — агентская инфраструктура: harness (ритуалы утро/вечер), drills, промпты, systemd-юниты.
- `Templates/` — шаблоны заметок, лабораторных, runbook'ов и инцидентов.
- `DevOpsNotes/Books/`, PDF и существующие изображения — только чтение.

## Безопасность и данные

- Никаких `terraform apply`, `kubectl delete`, `ansible-playbook` против реального окружения без подтверждения. Перед мутацией — `plan`, `diff` или `--check`. Опасные лабораторные — только в VM или контейнерах.
- Секреты, ключи, kubeconfig и `.env` не писать в заметки и не вставлять в чат.
- Репозиторий публичный. Личные данные (расписание занятий, hostname машины, имя сайта) — только в `AgentStuff/DevOps/private/` (вне git); в заметках — производные оценки нагрузки без курсов, времени пар и аудиторий. Проверка — `doctor.sh`, шаг 10.
- Не редактировать `.obsidian/`. Не удалять и не перемещать заметки без подтверждения.

## Границы правок в заметках

- Авторский текст пользователя не переписывать: ошибку указать в чате, правку вносит пользователь.
- Новое добавлять отдельным блоком или разделом. Всё добавленное агентом, кроме Mermaid, помечать callout'ом `> [!note] Добавлено агентом`.
- Ссылки и URL — только в блоке `[!check]` и в разделе `## Источники` (формат `- [Название](URL) — что дала`). Ссылки, уже написанные пользователем, не трогать.
- Mermaid-схемы не помечаются.

## Заметки

- Перед созданием — поиск дубликатов через `rg`/`glob`; существующую заметку обновлять точечно, не переписывать.
- Frontmatter новой заметки: `type`, `status`, `topic`, `difficulty`, `created`, `review_at`, `verified`, `last_verified`, `tags`.
- Формат — карточка `Templates/DevOps Note.md` (`## Источники`, `## Воспроизведение`, `## Вопросы`, `## Разбор`, `[!check]`); пересказ теории не пишем.
- `[[вики-ссылки]]`, callout'ы, Mermaid. После сессии: `DevOpsNotes/DevOps.md`, Learning Log, Skills Matrix, Review Queue, Board; при необходимости — `Fact Check Queue.md`.

## Read-only shell

- Read-only команды (`ls`, `cat`, `rg`, `git status/diff/log/show`, `--help`, `--version`, `man` и аналогичные) выполняются без подтверждения; полный allowlist — `.opencode/opencode.jsonc`.
- Мутации (`rm`, `mv`, `cp`, `git add/commit`, `mount`, `systemctl start` и т.п.) — только после подтверждения. Запись в файлы — через `edit`/`write`, не через `>`, `>>`, `tee`.

## Стиль

- Кратко, структурно, без мотивационной воды.
- Сначала главный вывод, потом детали.
- Явно разделяй факты, рекомендации и предположения.

## Агенты и промпты — единый канон

- Канонические промпты — `AgentStuff/DevOps/agents/*.md`; источник истины для обоих контуров: ZCode (`.zcode/agents/`) и OpenCode (`~/.config/opencode/agents/`).
- Правки только в каноне, затем `AgentStuff/DevOps/agents/install.sh` (из vault-сессии — с `--skip-global`; полный прогон — из сессии вне vault). `doctor.sh` проверяет паритет.
- Скилл livecoding каноничен в `AgentStuff/DevOps/skills/livecoding/`, команда — `AgentStuff/DevOps/commands/live.md`; сырые логи лежат вне vault и не коммитятся.
