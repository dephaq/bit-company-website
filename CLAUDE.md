# bit-company-website — контекст для Claude

> Сверено с живым продом, GitHub Pages и git 07.08.2026. Даты и «что где лежит» — самый быстро гниющий раздел: перед тем как опереться на факт отсюда, перемерь его (команды даны рядом с каждым утверждением).

## Где публикуется этот репо

Две площадки, и они отдают **не одно и то же**:

| URL | Что отдаёт | Как обновляется |
|---|---|---|
| https://bit-company.ru/ | **весь корень репо**: лендинг, страницы, `oc/`, `pitch-decks/`, `reports/` | вручную: `git pull` на сервере |
| https://dephaq.github.io/bit-company-website/ | **только маркетинговый сайт**: корневые `*.html`, `assets/`, `products/`, `services/` | автоматически: GitHub Actions |

🛑 **`/oc/`, `/pitch-decks/` и `/reports/` живут ТОЛЬКО на `bit-company.ru`** — на GitHub Pages они отдают 404, потому что `pages.yml` их не копирует. Ссылку на дашборд или питч-дек давать только с домена `bit-company.ru`.

Каталог `presentation/` **удалён** коммитом `6726405` (01.06.2026) — не искать, не восстанавливать, не упоминать как живой. Nginx на проде дополнительно возвращает 404 на `/presentation*`.

## Что это

Маркетинговый сайт **ООО «БИТ»** (Бизнес Информационные Технологии) — нового юр.лица под продуктовое направление. Сайт презентует SaaS-продукты, разработанные внутри **BTS Holding** (та же команда, та же экспертиза, отдельная контейнерная упаковка для b2b-рынка).

GitHub: https://github.com/dephaq/bit-company-website (public, dephaq, не jojoprison).

## Состав сайта

```text
index.html · about.html · contact.html · 404.html   маркетинговый сайт
products/{index,finance,logistics,smeta,timesheet}.html
services/{index,ai-agents,development,integrations}.html
assets/{style.css,app.js,icon.svg,logo.svg,favicon.ico}

oc/index.html            React-дашборд «BTS Holding · Дашборд автоматизации
                         бухгалтерии» (Диадок → AI → Битрикс24 → 1С).
                         React самохостится (react*.js рядом) — чтобы
                         открывалось из РФ без VPN. Только на bit-company.ru.
pitch-decks/index.html   страница выбора деки
pitch-decks/ai/          AI Pitch Deck (React-мультифайл + deck-stage.js)
pitch-decks/products/    «Развитие продуктов», одиночный index.html (~945 KB)
reports/                 отчёты заказчику (otchet-14-07.html — «План → факт:
                         подбор номенклатуры и точность 1С»)
```

На `/oc/` и `/pitch-decks/` **нет ссылок ни с одной страницы сайта** — попасть можно только по прямому URL. Листинг `/reports/` закрыт (403), но сам файл по прямому URL открыт всем.

## Жёсткие продуктовые правила для smeta

- GGE — это формат экспорта для Главгосэкспертизы. MGE — формат экспорта для МГЭ.
- Никогда не писать, что GGE — это формат для Турбосметчика. Это неверно.
- Правильная формулировка: система экспортирует сметы в GGE/MGE; эти экспортные файлы дальше можно открывать или использовать в сметных системах вроде Турбосметчика, Гранд-Сметы, ABC-4, РИК.
- Не писать `GGE для Турбосметчика`, `Турбосметчик (GGE/MGE)` или аналогичные связки.
- Не сужать продукт до водопровода, канализации или отдельных разделов вроде `раздел 22/23`.
- Позиционировать smeta как универсальный продукт для строительных компаний: система обучается на архиве старых смет заказчика, перенимает привычный формат, структуру выдачи и типовой выбор расценок.
- Для выгрузки использовать корректные формулировки: `GGE для Главгосэкспертизы`, `MGE для МГЭ`, `формат заказчика`, `согласованный формат`, `экспортный пакет`, `черновик сметы`, `список спорных строк`.

## Связь с другими проектами

- **bts-holding** (`~/Documents/projects/bts-holding/`) — материнская инфраструктура. Производственный сервер `89.169.128.195` хостит и `blackscope.ru` (BTS dashboard), и `bit-company.ru` через multi-tenant nginx. Все продукты на сайте — это переупакованный софт BTS.
- **bts-max-bot** (`~/Documents/projects/bts-max-bot/`) — бот в МАКС. Реальный код продукта «Цифровой табель».

**Ключевой нюанс:** сайт — про SaaS для рынка, но всё, что описано, **уже работает внутри BTS Holding** (это пилотная площадка). Холдинг ≠ ООО «БИТ» — холдинг это БТС-стройка, ООО «БИТ» это новое юр.лицо для продажи софта.

## Production deploy — bit-company.ru

Stack: статический HTML/CSS + немного React на `oc/` и `pitch-decks/ai/`, без сборки. Хостится на BTS prod-сервере через multi-tenant nginx, **за Yandex Cloud CDN**.

```bash
# 1. локальные правки → коммит → push в main
git add -A && git commit -m "..." && git push origin main

# 2. одна команда на проде — nginx reload НЕ нужен (статика читается с диска при каждом запросе)
ssh deploy@bts "cd /opt/sites/bit-company/site && git pull origin main"

# 3. live-верификация — мимо CDN, прямо к origin (обычный curl вернёт кэш edge!)
curl -s --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/ -k | grep -E "<нужная-фраза>"
```

🛑 **Перед origin стоит YC CDN** (`cache-host: yccdn-nlams-0N`, `cache-status: HIT`). Обычный `curl https://bit-company.ru/...` меряет edge, а не сервер: правка может уже доехать, а проверка показать старое (и наоборот). Арбитры: `--resolve` на IP как выше, либо `cache-status: MISS` в заголовках, либо purge ресурса в YC CDN. HTML отдаётся без `cache-control` — edge кэширует по эвристике и валидирует по `etag`/`last-modified`; `/assets/` — жёстко `max-age=2592000` (30 дней), там purge обязателен.

**Откат:** `ssh deploy@bts "cd /opt/sites/bit-company/site && git reset --hard <prev-sha>"` — но `reset --hard` не трогает untracked-файлы в веб-корне, они переживут откат.

**Clean URLs:** nginx делает 301 с `/path.html` → `/path` (и `/index.html` → `/`). В ссылках и проверках использовать URL **без** `.html`, иначе первый ответ — редирект, а не страница. На GitHub Pages канонизации нет: там открываются оба варианта.

**Если правишь nginx-конфиг** (`/opt/sites-extra/bit-company.conf` на сервере, **вне BTS-репо**):
```bash
ssh deploy@bts "vi /opt/sites-extra/bit-company.conf"
ssh deploy@bts "docker exec bts-nginx-1 nginx -t && docker exec bts-nginx-1 nginx -s reload"
```

Если `nginx -t` падает — НЕ делать reload, blackscope.ru продолжит работать на старом конфиге.

## GitHub Pages

Деплой полностью автоматический через `.github/workflows/pages.yml`.

Workflow собирает `_site` из:

- `*.html` (только корневые)
- `assets/**`
- `products/**`
- `services/**`

Те же четыре пути стоят в `paths:` триггера. Значит:

- push, тронувший **только** `oc/`, `pitch-decks/`, `reports/`, `.md`-доки — workflow **не запустит**, и это нормально: этих каталогов в публикации нет;
- обновить Pages вручную можно через `workflow_dispatch` (`gh workflow run pages.yml`);
- Source в Settings должен быть `GitHub Actions`.

## Что НЕ делать

1. **Не править nginx-конфиг через BTS-репо** — `/opt/sites-extra/bit-company.conf` живёт **отдельно** на сервере. `make deploy-back` его не затронет.
2. **Не делать `--standalone` для certbot** — обязательно `--webroot` (auto-renewal через `/opt/bts/certbot-webroot/`), иначе nginx ляжет на 30-60 сек и blackscope/bit-company упадут вместе.
3. **Не считать, что GH Pages и bit-company.ru идентичны** — совпадает только маркетинговый сайт (см. первую таблицу).
4. **Не использовать `location = /index.html { return 301 /; }`** — даёт infinite loop с `index index.html`. Только `if ($request_uri = "/index.html")`.
5. 🛑 **Не забывать, что веб-корень прода — это сам git clone.** `root /opt/sites/bit-company/site` отдаёт наружу **всё** содержимое каталога, а не только страницы сайта.

   07.08.2026 в `bit-company.conf` добавлены два блока, закрывающие самое очевидное (проверено: `/CLAUDE.md`, `/README.md`, `/.git/config`, `/.git/index`, `/.github/workflows/pages.yml` → 404):
   ```nginx
   location ~ /\.git { return 404; }
   location ~* \.md$ { return 404; }
   ```
   До этого весь `/.git/` был открыт, то есть история репо выкачивалась одним `git-dumper`.

   **Это blacklist, и он закрывает только известное.** Любой файл другого расширения, положенный на сервер руками, по-прежнему публикуется молча — так вышло с `reports/otchet-14-07.html`. Проверка дрейфа перед каждым деплоем: `ssh deploy@bts "git -C /opt/sites/bit-company/site status --short"` — untracked в веб-корне = публикация без ревью. Устойчивое решение (когда дойдут руки) — деплоить не raw-clone, а отдельный каталог публикации по белому списку, как это делает `pages.yml`.

## SSL / DNS

- DNS: nic.ru (https://www.nic.ru/manager/my_domains.cgi → bit-company.ru)
- SSL origin: Let's Encrypt webroot, `/opt/bts/certs/live/bit-company.ru/`, auto-renewal через systemd timer `certbot-renew.timer` на хосте (не в контейнере), прогон 2×/сутки.
- Проверять всегда **origin, а не домен**: `openssl s_client -connect 89.169.128.195:443 -servername bit-company.ru` (запрос по имени домена измеряет сертификат CDN и всегда выглядит здоровым — в браузере замок зелёный, даже когда на сервере серт мёртв).

### 🛑 Renewal ломался с 30.04.2026, потому что домен за CDN (найдено и починено 07.08.2026)

**Симптом:** сертификат origin `notBefore=Apr 30`, `notAfter=Jul 29 2026` — просрочен, при этом сайт работает (CDN отдаёт свой серт до 28.09).

**Корень — не certbot, а маршрут ACME.** Let's Encrypt приходит на `http://bit-company.ru/.well-known/acme-challenge/<token>`; CDN отвечает `307` на HTTPS; а в HTTPS server-блоке `bit-company.conf` **не было** location для ACME — он существовал только в блоке `:80`. Origin возвращал `404`, валидация падала, серт не обновлялся.

Замер, который это доказал (файл положен в webroot вручную):

| Путь | До фикса | После |
|---|---|---|
| origin `:80` | 200 | 200 |
| origin `:443` | **404** | 200 |
| через CDN, как ходит LE | **404** | 200 |

**Фикс** — в `bit-company.conf`, в 443-й server-блок:
```nginx
location ^~ /.well-known/acme-challenge/ {
    root /var/www/certbot;
    access_log off;
}
```
`^~` обязателен: снимает конкуренцию с regex-локациями (`~ /\.git`, `~* \.md$`) ниже.

**Почему это касается только доменов за CDN:** `pe.bit-company.ru` резолвится прямо в `89.169.128.195` — LE доходит по HTTP, и его серт спокойно обновился 28.07.2026. Оба домена за CDN (`bit-company.ru`, `blackscope.ru`) — просрочены.

🛑 **У `blackscope.ru` та же болезнь и серт истёк ещё 17.06.2026**, но его server-блок живёт в BTS-репо (`/etc/nginx/conf.d/default.conf`), а не здесь — фикс туда идёт отдельным PR в `bts-holding`.

**Проверка renewal после правки** (не по браузеру — он показывает CDN):
```bash
ssh deploy@bts "echo probe > /opt/bts/certbot-webroot/.well-known/acme-challenge/probe"
curl -sL -o /dev/null -w '%{http_code}\n' http://bit-company.ru/.well-known/acme-challenge/probe   # нужен 200
ssh deploy@bts "rm -f /opt/bts/certbot-webroot/.well-known/acme-challenge/probe"
```

## База знаний агента

Подробности по этому проекту — deploy-runbook, архитектура multi-tenant nginx, гочи с symlink и CDN, хроника первого запуска — лежат в базе знаний агента (темы: `bit-company.ru deploy`, `multi-tenant nginx`, `YC CDN`). Отдельно там же — карта связей с `bts-holding` и `bts-max-bot`.
