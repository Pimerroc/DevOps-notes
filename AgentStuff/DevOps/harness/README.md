---
type: runbook
status: growing
topic: opencode-rituals
difficulty: 2
created: 2026-11-08
review_at: 2026-11-15
verified: true
last_verified: 2026-11-08
tags: [devops, opencode, systemd, automation]
---

# Harness: ритуалы утро/вечер в OpenCode

> [!summary] Заменяет ZCode automations на systemd user timers + `opencode run` в сессии текущего дня. Модель получает детерминированный брифинг из файлов vault, а не догадывается о состоянии.

## Зачем

ZCode automations работают только пока запущен десктоп-хост. OpenCode-вариант:

- работает, пока живёт user systemd (TUI открывать не нужно);
- утро и вечер делят сессию текущего дня; на новый день — новая сессия, чтобы 700+ сообщений не тянули старый контекст;
- `flock` на `~/.local/state/devops-ritual/ritual.lock`: утро и вечер не пишут Board одновременно;
- контекст собирается из файлов (`Board`, `Roadmap`, `Review Queue`, `Learning Log`), а не из памяти модели;
- всё в git: units, промпты, скрипты — воспроизводимо на другой машине.

## Состав

```
AgentStuff/DevOps/harness/
├── config.env                # единый источник путей и allowlist (SYNC: AGENTS.md)
├── brief.sh                  # читает vault → markdown-брифинг (stdout)
├── run.sh                    # init | morning | evening | smoke | open | id | log
├── commit.sh                 # коммит: stage разрешённых путей + subject/body
├── doctor.sh                 # сенсор дрифта: пути, units, allowlist, старые ссылки
├── vault-lint.sh             # линтер заметок: wikilinks, frontmatter, [!check]
├── telegram_bot.py           # Telegram: send | morning | serve | set-commands (read-only сводки, HTML)
├── telegram-morning.sh       # run.sh morning → missed.py → доставка плана в Telegram (05:00)
├── missed.py                 # Review Queue + Board «Отложено» + фактчек → DevOps/Missed.md
├── notify-telegram.sh        # отправить произвольный текст в личный чат бота
├── ritual-fail.sh            # OnFailure: последняя ошибка ритуала → Telegram
├── jira_reminder.py          # Jira REST по JQL → Telegram (07:00), квоту автоматизации не тратит
├── install.sh                # install | uninstall | --dry-run
├── prompts/morning.md        # жёсткий промпт утра
├── prompts/evening.md        # жёсткий промпт вечера
└── systemd/
    ├── devops-ritual@.service
    ├── devops-ritual-morning.timer   # 07:00, Persistent=true (legacy)
    ├── devops-ritual-evening.timer   # 21:00, Persistent=false (пропуск не догоняется)
    ├── devops-telegram-morning.timer # 05:00, Persistent=true (заменяет утренний ритуал)
    ├── devops-jira-reminder.timer    # 07:00, Persistent=true (Jira → Telegram)
    ├── devops-jira-reminder.service
    ├── devops-ritual-notify@.service # OnFailure: падение ритуала → Telegram
    └── telegram-bot.service          # long polling, Restart=on-failure
```

Состояние (не в git):

- `~/.local/state/devops-ritual/session-id` — id ритуальной сессии текущего дня;
- `~/.local/state/devops-ritual/session-date` — дата, к которой привязана сессия (ротация по дате);
- `/tmp/opencode/devops-ritual/brief-*.md` — последний собранный брифинг.

Модель ритуала задаётся `RITUAL_MODEL` в `config.env` (по умолчанию `opencode/big-pickle`); `run.sh` передаёт её в `opencode run --model`. Разовая замена без правки файла: `RITUAL_MODEL=opencode/<model> run.sh morning`. `/sources` использует ту же модель, но задаёт её отдельно — в `telegram_bot.py`.

## Установка

```sh
cd ~/DevOps_Notes/AgentStuff/DevOps/harness
./run.sh init          # создать сессию, привязанную к vault
./run.sh smoke         # проверка конвейера, ничего не меняет
./install.sh           # units → ~/.config/systemd/user, enable --now таймеры
```

## Проверка

```sh
systemctl --user list-timers --all | grep devops-ritual
systemctl --user start devops-ritual@smoke.service
journalctl --user -u devops-ritual@smoke.service -n 30 --no-pager
opencode api get "/api/session/$(cat ~/.local/state/devops-ritual/session-id)" | grep -o '"directory":"[^"]*"'
```

Ожидаемо: два таймера, `harness ok` в journal, `directory` = `~/DevOps_Notes`.

Ручное продолжение той же сессии:

```sh
./run.sh open           # открыть TUI на сессии ритуала
./run.sh id             # просто напечатать id
./run.sh log            # последние 60 строк журнала обоих прогонов
opencode -s "$(./run.sh id)"                 # то же, что open
opencode run -s "$(./run.sh id)" "вопрос"     # добавить одно сообщение без TUI
```

Сессия — обычная: в TUI видно весь транскрипт, включая брифинг, диффы правок и ответы. Права там обычные (`ask`), `--auto` действует только на прогон из таймера.

> [!warning] Параллельный доступ
> Не открывай сессию на редактирование в 05:00 и 21:00 — таймер пишет в ту же сессию дня. Смотреть можно, но два одновременных клиента на одной сессии дают гонку.

## Коммиты

- Утренний прогон **не коммитит** — только правит план.
- Вечерний прогон заканчивается вызовом `commit.sh`:
  - стейджит только `DevOpsNotes/DevOps/**`, `DevOpsNotes/DevOps.md`, `DevOpsNotes/Practice/**`, `DevOpsNotes/Practice Theory/**`, `AgentStuff/**`, `Templates/**`;
  - subject: `docs(devops): <тема> — YYYY-MM-DD`, по умолчанию тема `daily summary`;
  - тело: 1–5 маркеров о работе — `-b "пункт"` (можно несколько) или `-F <файл>`; результаты `vault-lint`/`doctor` в коммит не пишутся;
  - если в индексе оказались файлы вне разрешённых путей — падает и ничего не коммитит.
- Ручной прогон: `./commit.sh --dry-run -t "тема" -b "пункт"` → посмотреть, `./commit.sh -t "тема" -b "пункт"` → закоммитить.

## Сенсоры

- **`config.env`** — единственное место с путями vault/практик и allowlist'ом.
  Переименование директорий = правка одного файла → `./install.sh` → `./doctor.sh`.
  Кейс 2026-11-13 (203/EXEC): путь жил в шести местах, обновили одно —
  сенсор ниже ловит такой дрифт до падения ритуала.
- **`doctor.sh`** (утренний ритуал, секция `doctor` в брифинге): пути из
  config существуют, установленный unit совпадает с репо-юнитом, таймеры
  включены, `git status` покрыт allowlist, нет ссылок на старые пути,
  и проверка №10 — личные данные в публикуемых файлах (секреты, телефоны,
  hostname машины, термины из локального `.pii-deny`).
  Вручную: `./doctor.sh` (полный) / `--quiet` (только [fail]/[warn]).
- **`.pii-deny`** (локальный, в git не входит): список терминов, которых
  не должно быть в публикуемом репозитории. Проверка №10 в `doctor.sh`
  ищет их литерально по tracked-файлам. Расшифровка плейсхолдеров —
  в `AgentStuff/DevOps/private/` (тоже вне git).
- **`vault-lint.sh`** (вечерний ритуал, секция `## Vault lint` в брифинге):
  R1 — неразрешимые wikilinks; R2/R2b — frontmatter; R3 — `verified: true`
  без блока `[!check]`; R4 — пустые поля в блоке. Журналы-история и шаблоны
  исключены (см. `LINT_SKIP_PATHS`). Вручную: `./vault-lint.sh --strict`.

## Откат

```sh
./install.sh uninstall                 # disable, clean state, удалить units
rm -f ~/.local/state/devops-ritual/session-id ~/.local/state/devops-ritual/session-date
```

`uninstall` идемпотентен: повторный запуск не падает. Порядок важен:

1. `disable --now` таймеров (ошибка «unit не существует» погашена);
2. `stop 'devops-ritual@*.service'` — чтобы откат не оставил работать начатый прогон;
3. `systemctl --user clean --what=state` **до** удаления файлов — иначе stamp-файлы `Persistent=true` остаются и после переустановки дают немедленный догон;
4. удаление units и `daemon-reload`.

Все шаги с `|| true`: цена — вместе с ожидаемыми ошибками глушатся и настоящие (нет D-Bus, сломанный user-менеджер). Проверять вывод глазами.

## Расписание и напоминания

> [!note] Добавлено агентом — 2026-11-26

Личное расписание занятий в репозиторий не входит: оно лежит в `AgentStuff/DevOps/private/schedule.md` (папка в `.gitignore`). Там же — свободные окна под MIN/MAX: правило «MIN — в короткое окно до пар, MAX — в длинное после». Агент читает этот файл локально и не цитирует его содержимое в заметках, Board и отчётах.

Напоминания о плане: раньше предполагались в Jira Automation (проект `HELL`), но правило расходует квоту JSM (≈90 шагов/мес из 1 250), не умеет «нет движения» и не покрывает тикеты вне `Triage`. Рабочий путь — локальный таймер `devops-jira-reminder.timer` (см. ниже); правило в Jira осталось опцией.

## Telegram: утренний план и бот

> [!note] Добавлено агентом — 2026-11-27

| Что | Как |
| --- | --- |
| `devops-telegram-morning.timer` | 05:00 MSK, `Persistent=true`; `telegram-morning.sh` = `run.sh morning` (пишет Board) → `telegram_bot.py morning` (доставка) |
| `telegram-bot.service` | long polling, `Restart=on-failure`; команды `/plan`, `/missed`, `/sources`, `/status`, `/live`, `/note` |
| Секреты | `AgentStuff/DevOps/private/.env` (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`), каталог в `.gitignore`; в заметки и чат не попадают |
| Прокси | `Environment=TELEGRAM_PROXY=http://127.0.0.1:2080` в юнитах (Throne, mixed-порт). Прямой доступ к `api.telegram.org` провайдер блокирует: без прокси `urlopen` падает `Network is unreachable` / `RemoteDisconnected` |

Правила эксплуатации:

1. **Токен не попадает в окружение агента.** `devops-telegram-morning.service` не использует `EnvironmentFile`: скрипт запускает `run.sh` (то есть `opencode run`) до чтения `.env`. Порядок в `telegram-morning.sh` менять нельзя.
2. **Прокси обязателен и должен быть поднят.** Throne не работает → `getUpdates` ретраится с backoff и пишет в journal; сообщения не доставляются.
3. **Не вызывать `getUpdates` руками (curl/скрипт), пока `telegram-bot.service` жив**: два потребителя long polling получают `409 Conflict` и сбивают offset.
4. **Логи** — только journal: `journalctl --user -u telegram-bot.service -n 50`, `journalctl --user -u devops-telegram-morning.service`. `doctor.sh` (проверка 5b) ругается, если бот не `active` или рестартов больше 5.
5. **Утренний прогон падает — приходит сообщение.** `trap ERR` в `telegram-morning.sh` отправляет короткий текст с кодом выхода, чтобы сбой не был бесшумным, как 2026-11-26. **Вечерний** — `OnFailure=devops-ritual-notify@%i.service` (`ritual-fail.sh`): последняя ошибка из journal уходит в Telegram.
6. **Ритуал и бот делят один чат.** Утренний план уходит и от таймера, и по `/plan`; текст собирается из одних и тех же файлов vault.
7. **Вывод — Telegram HTML, без markdown-файлов.** `telegram_bot.py` собирает короткий текст из Board/Review/Missed и отправляет с `parse_mode=HTML`: `<b>`, `<code>`, ссылки. Никаких служебных приписок («ничего не выдумываем», «утро не коммитит») в сообщениях нет.
8. **Пропущенное — один файл.** `missed.py` сводит Review Queue (колонка `review_at`), блок Board «Отложено, не отменено» и долги фактчека в `DevOpsNotes/DevOps/Missed.md`; `/missed` отдаёт его сжато. Отдельного `/yesterday` и `/review` нет.
9. **`/sources` — запрос в opencode со ссылкой на сессию.** Бот берёт ID из `~/.local/state/devops-ritual/sources-session-id` (создаёт файл при первом вызове), сразу присылает ссылку `http://127.0.0.1:<port>/session/<id>` и команду `opencode -s <id>`, затем ответ из экспорта сессии; модель — `opencode/big-pickle`. На free-tier это одна и та же сессия: новые сессии блокируются лимитом, продолжение существующей работает. Удалить файл — начать новую сессию. При `provider.free-limit` показывает время сброса, а не молчит.
10. **Free-tier — одна сессия в сутки.** Новые сессии после исчерпания квоты блокируются (`provider.free-limit`), продолжение существующей работает. Поэтому `/sources` не создаёт новую сессию каждый раз, а продолжает ID из `~/.local/state/devops-ritual/sources-session-id`; утренний ритуал и `/sources` делят квоту, вечерний может упасть. Падение видно в Telegram. Для нескольких независимых сессий нужен платный провайдер (OpenCode Go / Z.AI с балансом).
11. **KodeKloud — напоминание, не задача.** Строку `KodeKloud: 20–30 мин — <этап>` добавляет `telegram_bot.py` (`kodekloud_hint()`) в утреннее сообщение и `/plan`; в Board её нет, слот, галочка и перенос не ведутся. Причина: трекинг внешней платформы давал просроченные «долги», которые никто не закрывал. SadServers остаётся заданием: он ставится в Board и получает слот.

Установка (юниты — симлинками, `install.sh` управляет только ритуальными):

```sh
cd ~/DevOps_Notes/AgentStuff/DevOps/harness
ln -sf "$PWD/systemd/devops-telegram-morning.timer" ~/.config/systemd/user/
ln -sf "$PWD/systemd/devops-telegram-morning.service" ~/.config/systemd/user/
ln -sf "$PWD/systemd/telegram-bot.service" ~/.config/systemd/user/
systemctl --user disable --now devops-ritual-morning.timer   # иначе два утренних прогона
systemctl --user daemon-reload
systemctl --user enable --now devops-telegram-morning.timer telegram-bot.service
```

Проверка: `systemctl --user list-timers 'devops-telegram*'`, `journalctl --user -u telegram-bot.service -n 20` (ожидаемо: `serve: proxy=http://127.0.0.1:***` и отсутствие ошибок).

## Jira: напоминания локальным таймером

> [!note] Добавлено агентом — 2026-11-27

`jira_reminder.py` + `devops-jira-reminder.timer` (07:00, `Persistent=true`). Одно сообщение в сутки, три блока:

| Блок | JQL |
| --- | --- |
| Просрочено | `project = HELL AND status in (Triage, Implementing) AND duedate < now()` |
| Срок ≤ 1 дня | `... AND duedate >= now() AND duedate <= 1d` |
| Нет движения > 2 дней | `project = HELL AND status = Implementing AND updated <= -2d` |

Почему не Jira Automation: правило тратит шаги квоты (1 250/мес на JSM Free, usage-based billing с 2026-12-03), не выражает «нет движения», а `status = Triage` не покрывает `HELL-6` в `Implementing`. Локальный таймер квоту не расходует, считает всё за один вызов и шлёт в тот же Telegram.

Креденшелы — только `AgentStuff/DevOps/private/.env` (каталог в `.gitignore`), скрипт читает их сам, `EnvironmentFile` не нужен:

```
JIRA_SITE=<site>.atlassian.net
JIRA_EMAIL=<почта аккаунта>
JIRA_API_TOKEN=<токен id.atlassian.com → Security → API tokens>
```

`JIRA_SITE` держим в `.env`, а не в юните: юнит лежит в публичном репозитории.

Установка:

```sh
cd ~/DevOps_Notes/AgentStuff/DevOps/harness
ln -sf "$PWD/systemd/devops-jira-reminder.service" ~/.config/systemd/user/
ln -sf "$PWD/systemd/devops-jira-reminder.timer" ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now devops-jira-reminder.timer
```

Проверка:

```sh
python3 jira_reminder.py --dry-run    # текст без отправки
systemctl --user start devops-jira-reminder.service
journalctl --user -u devops-jira-reminder.service -n 20
```

Поведение: без `JIRA_EMAIL`/`JIRA_API_TOKEN` — `пропуск: не задано …`, код 0 (таймер не краснеет); повторный запуск в тот же день — `пропуск: сообщение за … уже отправлено` (`--force` снимает); API — `POST /rest/api/3/search/jql` (старый `/rest/api/3/search` Atlassian выводит из эксплуатации).

## Ограничения и риски

- **`opencode run --auto` снимает все `ask`**, а не только shell: правку `AGENTS.md` и `.opencode/opencode.jsonc`, чтение `*.env`, `external_directory`. Реально ограничивают только правила `deny` из `.opencode/opencode.jsonc`. Для необслуживаемого прогона это осознанный компромисс; при усилении запретов сначала менять `deny`, потом ждать от `--auto` защиты.
- `Linger=no`: таймеры идут только при активной user-сессии. Для работы после логаута: `loginctl enable-linger max` (меняет систему, делать осознанно).
- Утренний `Persistent=true` догоняет пропущенный запуск при следующем входе (может отработать позже 05:00). Вечерний — `Persistent=false`: пропущенный вечер не догоняется утром, иначе он пишет план следующего дня. Если вечер пропущен, утренний брифинг видит Board за вчера и помечает «вечерний отчёт не закрыт».
- Сессия ритуала ротируется по дате (`session-date`): утро создаёт новую, вечер продолжает; старые сессии остаются в `opencode session list`. Если free-tier не даёт создать новую, `run.sh` продолжает текущую и пишет предупреждение — ритуал не падает.
- `flock` на `ritual.lock`: второй ритуал ждёт до 15 мин (`RITUAL_LOCK_WAIT`), затем падает с кодом 75 — OnFailure/Telegram сообщают, Board не пишется.
- `RandomizedDelaySec` не используется: для одного домашнего таймера разброс только сдвигает запуск без пользы. `AccuracySec=1s` — старт в пределах секунды от `OnCalendar`.
- При смене `OnCalendar` у таймера с `Persistent=true` возможен **немедленный догон**: systemd считает, что новое время уже прошло. Если догон не нужен — перед `restart` обновить stamp: `systemctl --user stop <timer> && touch ~/.local/share/systemd/timers/stamp-<timer> && systemctl --user start <timer>`.
- Сессия намеренно видима в `opencode session list` — это точка входа для ручного продолжения. `--archived` не используется: на существующую сессию он не действует.
- Если сессия недоступна (404 или ошибка сервера), `run.sh` создаёт новую и перезаписывает `session-id`. Ошибка сервера трактуется так же, как удалённая сессия — это осознанное упрощение.
- `question` в `opencode run` не работает: вызов отменяется, ответа нет (проверено на v2.2.6; в docs гарантировано только «dismissing cancels»). Поэтому вечерний промпт фиксирует состояние по фактам, без вопросов.
- Брифинг растёт вместе с Board и очередями; следить за размером `/tmp/opencode/devops-ritual/brief-*.md`.
- **Субагенты связаны своими permissions из `~/.config/opencode/agents/*.md`.** `install.sh` синхронизирует только тело промпта, frontmatter с `permissions` сохраняется как есть, поэтому allow-списки путей в глобальных копиях дрейфуют от `.opencode/opencode.jsonc` и от канона (на 2026-11-18: у `devops-tutor` нет `DevOpsNotes/Networks/**`, а путь практики указан в старом виде — без префикса `DevOpsNotes/`; у `devops-verifier` — `edit: * deny` без allow). Правило глобального конфига правится только из сессии вне vault; после правки нужен перезапуск — frontmatter читается на старте.

## Отличия от ZCode automations

| | ZCode | harness |
|---|---|---|
| Триггер | встроенный cron, нужен запущенный хост | systemd user timer |
| Сессия | новая задача на запуск (или `target_task_id`) | сессия дня: утро и вечер вместе |
| Контекст | промпт + модель сама читает файлы | брифинг + промпт |
| Логи | внутри приложения | journald |
| Переносимость | привязано к приложению | git + systemd |

ZCode-автоматизации не удалены; при желании выключить их в приложении, чтобы не было двойных прогонов.

> [!check] Проверено
> - Дата: 2026-11-14 (сенсоры), 2026-11-08 (ритуалы)
> - Окружение: Arch Linux, opencode v2.2.6, systemd 262.1-1, user-сессия, Linger=no, Europe/Moscow
> - Источники: `opencode run --help`, `opencode session --help`, живой OpenAPI (`POST /api/session`, `PATCH /api/session/{id}`), `systemd-analyze verify --user`, `man systemd.timer`, `man systemd.unit`, журнал `devops-ritual@smoke.service`
> - Проверенные команды: `brief.sh morning|evening`, `run.sh init|smoke|--help|--dry-run`, `install.sh` + `uninstall` (дважды), `doctor.sh` (полный, 2026-11-14: 0 fail / 2 warn), `vault-lint.sh` (2026-11-14: 0 errors / 0 warnings после правки 13 вырезок verified→false), `commit.sh --dry-run`
> - Не проверено: живой вечерний ритуал с сенсорами (первый прогон 21:00 2026-11-14), поведение после `loginctl enable-linger`, `shellcheck` (не установлен — только `bash -n`)
