# bit-company website

Сайт IT-компании bit (ООО «БИТ» — Бизнес Информационные Технологии).

Статичный сайт без сборщиков: HTML + CSS + минимум JS. Исключение — дашборд `oc/` и дека `pitch-decks/ai/`, где используется React, подключённый **локальными файлами** (без CDN и без бандлера) — чтобы страницы открывались из РФ без VPN. Не заменять локальные `react*.js` на CDN-ссылки.

## Структура

```
.
├── index.html              Главная
├── about.html              О компании
├── contact.html            Связаться
├── it-activity.html        Сведения об ИТ-деятельности (аккредитация Минцифры)
├── privacy.html            Политика обработки персональных данных
├── 404.html                Брендированная 404
├── robots.txt              Индексация; /oc/, /pitch-decks/, /reports/ закрыты
├── sitemap.xml             Карта сайта
├── products/               Страницы продуктов
│   ├── index.html
│   ├── finance.html
│   ├── timesheet.html
│   ├── logistics.html
│   └── smeta.html
├── services/               Страницы услуг
│   ├── index.html
│   ├── ai-agents.html
│   ├── integrations.html
│   └── development.html
├── assets/                 CSS / JS / логотип / фавикон
├── oc/                     Дашборд автоматизации бухгалтерии (React, self-hosted)
├── pitch-decks/            Питч-деки: выбор + ai/ + products/
└── reports/                Отчёты заказчику
```

Не часть сайта, но лежит в репозитории: `CLAUDE.md` и `AGENTS.md` (контекст для агентов), `PRESENTATION.md` (что где публикуется), `BACKLOG.md` (отложенные задачи), `.claude/rules/` (path-scoped правила), `docs/check-511.py` и `docs/check-prices.py` (сверка обязательных сведений и цен). Наружу они не отдаются — nginx закрывает dot-файлы, `*.md` и весь `/docs/`.

## Локальный просмотр

```bash
python3 -m http.server 8000
# открыть http://localhost:8000
```

## GitHub Pages

https://dephaq.github.io/bit-company-website/

Деплой идёт через GitHub Actions из `.github/workflows/pages.yml`. Workflow собирает `_site` из публикуемых файлов: корневые `*.html`, `robots.txt`, `sitemap.xml`, `assets/**`, `products/**`, `services/**`.

**Pages публикует не весь репозиторий:** `oc/`, `pitch-decks/` и `reports/` в артефакт не попадают и отдают там 404 — они доступны только на `bit-company.ru`. В `paths:` триггера стоят те же пути плюс сам `pages.yml` — семь записей. Push, тронувший только `oc/`, `pitch-decks/`, `reports/` или `.md`-доки, workflow не запускает; ручной запуск — `gh workflow run pages.yml`.

**Clean URLs есть только на проде.** Nginx делает 301 с `/about.html` на `/about`; на Pages канонизации нет — там открываются оба варианта. В ссылках и проверках прода использовать URL без `.html`.

## Production hosting — bit-company.ru

Сайт хостится на **production-сервере BTS Holding** (`89.169.128.195`) рядом с `blackscope.ru` через multi-tenant nginx, за Yandex Cloud CDN.
BTS-сервер уже есть, nginx уже есть, серт через общий certbot — выгоднее поднять рядом, чем держать отдельный VPS.

### Ключевые пути на проде

| Что | Где |
|---|---|
| Git clone сайта (он же веб-корень) | `/opt/sites/bit-company/site/` (deploy:deploy) |
| Nginx server-блок | `/opt/sites-extra/bit-company.conf` (deploy:deploy) |
| SSL сертификат | `/opt/bts/certs/live/bit-company.ru/` (Let's Encrypt webroot) |
| ACME challenges | `/opt/bts/certbot-webroot/` (общий с blackscope.ru) |

Эти каталоги **вне репо BTS** (`/opt/bts/repo/`) — выживают `git pull` BTS при `make deploy-back`.

Веб-корень — это сам git clone, поэтому наружу отдаётся всё его содержимое. Служебка закрыта в nginx: `location ~ /\.` (все dot-файлы — `.git`, `.github`, `.gitignore`, `.mcp.json`), `location ^~ /docs/` и `location ~* \.md$`. Это всё равно **blacklist известного** — файл другого типа, положенный на сервер вручную, публикуется молча. Проверять дрейф перед деплоем:

```bash
ssh deploy@bts "git -C /opt/sites/bit-company/site status --short"   # untracked = публикация без ревью
```

Так наружу в своё время уехали `reports/otchet-14-07.html` и `.mcp.json`.

⚠️ **`reports/` открыт по прямому URL.** Листинг каталога закрыт, но сам файл отчёта доступен любому, кто знает адрес.

### Как обновить сайт на проде

После любого `git push` в `main`:

```bash
ssh deploy@bts "cd /opt/sites/bit-company/site && git pull origin main"
```

**Reload nginx не требуется** — статика читается с диска при каждом запросе.

🛑 **Правил `assets/` — сделай purge CDN, иначе посетитель месяц будет видеть старое.** `/assets/` отдаётся с `max-age=2592000` (30 дней), а у CDN-ресурса включён `ignore_query_string: true`, поэтому версия в query (`style.css?v=…`) кэш **не обходит**:

```bash
yc cdn cache purge --resource-id bc8rtu7bodaccy4hj2sx --path "/assets/*"   # лимит: 1 операция в минуту
```

HTML при этом идёт без `cache-control` и перевалидируется по `etag` — страницы обновляются сами.

**Проверять результат нужно на origin, а не по домену** — обычный запрос меряет кэш CDN:

```bash
curl -s --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/<путь> | grep '<маркер>'
```

### Как добавить новый файл / папку

Положить в репо, `git push`, `git pull` на сервере. Nginx настроен на `try_files $uri $uri.html $uri/ =404` — найдёт новый html автоматически. URL канонизируется без `.html`: `/about.html` отвечает 301 на `/about`.

Добавил **служебный** файл — проверь, что он не публикуется:

```bash
curl -s -o /dev/null -w '%{http_code}\n' --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/<файл>   # нужен 404
```

### Откат

```bash
ssh deploy@bts "cd /opt/sites/bit-company/site && git reset --hard <commit-sha>"
```

`reset --hard` не трогает untracked-файлы в веб-корне — они переживут откат.

### Renewal сертификата

Обновляется через systemd timer `certbot-renew.timer` на сервере (certbot в docker-контейнере, webroot). Серт от Let's Encrypt действует 90 дней и обновляется за 30 дней до истечения.

⚠️ **Домен за CDN требует ACME-location в HTTPS-блоке, а не только в `:80`.** Let's Encrypt приходит по HTTP, CDN редиректит его на HTTPS — и если challenge отдаётся только в 80-м блоке, origin вернёт 404 и валидация провалится. Это ломало renewal с 30.04.2026 и было починено 07.08.2026 добавлением `location ^~ /.well-known/acme-challenge/` в 443-й блок. Поддомены без CDN (например `pe.bit-company.ru`) этим не затронуты.

🛑 **Выпуск сертификата не равен его отдаче.** Certbot работает в своём контейнере, docker CLI внутри нет — перезагрузить nginx он не может. Штатный `renewal-hooks/deploy/` при этом **пуст**, хотя systemd-юнит в комментарии обещает хук. Поэтому стоит внешний сторож `/opt/bts/scripts/reload-nginx-on-cert-change.sh`: сверяет отпечатки сертификатов, при смене делает `nginx -t` и `nginx -s reload`. Cron пользователя `deploy`, каждые 30 минут, лог `/home/deploy/logs/cert-reload.log`.

Проверять состояние нужно **на origin, а не по домену** — запрос по имени домена измеряет сертификат CDN и всегда выглядит здоровым:

```bash
openssl s_client -connect 89.169.128.195:443 -servername bit-company.ru </dev/null 2>/dev/null \
  | openssl x509 -noout -dates
```

### Архитектура multi-tenant nginx (BTS server)

```
bts-nginx-1 container
  ├── /etc/nginx/conf.d/default.conf  → BTS-репо (blackscope.ru, dashboard)
  └── /etc/nginx/sites-extra/         → /opt/sites-extra/ (host)
        └── bit-company.conf          ← наш конфиг
                                        (рядом ещё ~10 tenant-конфигов)

  /opt/sites/                         → bind-mount внутрь контейнера
    └── bit-company/site/             ← git repo dephaq/bit-company-website
```

Полный гайд по multi-tenant архитектуре и тому, как добавить ещё один домен на этот же сервер, — в базе знаний агента (тема: multi-tenant nginx на BTS prod).

## Юридическое обязательство сайта

Страница `/it-activity` — обязательное раскрытие сведений для государственной аккредитации ИТ-компании (приказ Минцифры № 511 от 02.06.2025). **Недостоверные сведения дают основание аннулировать аккредитацию**, поэтому суммы, реестровые номера и заявления о правах на ней нельзя выдумывать: реквизиты сверяются с выпиской ЕГРЮЛ, коды видов деятельности приводятся дословно по приказу № 449. Подробности — в `CLAUDE.md`.

## Контакты

hello@bit-company.ru
