# bit-company website

Сайт IT-компании bit (ООО «БИТ» — Бизнес Информационные Технологии).

Статичный сайт без сборщиков: HTML + CSS + минимум JS. Исключение — дашборд `oc/` и дека `pitch-decks/ai/`, где используется React, подключённый локальными файлами (без CDN и без бандлера).

## Структура

```
.
├── index.html              Главная
├── about.html              О компании
├── contact.html            Связаться
├── 404.html                Брендированная 404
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

## Локальный просмотр

```bash
python3 -m http.server 8000
# открыть http://localhost:8000
```

## GitHub Pages

https://dephaq.github.io/bit-company-website/

Деплой идёт через GitHub Actions из `.github/workflows/pages.yml`. Workflow собирает `_site` из публичных файлов: корневые `*.html`, `assets/**`, `products/**`, `services/**`.

**Pages публикует не весь сайт:** `oc/`, `pitch-decks/` и `reports/` в артефакт не попадают и отдают там 404 — они доступны только на `bit-company.ru`. Те же четыре пути стоят в `paths:` триггера, поэтому push, тронувший только их, workflow не запускает (ручной запуск — `gh workflow run pages.yml`).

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

Веб-корень — это сам git clone, поэтому наружу отдаётся всё его содержимое. Служебка закрыта в nginx (`.git`, `.github` и `*.md` отдают 404), но правило работает по списку расширений: любой файл другого типа, положенный на сервер вручную, становится публично доступным.

### Как обновить сайт на проде

После любого `git push` в `main` ветку этого репо:

```bash
ssh deploy@89.169.128.195 "cd /opt/sites/bit-company/site && git pull origin main"
```

**Reload nginx не требуется** — статика читается с диска при каждом запросе. Но перед origin стоит CDN: посетители могут ещё какое-то время получать закэшированную версию. Чтобы проверить именно сервер, надо обращаться к origin напрямую (`curl --resolve bit-company.ru:443:89.169.128.195 ...`) или смотреть заголовок `cache-status`.

### Как добавить новый файл / папку

Положить в репо, `git push`, `git pull` на сервере. Nginx настроен на `try_files $uri $uri.html $uri/ =404` — найдёт новый html автоматически. URL канонизируется без `.html`: `/about.html` отвечает 301 на `/about`.

### Откат

```bash
ssh deploy@89.169.128.195 "cd /opt/sites/bit-company/site && git reset --hard <commit-sha>"
```

### Renewal сертификата

Обновляется через systemd timer на сервере (certbot + renewal hook → `nginx -s reload`). Серт от Let's Encrypt действует 90 дней и должен обновляться за 30 дней до истечения.

⚠️ **Домен за CDN требует ACME-location в HTTPS-блоке, а не только в `:80`.** Let's Encrypt приходит по HTTP, CDN редиректит его на HTTPS — и если challenge отдаётся только в 80-м блоке, origin вернёт 404 и валидация провалится. Это ломало renewal с 30.04.2026 и было починено 07.08.2026 добавлением `location ^~ /.well-known/acme-challenge/` в 443-й блок. Поддомены без CDN (например `pe.bit-company.ru`) этим не затронуты.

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

  /opt/sites/                         → bind-mount внутрь контейнера
    └── bit-company/site/             ← git repo dephaq/bit-company-website
```

Полный гайд по multi-tenant архитектуре и тому, как добавить **третий** домен на этот же сервер, — в базе знаний агента (тема: multi-tenant nginx на BTS prod).

## Контакты

hello@bit-company.ru
