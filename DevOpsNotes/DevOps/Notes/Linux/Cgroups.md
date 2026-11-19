---
type: note
status: growing
topic: linux-cgroups
difficulty: 1
created: 2026-11-14
review_at: 2026-12-10
verified: true
last_verified: 2026-11-19
tags:
  - devops
  - linux
---
# Cgroups 

> [!summary] Одно предложение: зачем это нужно и где применяется.

## Зачем это нужно

Необходимо для ограничения потребления ресурсов, некоторой группы процессов или неймспейса. Применяется для контейнеризации.
## Ключевая идея
Ограничить ресурсы процессов, чтобы они не могли выходить за их пределы. Например если нам надо ограничить число ядер задействованных для выполнения той или иной задачи, или же объем задействованной памяти. 
## Как работает

cgroups - это группа процессов, ограниченных некоторым значением/ями, которые принадлежат данной группе. Иерархия представляет собой древовидную структуру и состоит из следующих типов юнитов:
1. `.service` - unit который инкапсулирует входящие в него процессы, которые запускает systemd. Тоесть просто конечный лист дерева, где хранятся все процессы.
2. `.scope` - процессы этого юнита отличны от типа service только тем, что это форки какого-то другого независимого менеджера процессов, который попросил systemd представить их в виде юнита.
3. `.slice` - представляет собой транзитный юнит (ветка нашего дерева). Если во всех остальных юнитах есть процессы, то в этом их быть не может.
Также, чтобы ограничивать ресурсы некоторой группе процессов в cgroups имеются контроллеры. В версии cgroupv1 изначально создавалось много контроллеров, и каждый из этих контроллеров присваивался некоторому процессу, но в последствии от этой идее отказались, в пользу общих контроллеров в версии cgroupv2. Собственную версию cgroup можно посмотреть введя:
```bash
❯ cat /proc/self/cgroup
─────┬─────────────────────────────────────────────────────────────────
     │ File: /proc/self/cgroup
─────┼─────────────────────────────────────────────────────────────────
   1 │ 0::/user.slice/user-1000.slice/user@1000.service/app.slice/kitty
     │ -208842-0.scope
─────┴─────────────────────────────────────────────────────────────────
```
В данном выводе 1 значение так как используется cgroupsv2, тоесть контроллеры ограничены для группы. При условии, что в системе работает v1 вывод был бы несколько больше, так как на процесс назначалось бы несколько контроллеров.
Процессы ограничиваются по памяти, процессорному времени, вводу выводу, а также по числу PID.
## Практика

Просто посмотреть на группу с небольшими ограничениями, но вообще можно внутри слайса создавать группу (к примеру внутри /sys/fs/cgroup/user.slice/user-1000.slice/ )
Внизу представлен примитивный пример создания, после будет уже сама лабаI.
```bash
❯ cat /proc/self/cgroup
─────┬─────────────────────────────────────────────────────────────────
     │ File: /proc/self/cgroup
─────┼─────────────────────────────────────────────────────────────────
   1 │ 0::/user.slice/user-1000.slice/user@1000.service/app.slice/kitty
     │ -34390-0.scope
─────┴─────────────────────────────────────────────────────────────────
❯ cd /sys/fs/cgroup/user.slice/user-1000.slice
❯ ls
cgroup.controllers      cpu.stat.local       memory.reclaim
cgroup.events           cpu.uclamp.max       memory.stat
cgroup.freeze           cpu.uclamp.min       memory.swap.current
cgroup.kill             cpu.weight           memory.swap.events
cgroup.max.depth        cpu.weight.nice      memory.swap.high
cgroup.max.descendants  io.pressure          memory.swap.max
cgroup.pressure         irq.pressure         memory.swap.peak
cgroup.procs            memory.current       memory.zswap.current
cgroup.stat             memory.events        memory.zswap.max
cgroup.stat.local       memory.events.local  memory.zswap.writeback
cgroup.subtree_control  memory.high          pids.current
cgroup.threads          memory.low           pids.events
cgroup.type             memory.max           pids.events.local
cpu.idle                memory.min           pids.max
cpu.max                 memory.numa_stat     pids.peak
cpu.max.burst           memory.oom.group     session-3.scope
cpu.pressure            memory.peak          user@1000.service
cpu.stat                memory.pressure
❯ sudo mkdir supergroup
❯ cd supergroup
❯ ls
cgroup.controllers      cpu.stat             memory.peak
cgroup.events           cpu.stat.local       memory.pressure
cgroup.freeze           cpu.uclamp.max       memory.reclaim
cgroup.kill             cpu.uclamp.min       memory.stat
cgroup.max.depth        cpu.weight           memory.swap.current
cgroup.max.descendants  cpu.weight.nice      memory.swap.events
cgroup.pressure         io.pressure          memory.swap.high
cgroup.procs            irq.pressure         memory.swap.max
cgroup.stat             memory.current       memory.swap.peak
cgroup.stat.local       memory.events        memory.zswap.current
cgroup.subtree_control  memory.events.local  memory.zswap.max
cgroup.threads          memory.high          memory.zswap.writeback
cgroup.type             memory.low           pids.current
cpu.idle                memory.max           pids.events
cpu.max                 memory.min           pids.events.local
cpu.max.burst           memory.numa_stat     pids.max
cpu.pressure            memory.oom.group     pids.peak
```

```bash
sudo systemd-run --unit=cgtest --collect \
  --property=MemoryMax=50M --property=CPUQuota=20% \
  stress-ng --cpu 2 --vm 1 --vm-bytes 30M --timeout 300s
```

```bash
❯ ls /sys/fs/cgroup/system.slice/cgtest.service/
cgroup.controllers      cpu.pressure                     io.max               memory.pressure
cgroup.events           cpuset.cpus                      io.pressure          memory.reclaim
cgroup.freeze           cpuset.cpus.effective            io.prio.class        memory.stat
cgroup.kill             cpuset.cpus.exclusive            io.stat              memory.swap.current
cgroup.max.depth        cpuset.cpus.exclusive.effective  io.weight            memory.swap.events
cgroup.max.descendants  cpuset.cpus.partition            irq.pressure         memory.swap.high
cgroup.pressure         cpuset.mems                      memory.current       memory.swap.max
cgroup.procs            cpuset.mems.effective            memory.events        memory.swap.peak
cgroup.stat             cpu.stat                         memory.events.local  memory.zswap.current
cgroup.stat.local       cpu.stat.local                   memory.high          memory.zswap.max
cgroup.subtree_control  cpu.uclamp.max                   memory.low           memory.zswap.writeback
cgroup.threads          cpu.uclamp.min                   memory.max           pids.current
cgroup.type             cpu.weight                       memory.min           pids.events
cpu.idle                cpu.weight.nice                  memory.numa_stat     pids.events.local
cpu.max                 io.bfq.weight                    memory.oom.group     pids.max
cpu.max.burst           io.latency                       memory.peak          pids.peak
❯ cat /sys/fs/cgroup/system.slice/cgtest.service/memory.max
─────┬─────────────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cgtest.service/memory.max
─────┼──────────────────────────────────────────────────────────────────────────
   1 │ 52428800
─────┴───────────────────────────────────────────────────────────────────────────
❯ 
❯ cat /sys/fs/cgroup/system.slice/cgtest.service/cpu.max
─────┬───────────────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cgtest.service/cpu.max
─────┼───────────────────────────────────────────────────────────────────────────
   1 │ 20000 100000
─────┴───────────────────────────────────────────────────────────────────────────
❯ systemd-cgtop
CGroup                          Tasks   %CPU   Memory  Input/s Output/s
/                                1648   21.9     5.8G       0B    23.8K
user.slice                       1337   20.0    12.6G       0B    23.8K
user.slice/user-1000.slice       1337   19.9    12.1G        -        -
user.slic…e/user@1000.service    1327   19.9    12.1G        -        -
system.slice                       85    0.2   438.9M        -        -
system.slice/upower.service         4    0.1     4.7M        -        -
system.sl…/containerd.service      17    0.1   100.6M        -        -
system.sl…dbus-broker.service       2    0.0     5.5M        -        -
system.sl…e/bluetooth.service       1    0.0     4.1M        -        -
system.sl…md-journald.service       1    0.0    76.9M        -        -
system.slice/udisks2.service        7    0.0     6.7M        -        -
dev-hugepages.mount                 -      -     340K        -        -
dev-mqueue.mount                    -      -     460K        -        -
init.scope                          1      -     7.1M        -        -
proc-sys-fs-binfmt_misc.mount       -      -      12K        -        -
sys-fs-fuse-connections.mount       -      -       8K        -        -
sys-kernel-config.mount             -      -       4K        -        -
sys-kernel-debug.mount              -      -     400K        -        -
sys-kernel-tracing.mount            -      -      96K        -        -
system.sl…workManager.service       4      -    21.3M        -        -
system.sl…unts-daemon.service       4      -     1.9M        -        -
system.slice/boot.mount             -      -      28K        -        -
system.slice/colord.service         4      -    26.5M        -        -
system.slice/dev-zram0.swap         -      -     224K        -        -
system.slice/docker.service        20      -   130.2M        -        -
system.slice/gdm.service            5      -     5.3M        -        -
system.slice/home.mount             -      -       8K        -        -
system.slice/polkit.service         4      -     5.6M        -        -
system.sl…tkit-daemon.service       3      -     672K        -        -
system.sl…zram\x2dsetup.slice       -      -      92K        -        -
system.sl…temd-logind.service       1      -     2.4M        -        -
system.sl…d-timesyncd.service       2      -     2.3M        -        -
system.sl…stemd-udevd.service       1      -    19.2M        -        -
system.sl…emd-userdbd.service       4      -       4M        -        -
system.slice/tmp.mount              -      -      12K        -        -
system.sl…he-pacman-pkg.mount       -      -      16K        -        -
system.slice/var-log.mount          -      -      12K        -        -
system.sl…_supplicant.service       1      -     6.1M        -        -
user.slic…ice/session-3.scope      10      -     3.8M        -        -
```

Условные лимиты (тротлинг)
```bash
❯ sudo systemd-run --unit=cghigh --collect \
  --property=MemoryHigh=30M --property=MemoryMax=50M \
  stress-ng --vm 1 --vm-bytes 100M --timeout 60s
Running as unit: cghigh.service; invocation ID: 68e6532295e94dcab61d160f4bda1690
❯ systemctl status cghigh
● cghigh.service - [systemd-run] /usr/bin/stress-ng --vm 1 --vm-bytes >
     Loaded: loaded (/run/systemd/transient/cghigh.service; transient)
  Transient: yes
     Active: active (running) since Sat 2026-11-14 18:03:17 MSK; 51s a>
 Invocation: 686a3a38835544e38f1a7c29a7c5b6e3
   Main PID: 35442 (stress-ng)
      Tasks: 3 (limit: 18921)
     Memory: 31M (high: 30M, max: 50M, available: 0B, peak: 49.5M, swa>
        CPU: 50.801s
     CGroup: /system.slice/cghigh.service
             ├─35442 /usr/bin/stress-ng --vm 1 --vm-bytes 100M --timeo>
             ├─35450 stress-ng-vm "" "" "" "" "" .
             └─35451 stress-ng-vm "" "" "" "" "" .

Nov 14 18:03:17 Pimerroc systemd[1]: Started [systemd-run] /usr/bin/st>
Nov 14 18:03:17 Pimerroc stress-ng[35442]: invoked with '/usr/bin/stre>
Nov 14 18:03:17 Pimerroc stress-ng[35442]: system: 'Pimerroc' Linux 7.>
Nov 14 18:03:17 Pimerroc stress-ng[35442]: stress-ng: info:  [35442] s>
Nov 14 18:03:17 Pimerroc stress-ng[35442]: memory (MB): total 15822.29>
Nov 14 18:03:17 Pimerroc stress-ng[35442]: stress-ng: info:  [35442] d>
Nov 14 18:03:17 Pimerroc stress-ng[35450]: stress-ng: info:  [35450] v>
❯ cat /sys/fs/cgroup/system.slice/cghigh.service/memory.events
─────┬─────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cghigh.service/memory.even
     │ ts
─────┼─────────────────────────────────────────────────────────────────
   1 │ low 0
   2 │ high 35172
   3 │ max 5
   4 │ oom 0
   5 │ oom_kill 0
   6 │ oom_group_kill 0
   7 │ sock_throttled 0
─────┴─────────────────────────────────────────────────────────────────
```

Жесткие лимиты
```bash
❯ sudo systemd-run --unit=cgoom --collect \
  --property=MemoryMax=50M --property=MemorySwapMax=0 \
  stress-ng --vm 1 --vm-bytes 200M --timeout 60s
Running as unit: cgoom.service; invocation ID: a985a5499a734affb41cf240d9b5a868
❯ systemctl status cgoom
Unit cgoom.service could not be found.
❯ journalctl -r | head -n 400 | grep -i "OOM"
Pimerroc systemd[1]: cgoom.service: Failed with result 'oom-kill'.
❯ journalctl -u cgoom | tail -n 20
Pimerroc systemd[1]: Started [systemd-run] /usr/bin/stress-ng --vm 1 --vm-bytes 200M --timeout 60s.
Pimerroc stress-ng[39601]: invoked with '/usr/bin/stress-ng --vm 1 --vm-bytes 200M --timeout 60s' by user 0 'root'
Pimerroc stress-ng[39601]: system: 'Pimerroc' Linux 7.3.4-arch1-1 #1 SMP PREEMPT_DYNAMIC Wed, 11 Nov 2026 19:02:39 +0000 x86_64
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] setting to a 1 min run per stressor
Pimerroc stress-ng[39601]: memory (MB): total 15822.29, free 617.88, shared 179.20, buffer 2.57, swap 4096.00, free swap 4096.00
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] dispatching hogs: 1 vm
Pimerroc stress-ng[39605]: stress-ng: info:  [39605] vm: using 200MB per stressor instance (total 200MB of 617.87MB available memory)
Pimerroc systemd[1]: cgoom.service: The kernel OOM killer killed some processes in this unit.
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] stopping 1 stressors
Pimerroc stress-ng[39605]: memory (MB): total 15822.29, free 622.84, shared 179.39, buffer 2.57, swap 4096.00, free swap 4096.00
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] skipped: 0
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] passed: 1: vm (1)
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] failed: 0
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] metrics untrustworthy: 0
Pimerroc stress-ng[39601]: stress-ng: info:  [39601] successful run completed in 0 secs
Pimerroc systemd[1]: cgoom.service: Failed with result 'oom-kill'.
❯ cat /sys/fs/cgroup/system.slice/cgoom.service/memory.events 2>/dev/null || echo "дир уже исчезла"
дир уже исчезла
```
Тоесть наша группа при создании появилась, и тут же умерла.

--------------------------
```bash
❯ sudo systemd-run --unit=cgio-b --wait --collect \
  dd if=/dev/zero of=/var/tmp/cgio.bin bs=64k count=400 oflag=direct
sudo journalctl -u cgio-b -n 2 --no-pager
Running as unit: cgio-b.service
          Finished with result: success                      
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 100ms
             CPU time consumed: 29ms
                   Memory peak: 2M (swap: 0B)
Nov 19 13:14:20 Pimerroc dd[99044]: 26214400 bytes (26 MB, 25 MiB) copied, 0.0766773 s, 342 MB/s
Nov 19 13:14:20 Pimerroc systemd[1]: cgio-b.service: Deactivated successfully.
```
Реальное время без ограничений 0.0766773s, чтобы прочитать блоки по 64Кб в количестве 400 (тоесть 25 Mб, но надо учитывать, что еще есть и системные прерывания и другие процессы)
Запуск с ограничением в 50 IOPS: 
```bash
sudo systemd-run --unit=cgio2 --property=IOWriteIOPSMax="/dev/sda 50" \
  dd if=/dev/zero of=/var/tmp/cgio.bin bs=64k count=400 oflag=direct
cat /sys/fs/cgroup/system.slice/cgio2.service/io.max
cat /sys/fs/cgroup/system.slice/cgio2.service/io.stat
sudo journalctl -u cgio2 -n 2 --no-pager
Running as unit: cgio2.service; invocation ID: a3f4bfc3f100451f9470164d99a98638
─────┬───────────────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cgio2.service/io.max
─────┼───────────────────────────────────────────────────────────────────────────
   1 │ 8:0 rbps=max wbps=max riops=max wiops=50
─────┴───────────────────────────────────────────────────────────────────────────
─────┬───────────────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cgio2.service/io.stat
─────┼───────────────────────────────────────────────────────────────────────────
   1 │ 8:0 rbytes=0 wbytes=327680 rios=0 wios=5 dbytes=0 dios=0
─────┴───────────────────────────────────────────────────────────────────────────
Nov 19 13:15:05 Pimerroc systemd[1]: Started [systemd-run] /usr/bin/dd if=/dev/zero of=/var/tmp/cgio.bin bs=64k count=400 oflag=direct.
sudo journalctl -u cgio2 -n 2 --no-pager
Nov 19 13:15:13 Pimerroc dd[99195]: 26214400 bytes (26 MB, 25 MiB) copied, 7.88286 s, 3.3 MB/s
Nov 19 13:15:13 Pimerroc systemd[1]: cgio2.service: Deactivated successfully.
```
- Почему устройство 8:0, а не 8:2, хотя файл лежит на sda2?
- Почему 400 записей по 64k — это 400 IO, а не больше?
- io.max — это потолок или гарантия? Что будет, если диск простаивает?
- Почему wiops=50 в io.max, а реальных 50.7, а не ровно 50?

1. Скорее всего потому как это наследник от system.slice, а он имеет значение 0.
2. Поскольку запросы считаются не по количеству килобайт, а по количествам записей, тоесть даже если бы у нас были бы записи по 3 Гб каждая, то io все равно был бы равен 400. Для того чтобы ограничить объем в байтах есть rbps и  wbps.
3. io.max - это потолок, ну ничего по идее, если он не делает запись и вывод, то ничего.
4. Не знаю, вероятнее всего допускаются некоторые всплески потоковой передачи или же какие-то дополнительные операции в btrfs. 

## Ошибки и подводные камни
5–7 пунктов своими словами, каждый с примером из своих лаб:
- --collect и исчезновение cgroup после выхода;
collect просто позволяет транзитным юнитам исчезать даже в случае ошибки (OOM итп). Поэтому мы не смогли найти cgoom
```
❯ systemctl status cgoom
Unit cgoom.service could not be found.
```
- MemoryHigh душит, MemoryMax убивает;
В наших двух примеров первый раз на memoryHigh процесс встрял на 31Мб, а при memoryMax умер от OOM
- memory.events недоступен после исчезновения группы;
❯ cat /sys/fs/cgroup/system.slice/cgoom.service/memory.events 2>/dev/null || echo "дир уже исчезла"
дир уже исчезла
- формат cpu.max — quota period, а не проценты;
```
❯ cat /sys/fs/cgroup/system.slice/cgtest.service/cpu.max
─────┬──────────────────────────────────────────────────────────────────
     │ File: /sys/fs/cgroup/system.slice/cgtest.service/cpu.max
─────┼──────────────────────────────────────────────────────────────────
   1 │ 20000 100000
────────────────────────────────────────────────────────────────────────
```
Но также можно указывать и проценты, cgroups сами преобразуют их относительно максимально допустимой памяти.
- io.max только leaf и только физическое устройство;
oflag=dsynk не сработал бы, так как btrfs фиксирует транзакцию на каждую запись.
- лимит наследуется вниз по дереву, но не суммируется.
вот это я не знаю где взять, вообще обычно равноправие или разделение, не знаю про какую сумму речь идет 
## Проверка себя

> [!note] Добавлено агентом
> Пять вопросов по статье Meta cgroup2 — IO controller (ссылка в «Источниках»). Ответы — своими словами, ниже или в чате.
>
> 1. В cgroup v1 контроллер учитывал только direct IO, metadata и buffered reads. Почему на типичной нагрузке такой лимит мог почти ничего не ограничивать и какие типы IO добавил v2?
> 2. `echo "8:16 rbps=2097152 wiops=120" > io.max` — что покажет чтение файла, как снять только лимит на write IOPS и что происходит с IO при достижении лимита? Разрешены ли всплески?
> 3. В лабе `io.stat` показал `wios=5 wbytes=327680` при 400 блоках по 64 KiB. Что именно считают `wios` и `wbytes` и почему 5 — это не «400 записей схлопнулись в 5»?
> 4. В дереве есть соседние A, B, C; отдельно D, F; отдельно G. Где имеет смысл задавать `io.latency` и почему? Что означает work-conserving и какие две формы throttling применяются к соседям?
> 5. Статья даёт две стратегии: target на 20–25% выше обычной latency и target в несколько раз выше, особенно для HDD. Почему для HDD берут расслабленный target и чем рискует слишком тугой?

1. Здесь не совсем правильно, поскольку cgroup v1 не учитывал buffered reads, что по сути в большинстве своем и является иногда основной нагрузкой (к примеру загрузка через буфер файлов)
2. read bps ~2Mb write io per second = 120, снять лимит просто отправив echo "8:16 wiops=max" > io.max; Он должен тротрлить либо блокировать потоки вовсе, да разрешены.
3. wios считает число пишуших IO, а wbytes запись байтов, 5 это число активных потоков. Почему именно 5 не знаю вероятно в этот момент было открыто именно столько (может быть счет времени идет по 100 мс в io.stat, тогда бы это совпало с нашим ограничением в 50 wiops), а wbytes это просто число потоков умноженное на блоки 5 * 64 * 1024.
4. Имеет смысл ставить только для A, B, C поскольку они соседи и между ними можно распределять нагрузку. work-conserving - пока процессы работают и не превышают лимита мы их не трогаем. deep queue throttling и artificial delay.
5. Поскольку ssd быстрее пишут и не обладают сильными всплесками, они не могут долго ждать, в свою же очередь HDD магнитные диски наоборот при обычной работе не самые быстрые, но при нагрузке возникают сильные всплески.

> [!note] Добавлено агентом
> Проверка ответов. 1 — неверно, 2–5 — частично.
>
> 1. **Неверно.** В v1 учитывались как раз buffered reads; мимо учёта шёл buffered IO, в первую очередь **buffered writes**, и swap. v2 учитывает все IO: buffered (read и write), metadata, swap, direct.
> 2. **Частично.** Чтение вернёт `8:16 rbps=2097152 wbps=max riops=max wiops=120` — незаданные ключи показываются как `max`. При упоре в лимит IO **задерживаются**, а не блокируются: отказа или остановки процесса нет. Снятие `wiops=max` и допустимость bursts — верно.
> 3. **Частично.** `wios` — число завершённых write IO, а не активных потоков; `io.stat` — накопительный счётчик, окна 100 мс у него нет. 5 — снимок сразу после старта без `--wait`: к моменту чтения успело учтено 5 IO (точное время не замерялось). `wbytes = 5 × 65536` потому, что каждый из пяти IO — блок 64 KiB, а не «5 потоков».
> 4. **Частично.** D и F — тоже peer-пара и влияют друг на друга; бессмысленна только G. Верно, что работать надо с A, B, C, но не «только». Вторая форма — **queue depth throttling**, не «deep»; work-conserving — про latency target, а не про лимит.
> 5. **Частично.** Не назван компромисс: слишком тугой target вызывает преждевременный throttling соседей, растёт IO-overhead и падает общая утилизация. Ориентиры статьи: HDD — 50–75 мс защищаемой группе и +25 мс менее приоритетным; SSD — +20–25% к обычной latency.

## Разбор

> [!note] Добавлено агентом
> Поправки к «Практике», «Ошибкам» и «Как работает». Авторский текст не менялся.
>
> **Ответы на вопросы «Практики»**
>
> 1. **`8:0`, а не `8:2` — не из-за `system.slice`.** io-контроллер считает и ограничивает очередь блочного устройства целиком; партиция — смещение внутри него, своей очереди у неё нет. `systemd` резолвит устройство до целого диска (`block_get_whole_disk()`), поэтому `/dev/sda2` превращается в `8:0`; ядро `io.max` партицию не принимает (`-ENODEV`). `man systemd.resource-control` требует указывать физическое устройство, а не партицию.
> 2. **400 записей = 400 IO — но только потому, что 64 KiB.** `wiops` считает операции, `wbps` — байты: это верно. Пример с записью 3 ГБ неверен: крупный запрос блочный слой дробит на bio, и IOPS вырастут. Совпадение держится на размере: каждый блок `dd` по 64 KiB уходит одной bio. А `io.stat` в выводе показывает `wios=5 wbytes=327680` не потому, что вся запись — это 5 IO: `systemd-run` запущен без `--wait`, `cat` прочитал счётчик сразу после старта, когда успело учтено 5 IO (точное время чтения не замерялось). Полный счёт — 400 IO за 7.88 s.
> 3. **`io.max` — потолок, и он не work-conserving.** Если группа не выбирает лимит, ничего не происходит — верно. Обратное тоже верно: при простое диска группа не получит больше лимита.
> 4. **50.7 вместо 50 — разрешённые всплески.** Ядро допускает кратковременные burst. Ровно 50 IOPS дало бы 8.0 s, вышло 7.88 s — избыток `(8.0 − 7.88286) × 50 ≈ 6` IO. Похоже на разрешённый стартовый burst; без blktrace точная величина не доказана.
>
> **Поправки к «Ошибкам» и подводным камням**
>
> 5. **`--collect` ≠ исчезновение cgroup.** Это разные механизмы. Каталог cgroup systemd удаляет при остановке юнита — `--collect` на это не влияет. `--collect` удаляет запись о юните после остановки: без него упавший юнит остаётся `failed` и виден в `systemctl status`, с ним — нет.
> 6. **`cpu.max` и проценты.** В `cpu.max` только `quota period` в микросекундах: `20000 100000` = 20 мс на каждые 100 мс. `CPUQuota=20%` — синтаксис systemd, он сам переводит проценты в эти числа. К памяти это не относится: период — время, а не объём.
> 7. **`io.max` — не только leaf.** Файл есть на non-root cgroup, где `io` проброшен в `cgroup.subtree_control` родителя, — не только на leaf. На этой машине `system.slice/io.max` и `user.slice/io.max` есть, а `user-1000.slice/io.max` нет: у `user.slice` в subtree_control только `cpu memory pids`. Лимит на промежуточном узле ограничивает всё поддерево: контроллеры иерархичны. Устройство systemd резолвит до целого диска: `man systemd.resource-control` — «should not refer to partition or loopback block devices, but to the originating, physical device». Пример про `dsync` к этому пункту не относится: он про режим записи, а не про область действия лимита.
> 8. **Наследование лимитов.** Это не наследование значения: у ребёнка свой файл и свой лимит, но ограничения родителей действуют одновременно с ним. Лимит действует на всё поддерево: ребёнок не может превысить лимит родителя, но лимиты братьев не складываются. Родитель 100 IOPS, два ребёнка по 80 → каждый может 80, вместе — не больше 100. Ядро это разрешает явно: «Limits can be over-committed — the sum of the limits of children can exceed the amount of resource available to the parent».
> 9. **Отдельный вывод про `dsync`.** При том же лимите 50: `dsync` — 43.18 s (~9 IOPS), `direct` — 7.88 s (~50.7 IOPS). Контроллер тут не при чём: вероятная причина — btrfs фиксирует транзакцию на каждую синхронную запись, и это узкое место срабатывает раньше лимита (трассировкой не проверялось). Это самостоятельный пункт «Ошибок», а не часть пункта про leaf.
> 10. **Мелочи в тексте.** `dd if=/dev/zero of=...` пишет, а не читает блоки. `oflag=dsynk` — опечатка, правильно `dsync`. Строка `sudo journalctl` в блоке с `systemd-run` продублирована без приглашения — при копировании выполнится дважды.
> 11. **Поправка к «Как работает».** В v1 контроллеры привязывались не к процессам, а к иерархиям: каждая иерархия — один или несколько контроллеров, а процесс в каждой иерархии состоит ровно в одной группе. Поэтому `/proc/self/cgroup` в v1 показывает строку на каждую иерархию (`ID:контроллеры:путь`), а в v2 — одну строку `0::/путь`.

## Источники

> [!note] Добавлено агентом
> Список собран при разборе практики; ссылки проверены 2026-11-19.

- [x] [cgroup2: IO controller](https://facebookmicrosites.github.io/cgroup2/docs/io-controller.html) — интерфейсы `io.max`, `io.stat`, `io.latency`, bursts и стратегии target.
- [x] [Control Group v2](https://docs.kernel.org/admin-guide/cgroup-v2.html) — «Resource Distribution Models → Limits» (перекоммит лимитов) и «IO» (`io.max` на non-root cgroups, temporary bursts).
- [ ]  [systemd.resource-control(5)](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) — `IOWriteIOPSMax=`: физическое устройство, не партиция; `CPUQuota=` → `cpu.max`.
- [ ] [systemd-run(1)](https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html) — `--collect`.

## Связи

> [!check] Проверено
> - Дата: 2026-11-19
> - Окружение: Arch Linux; kernel 7.3.4-arch1-2; systemd 262 (262.2-1-arch); cgroup v2 (cgroup2fs, unified)
> - Источники: [cgroup2: IO controller](https://facebookmicrosites.github.io/cgroup2/docs/io-controller.html); [Control Group v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
> - Проверенные команды: `systemctl --version`; `uname -r`; `stat -fc %T /sys/fs/cgroup`; `lsblk`; `cat /sys/fs/cgroup/cgroup.controllers`; `cat /sys/fs/cgroup/cgroup.subtree_control`; `cat /sys/fs/cgroup/user.slice/cgroup.subtree_control`; `ls -l /sys/fs/cgroup/system.slice/io.max`; `journalctl -u cgio-b -u cgio2`; `man systemd.resource-control`; `man systemd-run`; `man 7 cgroups`
> - Не проверено: `io.latency` в лабе не запускался — только статья; прямая запись `8:2` в `io.max` не выполнялась — по коду ядра v6.12 `blkg_conf_open_bdev()` отвергает партиции (`-ENODEV`), systemd резолвит до целого диска; точное время чтения `io.stat` не замерялось, поэтому причина `wios=5` — снимок, а не измерение; величина burst без blktrace не доказана (арифметика ~6 IO); причина `dsync` (commit-per-write в btrfs) — гипотеза; лимит на промежуточном узле с трафиком не запускался — подтверждён исходниками blk-throttle; падающий юнит без `--collect` не воспроизводился
