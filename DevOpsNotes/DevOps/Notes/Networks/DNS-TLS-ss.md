---
type: lab
status: growing
topic: networks
difficulty: 3
created: 2026-11-11
review_at: 2026-12-03
verified: true
last_verified: 2026-11-18
tags:
  - devops
  - networks
  - lab
---
# Лаба: DNS, TLS и сокеты — `dig`, `curl`, `openssl`, `ss`

> [!info] Цель
> Собрать доказательства по практике P1–P5 квиза 7–8: увидеть делегирование DNS своими глазами, проверить DNSSEC валидатором, разобрать TLS-хендшейк и цепочку сертификатов, прочитать состояния сокетов.
> Вопросы квиза — [[Квиз 7–8|Квиз 7–8]].

> [!note] Добавлено агентом
> Скелет лабораторной: команды, чек-листы наблюдений и критерии. Выводы и raw-вывод заполняет пользователь.

**Окружение:** Arch Linux; `dig` 9.20.30; `curl` 8.23.0 (HTTP2, HTTP3); `OpenSSL` 4.1.0; `iproute2` 7.3.0. Все команды read-only: только запросы и чтение состояния, изменений в системе нет.

**Бюджет времени:** ~60–70 мин (10–15 мин на пункт).

**Правило записи:** на каждый пункт — команда, 5–10 строк вывода, 3–6 предложений разбора, источник. Без вывода ответ не принимается.
## P1. `dig +trace`: путь делегирования

```bash
dig +trace example.com
dig +trace +nodnssec example.com
```

Вывод:

```text 
❯ dig +trace edu.vsu.ru

; <<>> DiG 9.20.30 <<>> +trace edu.vsu.ru
;; global options: +cmd
.			3054	IN	NS	h.root-servers.net.
.			3054	IN	NS	d.root-servers.net.
.			3054	IN	NS	k.root-servers.net.
.			3054	IN	NS	i.root-servers.net.
.			3054	IN	NS	e.root-servers.net.
.			3054	IN	NS	f.root-servers.net.
.			3054	IN	NS	b.root-servers.net.
.			3054	IN	NS	j.root-servers.net.
.			3054	IN	NS	a.root-servers.net.
.			3054	IN	NS	g.root-servers.net.
.			3054	IN	NS	m.root-servers.net.
.			3054	IN	NS	l.root-servers.net.
.			3054	IN	NS	c.root-servers.net.
;; Received 811 bytes from 192.168.0.1#53(192.168.0.1) in 0 ms

;; UDP setup with 2001:dc3::35#53(2001:dc3::35) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:dc3::35#53(2001:dc3::35) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:dc3::35#53(2001:dc3::35) for edu.vsu.ru failed: network unreachable.
ru.			172800	IN	NS	a.dns.ripn.net.
ru.			172800	IN	NS	d.dns.ripn.net.
ru.			172800	IN	NS	f.dns.ripn.net.
ru.			172800	IN	NS	b.dns.ripn.net.
ru.			172800	IN	NS	e.dns.ripn.net.
ru.			172800	IN	NS	c.tld-servers.ru.
ru.			86400	IN	DS	26734 8 2 C48BE23D7998AFA2EF0993609413E58BC7EE9E356642A7182F2C3EA3 21FA9911
ru.			86400	IN	RRSIG	DS 8 1 86400 20261124050000 20261111040000 8763 . cA7inCksbDvSJz0wNw4UGEpkzNYIjZhKIu7IdfiAgy4RzXGoml7nGwii 6B10ccp0CzCD8Jtq4oBN29yBhyhJypycGEH9na9MRumYxGhM5lQ7ix3Q G2pMWuTuen8kFlbKgnWmliuHjqOoFe9wF9tJndh20Kj4CL3w/FQ92eDt rrfGegGgFrjxKSNka0xoIQW+RmGCdnJeXHpJGDYpSB4p5OPkJgJH1e4g mr69S3+fJuixsQr1cWu7o81r8r9Wa5M7rGMYT+Y/ybDK6ZYfaUqjAmhv yR/XU4xtAWI7z0xs7MlaluoYsFK0qsVPP4EI9cdyfVa9tZwWuijfMH28 wVux3g==
;; Received 758 bytes from 198.41.0.4#53(a.root-servers.net) in 48 ms

;; UDP setup with 2001:678:14:0:193:232:156:17#53(2001:678:14:0:193:232:156:17) for edu.vsu.ru failed: network unreachable.
vsu.ru.			345600	IN	NS	ns.vsu.ru.
vsu.ru.			345600	IN	NS	ns1.vsu.ru.
vsu.ru.			345600	IN	DS	17668 13 2 779D8C8527BE0A545CBBEC81108848A206AADDD0EAC2BBFDC3AB0DD1 75AF8B5D
vsu.ru.			345600	IN	RRSIG	DS 8 2 345600 20261118052225 20261007181640 56460 ru. A9RAIEDL1DAcO1cZdlPu8DEcjWUeXBjdeIUgSbyD/5Se3+lDuP6Xcw9N z/mZkaHfjrIPK/JYg+txDP0Wwak9OTsahFh1x5mqnLp4siy3OCoZp31J o7lOkU3EpLhivj1u3+F2GMD4hU+G6LAsAws1wj9WXZjsoRGNdKDvNjPP rI0=
;; Received 372 bytes from 193.232.142.17#53(e.dns.ripn.net) in 74 ms

edu.vsu.ru.		86400	IN	A	62.76.169.30
edu.vsu.ru.		86400	IN	RRSIG	A 13 3 86400 20261121181632 20261107164632 17668 vsu.ru. zTX+a0w+V2ePur8mEM/A1k0FlOrTq1d5d9mQsc15aQxMf7SmdpJhrWOB +XTzkEktwESPuQLNXxvsNLVVJK/YfQ==
;; Received 185 bytes from 62.76.168.61#53(ns1.vsu.ru) in 17 ms
```

```text
❯ dig +trace +nodnssec edu.vsu.ru

; <<>> DiG 9.20.30 <<>> +trace +nodnssec edu.vsu.ru
;; global options: +cmd
.			1157	IN	NS	i.root-servers.net.
.			1157	IN	NS	f.root-servers.net.
.			1157	IN	NS	d.root-servers.net.
.			1157	IN	NS	g.root-servers.net.
.			1157	IN	NS	l.root-servers.net.
.			1157	IN	NS	k.root-servers.net.
.			1157	IN	NS	a.root-servers.net.
.			1157	IN	NS	b.root-servers.net.
.			1157	IN	NS	h.root-servers.net.
.			1157	IN	NS	m.root-servers.net.
.			1157	IN	NS	c.root-servers.net.
.			1157	IN	NS	e.root-servers.net.
.			1157	IN	NS	j.root-servers.net.
;; Received 811 bytes from 192.168.0.1#53(192.168.0.1) in 1 ms

;; UDP setup with 2001:500:12::d0d#53(2001:500:12::d0d) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:500:12::d0d#53(2001:500:12::d0d) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:500:12::d0d#53(2001:500:12::d0d) for edu.vsu.ru failed: network unreachable.
ru.			172800	IN	NS	a.dns.ripn.net.
ru.			172800	IN	NS	b.dns.ripn.net.
ru.			172800	IN	NS	c.tld-servers.ru.
ru.			172800	IN	NS	d.dns.ripn.net.
ru.			172800	IN	NS	e.dns.ripn.net.
ru.			172800	IN	NS	f.dns.ripn.net.
;; Received 423 bytes from 192.203.230.10#53(e.root-servers.net) in 10 ms

vsu.ru.			345600	IN	NS	ns.vsu.ru.
vsu.ru.			345600	IN	NS	ns1.vsu.ru.
;; Received 162 bytes from 194.190.124.17#53(d.dns.ripn.net) in 49 ms

edu.vsu.ru.		86400	IN	A	62.76.169.30
;; Received 83 bytes from 62.76.169.7#53(ns.vsu.ru) in 19 ms
```

```text
❯ dig +trace +comments edu.vsu.ru

; <<>> DiG 9.20.30 <<>> +trace +comments edu.vsu.ru
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 9470
;; flags: qr rd ra; QUERY: 1, ANSWER: 13, AUTHORITY: 0, ADDITIONAL: 27

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 4096
;; ANSWER SECTION:
.			2966	IN	NS	m.root-servers.net.
.			2966	IN	NS	g.root-servers.net.
.			2966	IN	NS	i.root-servers.net.
.			2966	IN	NS	a.root-servers.net.
.			2966	IN	NS	h.root-servers.net.
.			2966	IN	NS	d.root-servers.net.
.			2966	IN	NS	k.root-servers.net.
.			2966	IN	NS	c.root-servers.net.
.			2966	IN	NS	e.root-servers.net.
.			2966	IN	NS	j.root-servers.net.
.			2966	IN	NS	l.root-servers.net.
.			2966	IN	NS	f.root-servers.net.
.			2966	IN	NS	b.root-servers.net.

;; Received 811 bytes from 192.168.0.1#53(192.168.0.1) in 2 ms

;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 3496
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 8, ADDITIONAL: 13

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; AUTHORITY SECTION:
ru.			172800	IN	NS	b.dns.ripn.net.
ru.			172800	IN	NS	e.dns.ripn.net.
ru.			172800	IN	NS	d.dns.ripn.net.
ru.			172800	IN	NS	a.dns.ripn.net.
ru.			172800	IN	NS	f.dns.ripn.net.
ru.			172800	IN	NS	c.tld-servers.ru.
ru.			86400	IN	DS	26734 8 2 C48BE23D7998AFA2EF0993609413E58BC7EE9E356642A7182F2C3EA3 21FA9911
ru.			86400	IN	RRSIG	DS 8 1 86400 20261126050000 20261113040000 8763 . BpQIgAXW+sYKlcEkMz8YDrpQYbLuJXAwqbou4gKYEju3rbP6t/ZdvuNF YKjbYa+inCdteZvaMd4YbWyvRoBNeeW3WmQ+wmfHBXhw+4VKUgBZyNCY lR0h7J7kqgFjyHKgHVgJ78ZpxUVZ9wX1r4JXFUpNxIsVWakR18QMPV8l MQ0aZUNgAUXfxwH7fHOBNVQ06FsVtxCVdvhU9SvtkNeBPRu2tiVqIoAq 5ZU/bdgAGyzvkBgPpsNF7gGlFFMT9KTd75G4rlNObDUX3WuveORItsvi W8M1NtHdnxiEo7PsB64TjH06ICL/eyJpJyS0qm92ht4F8Usm8hHWlMDF u9UxTw==

;; Received 758 bytes from 193.0.14.129#53(k.root-servers.net) in 39 ms

;; UDP setup with 2001:678:16:0:194:85:252:62#53(2001:678:16:0:194:85:252:62) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:678:16:0:194:85:252:62#53(2001:678:16:0:194:85:252:62) for edu.vsu.ru failed: network unreachable.
;; no servers could be reached
;; UDP setup with 2001:678:16:0:194:85:252:62#53(2001:678:16:0:194:85:252:62) for edu.vsu.ru failed: network unreachable.
;; UDP setup with 2a09:bd00:1:0:194:190:122:17#53(2a09:bd00:1:0:194:190:122:17) for edu.vsu.ru failed: network unreachable.
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 30061
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 4, ADDITIONAL: 5

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; AUTHORITY SECTION:
vsu.ru.			345600	IN	NS	ns.vsu.ru.
vsu.ru.			345600	IN	NS	ns1.vsu.ru.
vsu.ru.			345600	IN	DS	17668 13 2 779D8C8527BE0A545CBBEC81108848A206AADDD0EAC2BBFDC3AB0DD1 75AF8B5D
vsu.ru.			345600	IN	RRSIG	DS 8 2 345600 20261223071758 20261112061637 56460 ru. Q7HrHD4NgV5BgGdIncRoqn0ddcRpsdllNXGvsJnLCg1ZcRoIkgPb2Z3d 6x9mdttBhoj8k1k2E7W90oHt16kef95uW6jHLFzRmShMXTIqTV4so77G VJILEGpqA5Gmx4tmRQnM9qFIcnIlI+rzHy7PA8qAvBYnWowL/LYJ+UkQ 28s=

;; Received 372 bytes from 194.190.122.17#53(c.tld-servers.ru) in 10 ms

;; UDP setup with 2001:67c:418:2010::61#53(2001:67c:418:2010::61) for edu.vsu.ru failed: network unreachable.
;; BADCOOKIE, retrying.
;; UDP setup with 2001:67c:418:2010::61#53(2001:67c:418:2010::61) for edu.vsu.ru failed: network unreachable.
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 36042
;; flags: qr aa; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
; COOKIE: 700c332e08dd7ff3010000006af6b4bca01546eaf8600bf3 (good)
;; ANSWER SECTION:
edu.vsu.ru.		86400	IN	A	62.76.169.30
edu.vsu.ru.		86400	IN	RRSIG	A 13 3 86400 20261121181632 20261107164632 17668 vsu.ru. zTX+a0w+V2ePur8mEM/A1k0FlOrTq1d5d9mQsc15aQxMf7SmdpJhrWOB +XTzkEktwESPuQLNXxvsNLVVJK/YfQ==

;; Received 185 bytes from 62.76.168.61#53(ns1.vsu.ru) in 18 ms
```
**Что зафиксировать:**

- [ ] Первый блок: откуда пришёл ответ (локальный resolver `192.168.0.1`) и какие флаги — есть ли `aa`.
- [ ] Второй блок: IP корневого сервера, что в `AUTHORITY` (NS зоны `com.`), есть ли `DS`/`RRSIG`.
- [ ] Третий блок: IP сервера `.com`, что в `AUTHORITY` (NS `example.com.`), есть ли glue.
- [ ] Четвёртый блок: IP авторитетного NS, флаги (`qr aa`), TTL ответа.
- [ ] Строки `;; Received ... from <ip>#53(<name>)` — по ним строится таблица шагов.
- [ ] Чем `+trace` отличается от обычного `dig example.com` (кто делает итерацию, есть ли `aa`, сколько ответов).
- [ ] Почему в выводе встречается `network unreachable` и не ломает ли это резолвинг.

**Таблица шагов:**
Второй прогон

| Шаг | Сервер (IP)    | Что вернул                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Флаги    | `aa` |
| --- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ---- |
| 0   | 192.168.0.1    | . 1157 IN NS i.root-servers.net.<br><br>. 1157 IN NS f.root-servers.net.<br><br>. 1157 IN NS d.root-servers.net.<br><br>. 1157 IN NS g.root-servers.net.<br><br>. 1157 IN NS l.root-servers.net.<br><br>. 1157 IN NS k.root-servers.net.<br><br>. 1157 IN NS a.root-servers.net.<br><br>. 1157 IN NS b.root-servers.net.<br><br>. 1157 IN NS h.root-servers.net.<br><br>. 1157 IN NS m.root-servers.net.<br><br>. 1157 IN NS c.root-servers.net.<br><br>. 1157 IN NS e.root-servers.net.<br><br>. 1157 IN NS j.root-servers.net. | qr rd ra | -    |
| 1   | 192.203.230.10 | ru. 172800 IN NS a.dns.ripn.net.<br><br>ru. 172800 IN NS b.dns.ripn.net.<br><br>ru. 172800 IN NS c.tld-servers.ru.<br><br>ru. 172800 IN NS d.dns.ripn.net.<br><br>ru. 172800 IN NS e.dns.ripn.net.<br><br>ru. 172800 IN NS f.dns.ripn.net.                                                                                                                                                                                                                                                                                       | qr       | -    |
| 2   | 194.190.124.17 | <br>vsu.ru. 345600 IN NS ns.vsu.ru.<br><br>vsu.ru. 345600 IN NS ns1.vsu.ru.                                                                                                                                                                                                                                                                                                                                                                                                                                                      | qr       | -    |
| 3   | 62.76.169.7    | edu.vsu.ru. 86400 IN A 62.76.169.30                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | qr aa    | +    |


**Вывод (3–6 предложений):

При попытке получить ip некоторого DNS`а, он запрашивает у рекурентного распознавателя, тот выполняет итеративный поиск (в нашем случае этим занимается dig), для нашего случая запрос на edu.vsu.ru. Он первым делом он опросил ip нескольких корневых серверов в своем списке, один из них (e.root-servers.net) выдал адрес сервера доменна ответственного за .ru и так далее пока не достиг конечного искомого домена. В случае же dnssec наши возвращенные запросы подписаны anchore доверенным доменном, а также с сигнатурой RRSIG, которая представляет собой подпись RRset закрытым zsk (zone signing key), также присутствует dnskey rrset подписанный ksk (key signing key) (пара закрытых и открытых ключей, которые подписывают DNSKEY, RRSET, ссылка на открытый ключ ksk как раз и есть DS (delegation signer) - это хеш публичного ключа предоставленного родителем).
`aa` (Athoritive Answer)- это показатель того, что запись конечная (тоесть это авторитетный сервер для данного домена)
[stackoverflow](https://serverfault.com/questions/729025/what-are-all-the-flags-in-a-dig-response)
```text
I am using [RFC 1035](http://www.ietf.org/rfc/rfc1035.txt) as source, keeping to the sequence from there, regardless if you already mentioned it in your question.

- QR specifies whether this message is a query (0), or a response (1)
- OPCODE A four bit field, only valid values: 0,1,2
- AA Authoritative Answer
- TC TrunCation (truncated due to length greater than that permitted on the transmission channel)
- RD Recursion Desired
- RA Recursion Available
- Z Reserved for future use. Must be zero

There were two more DNSSEC-related flags introduced in [RFC 4035](https://www.ietf.org/rfc/rfc4035.txt):

- CD (Checking Disabled): indicates a security-aware resolver should disable signature validation (that is, not check DNSSEC records)
- AD (Authentic Data): indicates the resolver believes the responses to be authentic - that is, validated by DNSSEC
```

**Источник:** `man dig`; книга, 7.1.2, 7.1.6.

## P2. `dig +dnssec`: кто валидирует

```bash
dig +dnssec cloudflare.com
dig +dnssec @1.1.1.1 cloudflare.com
dig +dnssec @1.1.1.1 cloudflare.com DNSKEY
dig +dnssec @1.1.1.1 DS cloudflare.com
dig +dnssec @1.1.1.1 dnssec-failed.org
dig +dnssec +cd @1.1.1.1 dnssec-failed.org
```

Вывод:
```text
❯ dig +dnssec +all cloudflare.com

; <<>> DiG 9.20.30 <<>> +dnssec +all cloudflare.com
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 63341
;; flags: qr rd ra; QUERY: 1, ANSWER: 2, AUTHORITY: 13, ADDITIONAL: 27

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 4096
;; QUESTION SECTION:
;cloudflare.com.			IN	A

;; ANSWER SECTION:
cloudflare.com.		199	IN	A	104.16.132.229
cloudflare.com.		199	IN	A	104.16.133.229

;; AUTHORITY SECTION:
com.			160517	IN	NS	f.gtld-servers.net.
com.			160517	IN	NS	g.gtld-servers.net.
com.			160517	IN	NS	c.gtld-servers.net.
com.			160517	IN	NS	j.gtld-servers.net.
com.			160517	IN	NS	a.gtld-servers.net.
com.			160517	IN	NS	h.gtld-servers.net.
com.			160517	IN	NS	d.gtld-servers.net.
com.			160517	IN	NS	m.gtld-servers.net.
com.			160517	IN	NS	b.gtld-servers.net.
com.			160517	IN	NS	l.gtld-servers.net.
com.			160517	IN	NS	i.gtld-servers.net.
com.			160517	IN	NS	k.gtld-servers.net.
com.			160517	IN	NS	e.gtld-servers.net.

;; ADDITIONAL SECTION:
l.gtld-servers.net.	5321	IN	A	192.41.162.30
l.gtld-servers.net.	2551	IN	AAAA	2001:500:d937::30
j.gtld-servers.net.	2253	IN	A	192.48.79.30
j.gtld-servers.net.	8619	IN	AAAA	2001:502:7094::30
h.gtld-servers.net.	2507	IN	A	192.54.112.30
h.gtld-servers.net.	18963	IN	AAAA	2001:502:8cc::30
d.gtld-servers.net.	1879	IN	A	192.31.80.30
d.gtld-servers.net.	9654	IN	AAAA	2001:500:856e::30
b.gtld-servers.net.	8798	IN	A	192.33.14.30
b.gtld-servers.net.	6577	IN	AAAA	2001:503:231d::2:30
f.gtld-servers.net.	15666	IN	A	192.35.51.30
f.gtld-servers.net.	10794	IN	AAAA	2001:503:d414::30
k.gtld-servers.net.	16789	IN	A	192.52.178.30
k.gtld-servers.net.	420	IN	AAAA	2001:503:d2d::30
m.gtld-servers.net.	3720	IN	A	192.55.83.30
m.gtld-servers.net.	8832	IN	AAAA	2001:501:b1f9::30
i.gtld-servers.net.	3209	IN	A	192.43.172.30
i.gtld-servers.net.	10385	IN	AAAA	2001:503:39c1::30
g.gtld-servers.net.	1007	IN	A	192.42.93.30
g.gtld-servers.net.	6668	IN	AAAA	2001:503:eea3::30
a.gtld-servers.net.	1829	IN	A	192.5.6.30
a.gtld-servers.net.	18987	IN	AAAA	2001:503:a83e::2:30
c.gtld-servers.net.	2721	IN	A	192.26.92.30
c.gtld-servers.net.	9383	IN	AAAA	2001:503:83eb::30
e.gtld-servers.net.	3067	IN	A	192.12.94.30
e.gtld-servers.net.	5835	IN	AAAA	2001:502:1ca1::30

;; Query time: 2 msec
;; SERVER: 192.168.0.1#53(192.168.0.1) (UDP)
;; WHEN: Thu Nov 12 10:05:44 MSK 2026
;; MSG SIZE  rcvd: 871
____________________________________________________
❯ dig +dnssec +all @1.1.1.1 cloudflare.com

; <<>> DiG 9.20.30 <<>> +dnssec +all @1.1.1.1 cloudflare.com
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 54737
;; flags: qr rd ra ad; QUERY: 1, ANSWER: 3, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; QUESTION SECTION:
;cloudflare.com.			IN	A

;; ANSWER SECTION:
cloudflare.com.		179	IN	A	104.16.133.229
cloudflare.com.		179	IN	A	104.16.132.229
cloudflare.com.		179	IN	RRSIG	A 13 2 300 20261113080513 20261111060513 34505 cloudflare.com. j/OAtwrw4719opjKnE9bPEqydbcfjl3R/B/00jdd6EOAqSCOP4hm9h3Z I4YggsAyn3GZZUsVVnBK7YGM2vD18Q==

;; Query time: 9 msec
;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
;; WHEN: Thu Nov 12 10:07:27 MSK 2026
;; MSG SIZE  rcvd: 185
___________________________________________
❯ dig +dnssec @1.1.1.1 cloudflare.com DNSKEY

; <<>> DiG 9.20.30 <<>> +dnssec @1.1.1.1 cloudflare.com DNSKEY
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 25
;; flags: qr rd ra ad; QUERY: 1, ANSWER: 3, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; QUESTION SECTION:
;cloudflare.com.			IN	DNSKEY

;; ANSWER SECTION:
cloudflare.com.		931	IN	DNSKEY	256 3 13 oJMRESz5E4gYzS/q6XDrvU1qMPYIjCWzJaOau8XNEZeqCYKD5ar0IRd8 KqXXFJkqmVfRvMGPmM1x8fGAa2XhSA==
cloudflare.com.		931	IN	DNSKEY	257 3 13 mdsswUyr3DPW132mOi8V9xESWE8jTo0dxCjjnopKl+GqJxpVXckHAeF+ KkxLbxILfDLUT0rAK9iUzy1L53eKGQ==
cloudflare.com.		931	IN	RRSIG	DNSKEY 13 2 3600 20270106045540 20261106045540 2371 cloudflare.com. YLZri1lt/iM28cGKrBsG0Pzssde+2WVku4L+Sz7XSQxnC3eMFveZo8o9 KBsbMNFyzzzqdDyTnIo9t7eUAKGleg==

;; Query time: 13 msec
;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
;; WHEN: Thu Nov 12 10:08:11 MSK 2026
;; MSG SIZE  rcvd: 313

❯ dig +dnssec @1.1.1.1 DS cloudflare.com

; <<>> DiG 9.20.30 <<>> +dnssec @1.1.1.1 DS cloudflare.com
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 42732
;; flags: qr rd ra ad; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; QUESTION SECTION:
;cloudflare.com.			IN	DS

;; ANSWER SECTION:
cloudflare.com.		86400	IN	DS	2371 13 2 32996839A6D808AFE3EB4A795A0E6A7A39A76FC52FF228B22B76F6D6 3826F2B9
cloudflare.com.		86400	IN	RRSIG	DS 13 2 86400 20261117010022 20261109235022 65344 com. yLDMhshAHTZ7jYYq8HQugWvmiFEMIW/fn6hbwTU7HVUOT1GP1xHIwMTB zMwnVtDLWB+ry8w3SHvxq8MMyBalXQ==

;; Query time: 32 msec
;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
;; WHEN: Thu Nov 12 10:14:56 MSK 2026
;; MSG SIZE  rcvd: 190
_____________________________________________
❯ dig +dnssec @1.1.1.1 dnssec-failed.org

; <<>> DiG 9.20.30 <<>> +dnssec @1.1.1.1 dnssec-failed.org
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: SERVFAIL, id: 35912
;; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; QUESTION SECTION:
;dnssec-failed.org.		IN	A

;; Query time: 9 msec
;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
;; WHEN: Thu Nov 12 10:15:40 MSK 2026
;; MSG SIZE  rcvd: 46
______________________________________________

❯ dig +dnssec +cdflag @1.1.1.1 dnssec-failed.org

; <<>> DiG 9.20.30 <<>> +dnssec +cdflag @1.1.1.1 dnssec-failed.org
; (1 server found)
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 3324
;; flags: qr rd ra cd; QUERY: 1, ANSWER: 2, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags: do; udp: 1232
;; QUESTION SECTION:
;dnssec-failed.org.		IN	A

;; ANSWER SECTION:
dnssec-failed.org.	49	IN	A	96.99.227.255
dnssec-failed.org.	49	IN	RRSIG	A 13 2 300 20261119015706 20261111225206 32784 dnssec-failed.org. LnmLDawUQqppXtgSDzvakmpKLTxJ0PUMl2Ckna47Ulxy4SLPUMD4V2Gp u7SgEjwgH3dpOG2DwZEmt3UmR1tPZg==

;; Query time: 10 msec
;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)
;; WHEN: Thu Nov 12 19:49:48 MSK 2026
;; MSG SIZE  rcvd: 175
```
**Что зафиксировать:**

- [ ] OPT PSEUDOSECTION: выставлен ли `flags: do` в ответе локального resolver'а и в ответе `1.1.1.1`.
- [ ] Флаги заголовка: есть ли `ad`; у кого.
- [ ] `RRSIG`: поле type covered, algorithm, key tag, inception/expiration.
- [ ] `DNSKEY`: flags `256` (ZSK) vs `257` (KSK), algorithm, key tag.
- [ ] `DS`: digest type, key tag — совпадает ли с key tag KSK.
- [ ] `dnssec-failed.org`: `SERVFAIL` против `NOERROR` с `+cd`; что это доказывает про валидацию.
- [ ] Почему `dig +dnssec` сам не валидирует и при чём тут `delv`.

**Сравнение (заполнить):**

| Resolver    | `do` в OPT | `ad` | RRSIG в ответе |
| ----------- | ---------- | ---- | -------------- |
| 192.168.0.1 | -          | -    | -              |
| 1.1.1.1     | +          | +    | +              |

**Вывод (3–6 предложений):**
Локальный резолвер не использовал в моем случае dnssec, в то время как 1.1.1.1 (cloudflare) да. Что интересно валидирует сам рекурсивный распознаватель, а оконечная станция получает лишь конечный ответ от него. Тоесть мы в сети можем даже не знать идет запрос по DNSSEC или без него. При запуске dnssec-failed.org без флага +cdflag он не найдет запись, поскольку подпись не пройдет проверку резолвера, возможно там просто неправильно предоставляется либо ksk либо zsk одно из этих груп rrset неправильное.
Cloudflare при запросе `dig +dnssec @1.1.1.1 cloudflare.com DNSKEY`
вернул свой `256` (ZSK) vs `257` (KSK).
```text
cloudflare.com.		931	IN	DNSKEY	256 3 13 oJMRESz5E4gYzS/q6XDrvU1qMPYIjCWzJaOau8XNEZeqCYKD5ar0IRd8 KqXXFJkqmVfRvMGPmM1x8fGAa2XhSA==
cloudflare.com.		931	IN	DNSKEY	257 3 13 mdsswUyr3DPW132mOi8V9xESWE8jTo0dxCjjnopKl+GqJxpVXckHAeF+ KkxLbxILfDLUT0rAK9iUzy1L53eKGQ==
cloudflare.com.		931	IN	RRSIG	DNSKEY 13 2 3600 20270106045540 20261106045540 2371 cloudflare.com. YLZri1lt/iM28cGKrBsG0Pzssde+2WVku4L+Sz7XSQxnC3eMFveZo8o9 KBsbMNFyzzzqdDyTnIo9t7eUAKGleg==
```
Также `DS key tag 2371 = KSK 257; RRSIG A key tag 34505 = ZSK 256` в моем случае 


**Источник:** `man dig`, `man delv`; RFC 4033, RFC 4034 §3, RFC 4035 §3.2.3, RFC 6840 §5.8.

## P3. `curl -vI`: HTTP и TLS в одном выводе

```bash
curl -vI https://example.com
curl -vI --http1.1 https://example.com
curl -sI https://example.com
curl --http3 -I https://cloudflare.com   # если UDP/443 не блокируется
```

```text

❯ curl -vI https://edu.vsu.ru
*   Trying 62.76.169.30:443...
* Host edu.vsu.ru:443 was resolved.
* IPv6: 2001:67c:418:2020::30
* IPv4: 62.76.169.30
* ALPN: curl offers h2,http/1.1
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* SSL Trust Anchors:
*   CAfile: /etc/ssl/certs/ca-certificates.crt
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.3 (IN), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (IN), TLS handshake, Encrypted Extensions (8):
* TLSv1.3 (IN), TLS handshake, Certificate (11):
* TLSv1.3 (IN), TLS handshake, CERT verify (15):
* TLSv1.3 (IN), TLS handshake, Finished (20):
* TLSv1.3 (OUT), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / x25519 / id-ecPublicKey
* ALPN: server accepted h2
* Server certificate:
*   subject: CN=edu.vsu.ru
*   start date: Nov 10 01:56:56 2026 GMT
*   expire date: Feb  8 01:56:55 2027 GMT
*   issuer: C=US; O=Let's Encrypt; CN=YE1
*   Certificate level 0: Public key type EC/prime256v1 (256/128 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 1: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 2: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 3: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   subjectAltName: "edu.vsu.ru" matches cert's "edu.vsu.ru"
* OpenSSL verify result: 0
* SSL certificate verified via OpenSSL.
* Established connection to edu.vsu.ru (62.76.169.30 port 443) from 192.168.0.102 port 57904 
* using HTTP/2
* [HTTP/2] [1] OPENED stream for https://edu.vsu.ru/
* [HTTP/2] [1] [:method: HEAD]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: edu.vsu.ru]
* [HTTP/2] [1] [:path: /]
* [HTTP/2] [1] [user-agent: curl/8.23.0]
* [HTTP/2] [1] [accept: */*]
> HEAD / HTTP/2
> Host: edu.vsu.ru
> User-Agent: curl/8.23.0
> Accept: */*
> 
* Request completely sent off
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
< HTTP/2 200 
HTTP/2 200 
< server: nginx
server: nginx
< date: Thu, 12 Nov 2026 07:53:24 GMT
date: Thu, 12 Nov 2026 07:53:24 GMT
< content-type: text/html; charset=utf-8
content-type: text/html; charset=utf-8
< vary: Accept-Encoding
vary: Accept-Encoding
< vary: Accept-Encoding
vary: Accept-Encoding
< set-cookie: MoodleSession=<bruh>; path=/; secure set-cookie: MoodleSession=<bruh>; path=/; secure
< content-language: ru
content-language: ru
< content-script-type: text/javascript
content-script-type: text/javascript
< content-style-type: text/css
content-style-type: text/css
< x-ua-compatible: IE=edge
x-ua-compatible: IE=edge
< cache-control: no-store, no-cache, must-revalidate, no-transformvim
cache-control: no-store, no-cache, must-revalidate, no-transform
< pragma: no-cache
pragma: no-cache
< expires: Mon, 20 Aug 1969 09:23:00 GMT
expires: Mon, 20 Aug 1969 09:23:00 GMT
< last-modified: Thu, 12 Nov 2026 07:53:24 GMT
last-modified: Thu, 12 Nov 2026 07:53:24 GMT
< accept-ranges: none
accept-ranges: none
< x-rt: 0.119
x-rt: 0.119
< x-urt: -
x-urt: -
< x-up: 10.19.5.42:9000
x-up: 10.19.5.42:9000
< strict-transport-security: max-age=315360000; includeSubDomains
strict-transport-security: max-age=315360000; includeSubDomains
< x-content-type-options: nosniff
x-content-type-options: nosniff
< x-frame-options: same-origin
x-frame-options: same-origin
< 

* Connection #0 to host edu.vsu.ru:443 left intact
_______________________________________

❯ curl -vI --http3-only https://edu.vsu.ru
*   Trying [2001:67c:418:2020::30]:443...
* Immediate connect fail for 2001:67c:418:2020::30: Network is unreachable
* Host edu.vsu.ru:443 was resolved.
* IPv6: 2001:67c:418:2020::30
* IPv4: 62.76.169.30
*   Trying 62.76.169.30:443...
* SSL Trust Anchors:
*   CAfile: /etc/ssl/certs/ca-certificates.crt
* ngtcp2_conn_handle_expiry returned error: ERR_HANDSHAKE_TIMEOUT
* Failed to connect to edu.vsu.ru:443 after 10006 ms: Failed sending data to the peer
* closing connection #0
curl: (55) Failed to connect to edu.vsu.ru:443 after 10006 ms: Failed sending data to the peer
________________________________________
❯ curl -vG https://edu.vsu.ru
* Host edu.vsu.ru:443 was resolved.
* IPv6: 2001:67c:418:2020::30
* IPv4: 62.76.169.30
*   Trying [2001:67c:418:2020::30]:443...
* Immediate connect fail for 2001:67c:418:2020::30: Network is unreachable
* connect to 2001:67c:418:2020::30 port 443 from :: port 0 failed: Network is unreachable
*   Trying 62.76.169.30:443...
* ALPN: curl offers h2,http/1.1
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* SSL Trust Anchors:
*   CAfile: /etc/ssl/certs/ca-certificates.crt
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.3 (IN), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (IN), TLS handshake, Encrypted Extensions (8):
* TLSv1.3 (IN), TLS handshake, Certificate (11):
* TLSv1.3 (IN), TLS handshake, CERT verify (15):
* TLSv1.3 (IN), TLS handshake, Finished (20):
* TLSv1.3 (OUT), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / x25519 / id-ecPublicKey
* ALPN: server accepted h2
* Server certificate:
*   subject: CN=edu.vsu.ru
*   start date: Nov 10 01:56:56 2026 GMT
*   expire date: Feb  8 01:56:55 2027 GMT
*   issuer: C=US; O=Let's Encrypt; CN=YE1
*   Certificate level 0: Public key type EC/prime256v1 (256/128 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 1: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 2: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 3: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   subjectAltName: "edu.vsu.ru" matches cert's "edu.vsu.ru"
* OpenSSL verify result: 0
* SSL certificate verified via OpenSSL.
* Established connection to edu.vsu.ru (62.76.169.30 port 443) from 192.168.0.102 port 54898 
* using HTTP/2
* [HTTP/2] [1] OPENED stream for https://edu.vsu.ru/
* [HTTP/2] [1] [:method: GET]
* [HTTP/2] [1] [:scheme: https]
* [HTTP/2] [1] [:authority: edu.vsu.ru]
* [HTTP/2] [1] [:path: /]
* [HTTP/2] [1] [user-agent: curl/8.23.0]
* [HTTP/2] [1] [accept: */*]
> GET / HTTP/2
> Host: edu.vsu.ru
> User-Agent: curl/8.23.0
> Accept: */*
> 
* Request completely sent off
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
< HTTP/2 200 
< server: nginx
< date: Thu, 12 Nov 2026 07:59:55 GMT
< content-type: text/html; charset=utf-8
< vary: Accept-Encoding
< vary: Accept-Encoding
< set-cookie: MoodleSession=bruh; path=/; secure
< content-language: ru
< content-script-type: text/javascript
< content-style-type: text/css
< x-ua-compatible: IE=edge
< cache-control: no-store, no-cache, must-revalidate, no-transform
< pragma: no-cache
< expires: Mon, 20 Aug 1969 09:23:00 GMT
< last-modified: Thu, 12 Nov 2026 07:59:55 GMT
< accept-ranges: none
< x-rt: 0.115
< x-urt: -
< x-up: 10.19.5.41:9000
< strict-transport-security: max-age=315360000; includeSubDomains
< x-content-type-options: nosniff
< x-frame-options: same-origin
< 
<!DOCTYPE html>
....
__________________________________
❯ curl -vI --http1.1 https://edu.vsu.ru
* Host edu.vsu.ru:443 was resolved.
* IPv6: 2001:67c:418:2020::30
* IPv4: 62.76.169.30
*   Trying [2001:67c:418:2020::30]:443...
* Immediate connect fail for 2001:67c:418:2020::30: Network is unreachable
* connect to 2001:67c:418:2020::30 port 443 from :: port 0 failed: Network is unreachable
*   Trying 62.76.169.30:443...
* ALPN: curl offers http/1.1
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* SSL Trust Anchors:
*   CAfile: /etc/ssl/certs/ca-certificates.crt
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.3 (IN), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (IN), TLS handshake, Encrypted Extensions (8):
* TLSv1.3 (IN), TLS handshake, Certificate (11):
* TLSv1.3 (IN), TLS handshake, CERT verify (15):
* TLSv1.3 (IN), TLS handshake, Finished (20):
* TLSv1.3 (OUT), TLS change cipher, Change cipher spec (1):
* TLSv1.3 (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384 / x25519 / id-ecPublicKey
* ALPN: server accepted http/1.1
* Server certificate:
*   subject: CN=edu.vsu.ru
*   start date: Nov 10 01:56:56 2026 GMT
*   expire date: Feb  8 01:56:55 2027 GMT
*   issuer: C=US; O=Let's Encrypt; CN=YE1
*   Certificate level 0: Public key type EC/prime256v1 (256/128 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 1: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 2: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   Certificate level 3: Public key type EC/secp384r1 (384/192 Bits/secBits), signed using ecdsa-with-SHA384
*   subjectAltName: "edu.vsu.ru" matches cert's "edu.vsu.ru"
* OpenSSL verify result: 0
* SSL certificate verified via OpenSSL.
* Established connection to edu.vsu.ru (62.76.169.30 port 443) from 192.168.0.102 port 37656 
* using HTTP/1.x
> HEAD / HTTP/1.1
> Host: edu.vsu.ru
> User-Agent: curl/8.23.0
> Accept: */*
> 
* Request completely sent off
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
* TLSv1.3 (IN), TLS handshake, Newsession Ticket (4):
< HTTP/1.1 200 OK
HTTP/1.1 200 OK
< Server: nginx
Server: nginx
< Date: Thu, 12 Nov 2026 17:04:13 GMT
Date: Thu, 12 Nov 2026 17:04:13 GMT
< Content-Type: text/html; charset=utf-8
Content-Type: text/html; charset=utf-8
< Connection: keep-alive
Connection: keep-alive
< Vary: Accept-Encoding
Vary: Accept-Encoding
< Vary: Accept-Encoding
Vary: Accept-Encoding
< Set-Cookie: MoodleSession=bruh=bruh; path=/; secure
Set-Cookie: MoodleSession=; path=/; secure
< Content-Language: ru
Content-Language: ru
< Content-Script-Type: text/javascript
Content-Script-Type: text/javascript
< Content-Style-Type: text/css
Content-Style-Type: text/css
< X-UA-Compatible: IE=edge
X-UA-Compatible: IE=edge
< Cache-Control: no-store, no-cache, must-revalidate, no-transform
Cache-Control: no-store, no-cache, must-revalidate, no-transform
< Pragma: no-cache
Pragma: no-cache
< Expires: Mon, 20 Aug 1969 09:23:00 GMT
Expires: Mon, 20 Aug 1969 09:23:00 GMT
< Last-Modified: Thu, 12 Nov 2026 17:04:13 GMT
Last-Modified: Thu, 12 Nov 2026 17:04:13 GMT
< Accept-Ranges: none
Accept-Ranges: none
< X-RT: 0.118
X-RT: 0.118
< X-URT: -
X-URT: -
< X-UP: 10.19.5.42:9000
X-UP: 10.19.5.42:9000
< Strict-Transport-Security: max-age=315360000; includeSubDomains
Strict-Transport-Security: max-age=315360000; includeSubDomains
< X-Content-Type-Options: nosniff
X-Content-Type-Options: nosniff
< X-Frame-Options: same-origin
X-Frame-Options: same-origin
< 

* Connection #0 to host edu.vsu.ru:443 left intact

```

**Что зафиксировать:**

- [ ] Строки `*`: ALPN, версия TLS, шифр, subject/issuer сертификата, дата истечения.
- [ ] Строка запроса `>`: метод, путь, версия, заголовки `Host`/`User-Agent`/`Accept`.
- [ ] Строка ответа `<`: `HTTP/2 200` или `HTTP/1.1 200` — что означает первая строка.
- [ ] Заголовки: `server`, `content-type`, `content-length`, `cache-control`, `strict-transport-security`, `alt-svc`.
- [ ] Разница `-I` и `GET`: тело не передаётся, но заголовки те же; что будет при `405`.
- [ ] Что изменилось с `--http1.1`: соединение, ALPN, заголовки.
- [ ] Есть ли `alt-svc` с `h3` и что это обещает.

**Артефакт:** статусная строка + строка TLS + 3 заголовка.

**Вывод (3–6 предложений):**
`https://edu.vsu.ru` договорился общаться на второй версиии http а в качестве TLS использовал 3 версию. `HTTP/2 200` или `HTTP/1.1 200` — первая строка означает версию протокола и HTTP ответ. Работает на сервере nginx. На обычном text/html. Данный сайт не может работать с http.3 не принимает udp. При переходе на http1.1 ничего не поменялось с ответом (меняется ALPN (http/1.1 вместо h2) и появляется Connection: keep-alive). `alt-svc` с `h3` нет, он сообщал бы, что у сервера доступен другой порт по http.3 .

**Источник:** `man curl`; RFC 9110; RFC 9113; книга, 7.3.

## P4. `openssl s_client` + `x509`: цепочка и поля

```bash
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
openssl s_client -brief -connect example.com:443 -servername example.com </dev/null
```

```text
❯ openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
Connecting to 8.47.69.5
CONNECTED(00000003)
depth=3 C=US, O=SSL Corporation, CN=SSL.com TLS ECC Root CA 2022
verify return:1
depth=2 C=US, O=SSL Corporation, CN=SSL.com TLS Transit ECC CA R2
verify return:1
depth=1 C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
verify return:1
depth=0 CN=example.com
verify return:1
---
Certificate chain
 0 s:CN=example.com
   i:C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA256
   v:NotBefore: Sep 26 22:49:11 2026 GMT; NotAfter: Dec 25 22:56:35 2026 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
 1 s:C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
   i:C=US, O=SSL Corporation, CN=SSL.com TLS Transit ECC CA R2
   a:PKEY: EC, (prime256v1); sigalg: ecdsa-with-SHA384
   v:NotBefore: May 29 19:49:45 2025 GMT; NotAfter: May 27 19:49:44 2035 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
 2 s:C=US, O=SSL orporation, CN=SSL.com TLS Transit ECC CA R2
   i:C=US, O=SSL Corporation, CN=SSL.com TLS ECC Root CA 2022
   a:PKEY: EC, (secp384r1); sigalg: ecdsa-with-SHA384
   v:NotBefore: Oct 21 17:02:23 2022 GMT; NotAfter: Oct 17 17:02:22 2037 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
 3 s:C=US, O=SSL Corporation, CN=SSL.com TLS ECC Root CA 2022
   i:C=GB, ST=Greater Manchester, L=Salford, O=Comodo CA Limited, CN=AAA Certificate Services
   a:PKEY: EC, (secp384r1); sigalg: sha256WithRSAEncryption
   v:NotBefore: Aug  1 00:00:00 2025 GMT; NotAfter: Dec 31 23:59:59 2028 GMT
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
---
Server certificate
subject=CN=example.com
issuer=C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
---
No client certificate CA names sent
Peer signing digest: SHA256
Peer signature type: ecdsa_secp256r1_sha256
Negotiated TLS1.3 group: X25519MLKEM768
---
SSL handshake has read 3767 bytes and written 1665 bytes
Verification: OK
---
New, TLSv1.3, Cipher is TLS_AES_256_GCM_SHA384
Protocol: TLSv1.3
Server public key is 256 bit
This TLS version forbids renegotiation.
Compression: NONE
Expansion: NONE
No ALPN negotiated
Early data was not sent
Verify return code: 0 (ok)
---
ECH: NOT CONFIGURED: -103
---
DONE
❯ openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
subject=CN=example.com
issuer=C=US, O=SSL Corporation, CN=Cloudflare TLS Issuing ECC CA 3
notBefore=Sep 26 22:49:11 2026 GMT
notAfter=Dec 25 22:56:35 2026 GMT
X509v3 Subject Alternative Name: 
    DNS:example.com, DNS:*.example.com
❯ openssl s_client -connect example.com:443 -servername wrong.example </dev/null
Connecting to 8.6.112.0
CONNECTED(00000003)
80200297F57F0000:error:0A000410:SSL routines:ssl3_read_bytes:tls alert handshake failure:ssl/record/rec_layer_s3.c:910:SSL alert number 40
---
no peer certificate available
---
No client certificate CA names sent
Negotiated TLS1.3 group NID: 0
---
SSL handshake has read 7 bytes and written 1587 bytes
Verification: OK
---
New, (NONE), Cipher is (NONE)
Protocol: TLSv1.3
This TLS version forbids renegotiation.
Compression: NONE
Expansion: NONE
No ALPN negotiated
Early data was not sent
Verify return code: 0 (ok)
---
ECH: NOT CONFIGURED: -103
----------------------------------------
❯ cd /tmp/opencode
rm -f chain.txt cert*.pem untrusted.pem

openssl s_client -connect github.com:443 -servername github.com -showcerts </dev/null > chain.txt 2>/dev/null
awk '/BEGIN CERTIFICATE/{n++} n{print > ("cert" n ".pem")}' chain.txt
ls cert*.pem

for f in cert1.pem cert2.pem cert3.pem; do
  echo "=== $f"
  openssl x509 -in "$f" -noout -subject -issuer -dates
  openssl x509 -in "$f" -noout -text | grep -A2 -E 'Basic Constraints|Subject Alternative Name'
done

cat cert2.pem cert3.pem > untrusted.pem
openssl verify -show_chain -CAfile /etc/ssl/certs/ca-certificates.crt -untrusted untrusted.pem cert1.pem
------------------------------------------
openssl s_client -connect github.com:443 -servername github.com -verify_hostname wrong.example </dev/null 2>&1 | grep -E 'verify error|Verify return code'
cert1.pem  cert2.pem  cert3.pem
=== cert1.pem
subject=CN=github.com
issuer=C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication CA DV E36
notBefore=Oct 30 00:00:00 2026 GMT
notAfter=Jan 27 23:59:59 2027 GMT
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Extended Key Usage: 
--
            X509v3 Subject Alternative Name: 
                DNS:github.com, DNS:www.github.com
            CT Precertificate SCTs: 
=== cert2.pem
subject=C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication CA DV E36
issuer=C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication Root E46
notBefore=Mar 22 00:00:00 2021 GMT
notAfter=Mar 21 23:59:59 2036 GMT
            X509v3 Basic Constraints: critical
                CA:TRUE, pathlen:0
            X509v3 Extended Key Usage: 
=== cert3.pem
subject=C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication Root E46
issuer=C=US, ST=New Jersey, L=Jersey City, O=The USERTRUST Network, CN=USERTrust ECC Certification Authority
notBefore=Mar 22 00:00:00 2021 GMT
notAfter=Jan 18 23:59:59 2038 GMT
            X509v3 Basic Constraints: critical
                CA:TRUE
            X509v3 Extended Key Usage: 
cert1.pem: OK
Chain:
depth=0: CN=github.com (untrusted)
depth=1: C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication CA DV E36 (untrusted)
depth=2: C=GB, O=Sectigo Limited, CN=Sectigo Public Server Authentication Root E46
verify error:num=62:hostname mismatch
Verify return code: 62 (hostname mismatch)
```

**Что зафиксировать:**

- [ ] `Verify return code` — `0 (ok)` или ошибка; что именно проверялось.
- [ ] Цепочка: leaf → intermediate → root; сколько сертификатов в `-showcerts`.
- [ ] `subject`/`issuer` каждого; совпадает ли issuer предыдущего с subject следующего.
- [ ] Срок действия leaf; SAN (какие имена покрыты).
- [ ] Key Usage / Extended Key Usage / Basic Constraints (`CA:TRUE`).
- [ ] Чем корневой отличается от промежуточного: где хранится, кто подписал, почему браузер доверяет цепочке.
- [ ] Что будет с `-servername wrong.example` (чужой SNI) — какой сертификат вернётся.

**Артефакт:** 3 строки цепочки + `Verify return code` + SAN + дата.

**Вывод (3–6 предложений):**
#	Subject	Issuer
0	CN=example.com	Cloudflare TLS Issuing ECC CA 3
1	Cloudflare TLS Issuing ECC CA 3	SSL.com TLS Transit ECC CA R2
2	SSL.com TLS Transit ECC CA R2	SSL.com TLS ECC Root CA 2022
3	SSL.com TLS ECC Root CA 2022	Comodo AAA Certificate Services
Ошибка не наблюдалась. Что итересно один из них транзитный, а другой вообще Comodo CA Limited. subject/issuer совпадает, что логично. Серитфикат корневого уже вшит в браузер, поэтому ему можно доверять, а чем ещё отличается от промежуточного не знаю. При неправильном SNI он вернется чужой сертификат и он все равно не пройдет, но в нашем случае он просто упал еще на установлении соединения. Листом в последнем прогоне является cert1.pem. cert3.pem является trust anchor. pathlen=0 означает, то что узел не может ссылаться на другие CA, а может подписывать только листья. 


|                 | root                   | transit                                    |
| --------------- | ---------------------- | ------------------------------------------ |
| От кого подпись | самого себя (уважаемо) | root или транзит с CA (RA)                 |
| Где находится   | Вшит в браузер/ос      | На транзитном участке между конечным адрес |
| Срок хранения   | Обычно долгий          | Короче                                     |
| CA/RA           | да                     | в большинстве своем да                     |

**Источник:** `man openssl-s_client`, `man openssl-x509`; RFC 5280; книга, 8.8.

> [!note] Добавлено агентом
> Поправка к абзацу выше: `cert3.pem` — не trust anchor. Anchor — `depth=2` в выводе `verify`: самоподписанная копия `Sectigo Public Server Authentication Root E46` из `/etc/ssl/certs`, она идёт без пометки `(untrusted)`. `cert3.pem` — та же корневая сущность, но кросс-подписанная `USERTrust ECC Certification Authority`, поэтому в присланной цепочке она intermediate. Формулировка про `pathlen=0` верна: pathLenConstraint считает промежуточные CA ниже сертификата, 0 — только конечные.

## P5. `ss`: состояния и процессы

```bash
ss -tlnp
ss -tnp
ss -tanp state established
ss -s
ss -tlnp 'sport = :443'
жж```

```text
❯ ss -tlnp
State   Recv-Q  Send-Q   Local Address:Port    Peer Address:Port Process                                  
LISTEN  0       512          127.0.0.1:49374        0.0.0.0:*     users:(("opencode.exe",pid=3539,fd=8))  
LISTEN  0       4096         127.0.0.1:42001        0.0.0.0:*                    

❯ ss -tnp
State Recv-Q  Send-Q   Local Address:Port     Peer Address:Port  Process                                  
ESTAB 0       0        192.168.0.102:42724     172.64.41.4:443    users:(("firefox",pid=24978,fd=75))     
ESTAB 0       0            127.0.0.1:49374       127.0.0.1:56694  users:(("opencode.exe",pid=3539,fd=12)) 
ESTAB 0       0            127.0.0.1:56694       127.0.0.1:49374  users:(("opencode",pid=3428,fd=14))     
ESTAB 0       0            127.0.0.1:58484       127.0.0.1:49374  users:(("opencode",pid=3428,fd=17))     
ESTAB 0       0            127.0.0.1:49374       127.0.0.1:58484  users:(("opencode.exe",pid=3539,fd=14)) 
ESTAB 0       0        192.168.0.102:46696   34.107.243.93:443    users:(("firefox",pid=24978,fd=73))     
ESTAB 0       0        192.168.0.102:46712   34.107.243.93:443    users:(("firefox",pid=24978,fd=122))    
ESTAB 0       0        192.168.0.102:52362   34.120.45.220:443    users:(("firefox",pid=24978,fd=145))    
ESTAB 0       0        192.168.0.102:50210       8.6.112.0:443    users:(("firefox",pid=24978,fd=254))    

❯ ss -s
Total: 815
TCP:   11 (estab 9, closed 0, orphaned 0, timewait 0)

Transport Total     IP        IPv6
RAW	  1         0         1        
UDP	  11        8         3        
TCP	  11        11        0        
INET	  23        19        4        
FRAG	  0         0         0       

```
**Что зафиксировать:**

- [ ] Колонки: State, Recv-Q/Send-Q, Local Address:Port, Peer Address:Port, Process.
- [ ] Кто слушает `0.0.0.0:22` / `127.0.0.1:...` — разница между всеми интерфейсами и loopback.
- [ ] `LISTEN`, `ESTAB`, `TIME-WAIT`: что означает каждое и кто создаёт.
- [ ] `TIME-WAIT` — на чьей стороне, сколько длится, зачем нужен.
- [ ] `-p`: почему без root не видно чужие процессы.
- [ ] Почему `ss` предпочтительнее `netstat` (netlink vs `/proc`, скорость, объём метрик).
- [ ] Как по `Local Address:Port` и процессу понять, что сервис — HTTP/HTTPS.

**Таблица (заполнить):**

| State  | Local           | Peer      | Process                                |
| ------ | --------------- | --------- | -------------------------------------- |
| LISTEN | 127.0.0.1:49374 | 0.0.0.0:* | users:(("opencode.exe",pid=3539,fd=8)) |

**Вывод (3–6 предложений):**
Интерфейсы lo ведут обратно в систему, к примеру тот же opencode, который разворачивается в web для доступа. listen, estab, time-wait, прослушивание порта для последующего форка и присоединения к нему сокета при запросе на соединение, установленное соединение, ожидание последних пакетов после завершения соединения, соответственно. listen работает на стороне сервера, estab требует подключения с обоих сторон устройств (может быть тоже самое устройство, подрузумеваются новые сокеты), time-wait тот кто первый закрыл соединение. time-wait ожидает 2xmaximum segment lifetime (или 60 секунд в  linux) чтобы быть уверенным, что ни один пакет еще не остался в сети и чтобы получить финальный ack. Это связано с тем, что пользователь не имеет прав на доступ к `/proc/<pid>/fs` по умолчанию, и не может видеть так не свои процессы. ss  предпочтительнее поскольку он по умолчанию в системе, а также механизм его работы по опросу сокетов быстрeе, чем если перебирать файлы в proc. Порт 80 http, порт 443 https все.

**Источник:** `man ss`; книга, 7.3.

## Что сломалось и как диагностировал

- example.com/example.org отдают 8.6.112.0/8.47.69.0, TLS-ответа нет; s_client при этом показывает 0 (ok) и no peer certificate available — ложный успех, потому что при отсутствии сертификата проверять нечего;
- без -untrusted цепочка не строится: error 20, промежуточные не берутся из -showcerts автоматически.

> [!note] Добавлено агентом
> Причина сбоя уточнена 2026-11-19. DNS по порту 53 перехватывается локальным прокси: `dig @1.1.1.1 example.com` по UDP и TCP отдаёт fake-IP `198.18.0.13`, а DoH `https://1.1.1.1/dns-query` — реальные `104.20.23.154`, `172.66.147.243`. Значит виноват не хост и не провайдер. Наблюдавшиеся `8.6.112.0`/`8.47.69.0` — из того же механизма `[не проверено: сейчас не воспроизводятся]`. Вывод про `0 (ok)` при `no peer certificate available` подтверждён.

## Проверено

> [!check] Проверено
> - Дата: 2026-11-18, дополнено 2026-11-19
> - Окружение: Arch Linux; `dig` 9.20.31; `curl` 8.23.0 (HTTP2/HTTP3); OpenSSL 4.1.0; iproute2 7.3.0; resolver 192.168.0.1; DNS по порту 53 перехватывается локальным прокси (fake-IP, интерфейс `throne-tun`), DoH — нет
> - Источники: `man dig`, `man delv`, `man curl`, `man openssl-s_client`, `man openssl-x509`, `man openssl-verify`, `man x509v3_config`, `man ss`; RFC 4033–4035, 6840, 9110, 9113, 5280 (§4.2.1.9 basicConstraints, §6.1 path validation); книга, 8.8
> - Проверенные команды: `dig +short` и `dig +tcp @1.1.1.1 example.com` (fake-IP `198.18.0.13`) против DoH `curl https://1.1.1.1/dns-query` (реальные `104.20.23.154`, `172.66.147.243`); `openssl s_client -showcerts` + `x509 -text` по `github.com`; `openssl verify -show_chain` с `-untrusted` (OK, anchor на `depth=2`) и без него (`error 20`); `s_client -verify_hostname wrong.example` (`error 62`); `openssl version`, `dig -v`, `curl --version`, `ss -V`
> - Не проверено: `8.6.112.0`/`8.47.69.0` из прогона P4 — сейчас не воспроизводятся, механизм fake-IP для них предположен; P1–P3 и P5 в этой сессии не перезапускались
