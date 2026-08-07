# bit-company-website — контекст для Codex

> Сверено с живым продом, GitHub Pages и git 07.08.2026. Предыдущая редакция этого файла описывала каталог `presentation/`, удалённый ещё 01.06.2026 — если увидишь такие утверждения где-то ещё, они мертвы.

## Где публикуется этот репо

Две площадки, и они отдают **не одно и то же**:

| URL | Что отдаёт | Как обновляется |
|---|---|---|
| https://bit-company.ru/ | **весь корень репо**: лендинг, страницы, `oc/`, `pitch-decks/`, `reports/` | вручную: `git pull` на сервере |
| https://dephaq.github.io/bit-company-website/ | **только маркетинговый сайт**: корневые `*.html`, `assets/`, `products/`, `services/`, `robots.txt`, `sitemap.xml` | автоматически: GitHub Actions |

🛑 **`/oc/`, `/pitch-decks/` и `/reports/` живут ТОЛЬКО на `bit-company.ru`** — на GitHub Pages они отдают 404, потому что `.github/workflows/pages.yml` их не копирует.

Каталог `presentation/` **удалён** коммитом `6726405` (01.06.2026): не искать, не восстанавливать, не упоминать как живой. Nginx на проде дополнительно возвращает 404 на `/presentation*`. Корневой `index.html` — всегда маркет-лендинг.

## Что это

Маркетинговый сайт **ООО «БИТ»** (Бизнес Информационные Технологии) — нового юр.лица под продуктовое направление. Сайт презентует SaaS-продукты, разработанные внутри **BTS Holding** (та же команда, та же экспертиза, отдельная контейнерная упаковка для b2b-рынка).

GitHub: https://github.com/dephaq/bit-company-website (public, dephaq, не jojoprison).

## Состав сайта

```text
index.html · about.html · contact.html · 404.html   маркетинговый сайт
it-activity.html         «Сведения об ИТ-деятельности» — обязательное
                         раскрытие для аккредитации Минцифры.
                         Канон цен — секция id="pricing"
privacy.html             политика обработки персональных данных
robots.txt · sitemap.xml индексация
BACKLOG.md               отложенные задачи
docs/check-511.py        сверка страницы с приказом N 511 (21 пункт)
docs/check-prices.py     сверка трёх слоёв цен и пункта меню
products/{index,finance,logistics,smeta,timesheet}.html
services/{index,ai-agents,development,integrations}.html
assets/{style.css,app.js,icon.svg,logo.svg,favicon.ico}

oc/index.html            React-дашборд «BTS Holding · Дашборд автоматизации
                         бухгалтерии» (Диадок → AI → Битрикс24 → 1С)
pitch-decks/index.html   страница выбора деки
pitch-decks/ai/          AI Pitch Deck (React-мультифайл + deck-stage.js)
pitch-decks/products/    «Развитие продуктов», одиночный index.html (~945 KB)
reports/                 отчёты заказчику
```

## Жёсткие продуктовые правила для smeta

- GGE — формат экспорта для Главгосэкспертизы. MGE — формат экспорта для МГЭ.
- Никогда не писать, что GGE — это формат для Турбосметчика. Это неверно.
- Правильная формулировка: система экспортирует сметы в GGE/MGE; эти экспортные файлы дальше можно открывать в сметных системах вроде Турбосметчика, Гранд-Сметы, ABC-4, РИК.
- Не сужать продукт до водопровода, канализации или разделов вроде `раздел 22/23`.
- smeta — универсальный продукт для строительных компаний: обучается на архиве старых смет заказчика, перенимает формат, структуру выдачи и типовой выбор расценок.

## Когда правишь питч-деки (`pitch-decks/`) и дашборд (`oc/`)

- `pitch-decks/products/index.html` — длинный одностраничник со слайдами `<section class="slide" data-slide="N">`. Перед правкой одного абзаца — `grep -n "ключевое-слово" pitch-decks/products/index.html`: цифры, частоты и термины дублируются между соседними слайдами.
- `pitch-decks/ai/` — React-мультифайл: `index.html` + `deck-stage.js` + самохостящиеся `react.production.min.js` / `react-dom.production.min.js` + `support.js`.
- `oc/index.html` — React-дашборд, тот же самохостящийся React. **JS с внешних CDN (unpkg, esm.sh) намеренно не используется** — чтобы страница открывалась из РФ без VPN. Не заменять локальные `react*.js` на CDN-ссылки.
- Хотлинки на продуктовые страницы (`products/timesheet.html` и т.д.) — самостоятельные страницы со своей редакцией, дека их не переопределяет.

🛑 **Деки и `oc/` везёт только ручной прод-пул.** GitHub Actions их не публикует, поэтому «запушил → через минуту само обновится» для них НЕВЕРНО.

## Production deploy — bit-company.ru

Stack: статический HTML/CSS + React на `oc/` и `pitch-decks/ai/`, без сборки. BTS prod-сервер, multi-tenant nginx, **за Yandex Cloud CDN**.

```bash
# 1. локальные правки → коммит → push в main
git add -A && git commit -m "..." && git push origin main

# 2. одна команда на проде — nginx reload НЕ нужен (статика читается с диска при каждом запросе)
ssh deploy@bts "cd /opt/sites/bit-company/site && git pull origin main"

# 3. live-верификация — мимо CDN, прямо к origin (обычный curl вернёт кэш edge!)
curl -s --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/ -k | grep -E "<нужная-фраза>"
```

🛑 **Перед origin стоит YC CDN** (`cache-host: yccdn-nlams-0N`, `cache-status: HIT`). Обычный `curl https://bit-company.ru/...` меряет edge, а не сервер, и врёт в обе стороны. Арбитры: `--resolve` на IP как выше, `cache-status: MISS` в заголовках, либо purge ресурса в YC CDN. `/assets/` кэшируется на 30 дней — там purge обязателен.

🛑 **Версия в query НЕ обходит кэш** (замер 07.08.2026): у ресурса включено `ignore_query_string: true`, поэтому `style.css?v=123` — тот же ключ. Только purge:
```bash
yc cdn cache purge --resource-id bc8rtu7bodaccy4hj2sx --path "/assets/*"   # лимит 1 раз в минуту
```
Правил `assets/` — обязательно purge, иначе посетитель месяц видит старое. Прецедент: чекбокс на `/contact` рендерился сломанным, потому что браузер брал CSS месячной давности; дефект искали в вёрстке, а он был в кэше. Проверка — `grep` по CDN против `grep` по origin, не браузер.

🛑 **Каждый новый файл репозитория публикуется на проде** (веб-корень = сам git clone). Закрыты `location ~ /\.` (все dot-файлы), `^~ /docs/`, `~* \.md$` — но это blacklist. После деплоя проверяй новый служебный файл: `curl -o /dev/null -w '%{http_code}' --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/<файл>` → нужен 404. Прецедент 07.08.2026: `.mcp.json` отдавал 200.

**Clean URLs:** nginx делает 301 с `/path.html` → `/path` (и `/index.html` → `/`). В ссылках и проверках использовать URL **без** `.html`. На GitHub Pages канонизации нет — открываются оба варианта.

**Откат:** `ssh deploy@bts "cd /opt/sites/bit-company/site && git reset --hard <prev-sha>"` — untracked-файлы в веб-корне такой откат переживут.

**Если правишь nginx-конфиг** (`/opt/sites-extra/bit-company.conf` на сервере, **вне BTS-репо**):
```bash
ssh deploy@bts "vi /opt/sites-extra/bit-company.conf"
ssh deploy@bts "docker exec bts-nginx-1 nginx -t && docker exec bts-nginx-1 nginx -s reload"
```

Если `nginx -t` падает — НЕ делать reload, blackscope.ru продолжит работать на старом конфиге.

## Связь с другими проектами

- **bts-holding** (`~/Documents/projects/bts-holding/`) — материнская инфраструктура. Сервер `89.169.128.195` хостит и `blackscope.ru`, и `bit-company.ru` через multi-tenant nginx.
- **bts-max-bot** (`~/Documents/projects/bts-max-bot/`) — бот в МАКС, реальный код продукта «Цифровой табель».

Сайт — про SaaS для рынка, но всё описанное **уже работает внутри BTS Holding** (пилотная площадка). Холдинг ≠ ООО «БИТ»: холдинг — БТС-стройка, ООО «БИТ» — юр.лицо для продажи софта.

## Что НЕ делать

1. **Не править nginx-конфиг через BTS-репо** — `/opt/sites-extra/bit-company.conf` живёт отдельно на сервере, `make deploy-back` его не затронет.
2. **Не делать `--standalone` для certbot** — только `--webroot` (`/opt/bts/certbot-webroot/`), иначе nginx ляжет на 30-60 сек и blackscope/bit-company упадут вместе.
3. **Не считать GH Pages и bit-company.ru идентичными** — совпадает только маркетинговый сайт.
4. **Не использовать `location = /index.html { return 301 /; }`** — infinite loop с `index index.html`. Только `if ($request_uri = "/index.html")`.
5. 🛑 **Не забывать, что веб-корень прода — это сам git clone.** Наружу отдаётся всё содержимое каталога. 07.08.2026 закрыты `location ~ /\.` (**все** dot-файлы), `location ^~ /docs/` и `location ~* \.md$`. Но это blacklist: **любой файл другого типа публикуется молча** — так вышло с `reports/otchet-14-07.html`, а затем с `.mcp.json` (отдавал 200). Проверка дрейфа: `ssh deploy@bts "git -C /opt/sites/bit-company/site status --short"` плюс curl по новому файлу после деплоя.
6. 🛑 **Не выдумывать данные на `it-activity.html`** — реестровые номера, заявления о правах, налоговый режим. Недостоверные сведения = основание для аннулирования аккредитации (п. 22 «и» Положения 1729). Реквизиты сверять с выпиской ЕГРЮЛ, коды приказа 449 приводить дословными формулировками (они лежат внутри `<details class="code-full">`, видимая строка — краткая суть; не сокращать и не удалять). Цены с 08.08.2026 **опубликованы конкретными суммами** и утверждены владельцами — менять их только по их слову, после правки гнать `docs/check-prices.py`. Полнота обязательных сведений проверяется `docs/check-511.py`.

## SSL / DNS

- DNS: nic.ru (https://www.nic.ru/manager/my_domains.cgi → bit-company.ru)
- SSL origin: Let's Encrypt webroot, `/opt/bts/certs/live/bit-company.ru/`, renewal через systemd timer `certbot-renew.timer` на хосте, 2×/сутки.
- 🛑 **Выпуск серта ≠ его отдача.** certbot работает в своём контейнере, docker CLI внутри нет — дотянуться до nginx он не может, а обещанный в юните хук `renewal-hooks/deploy/reload-nginx.sh` **не существует** (каталог пуст). 07.08.2026 certbot отчитался успехом, а origin отдавал апрельский серт до ручного reload. Закрыто сторожем `/opt/bts/scripts/reload-nginx-on-cert-change.sh` (cron `deploy`, каждые 30 мин, сверяет отпечатки 13 сертов → `nginx -t` → reload).
- Проверять **origin, а не домен**: `openssl s_client -connect 89.169.128.195:443 -servername bit-company.ru`. Запрос по домену измеряет сертификат CDN и всегда выглядит здоровым, даже когда на сервере серт мёртв.
- 🛑 **Renewal ломался с 30.04.2026 из-за CDN; починено 07.08.2026.** LE приходит на `http://.../.well-known/acme-challenge/<token>`, CDN редиректит `307` на HTTPS, а в 443-м server-блоке ACME-location не было (только в `:80`) → origin отдавал `404` → валидация падала. Фикс — `location ^~ /.well-known/acme-challenge/ { root /var/www/certbot; }` в 443-й блок (`^~` снимает конкуренцию с regex-локациями). Домены без CDN не затронуты: `pe.bit-company.ru` резолвится прямо в origin и обновился 28.07. **У `blackscope.ru` та же болезнь (серт истёк 17.06.2026), но его конфиг в BTS-репо — фикс отдельным PR в `bts-holding`.**
