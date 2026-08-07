---
paths:
  - "assets/**"
  - "*.html"
  - "products/**"
  - "services/**"
  - "robots.txt"
  - "sitemap.xml"
description: "Правки не доезжают до посетителя без purge CDN; каждый новый файл репозитория публикуется на проде"
---

# Деплой bit-company.ru: CDN и веб-корень

## 🛑 Правка в `assets/` не доедет до посетителя без purge

`/assets/` отдаётся с `max-age=2592000` (30 дней), перед origin стоит Yandex Cloud CDN.

**Версия в query НЕ помогает** — у CDN-ресурса включено `ignore_query_string: true`, поэтому
`style.css?v=20260807` это тот же ключ кэша. Замер 07.08.2026: после добавления версии
через CDN искомого правила по-прежнему `0` вхождений, на origin `5`.

Единственный рабочий способ:

```bash
yc cdn cache purge --resource-id bc8rtu7bodaccy4hj2sx --path "/assets/*"
```

Ресурс `bc8rtu7bodaccy4hj2sx` = `bit-company.ru` (+ `www.bit-company.ru`).
Лимит — одна операция purge в минуту на ресурс; второй вызов подряд отбивается.

**Почему в ссылках всё-таки стоит `?v=…`** (`assets/style.css?v=20260807b`): против CDN она
бесполезна, но против **браузерного** кэша посетителя работает — `cache-control: max-age`
уходит и в браузер. Версию **не удалять**; при правке `assets/` поднимать её И делать purge —
это два разных кэша, закрывать нужно оба.

**Проверка, что доехало** — сравнить CDN и origin, а не «посмотреть в браузере»:

```bash
curl -s https://bit-company.ru/assets/style.css | grep -c '<маркер>'                          # что видит посетитель
curl -s --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/assets/style.css -k | grep -c '<маркер>'   # что лежит на сервере
```

HTML ведёт себя иначе: он идёт **без** `cache-control` и перевалидируется по `etag`,
поэтому страницы обновляются сами, а стили и скрипты — нет. Один деплой доезжает
по-разному для разных типов файлов.

**Прецедент:** чекбокс согласия на `/contact` рендерился как поле ввода во всю ширину,
потому что браузер применял `style.css` от 1 июня. Дефект искали в вёрстке — он был в кэше.

## 🛑 Каждый новый файл репозитория публикуется на проде

Веб-корень прода — это **сам git clone** (`root /opt/sites/bit-company/site`), поэтому любой
файл, попавший в репозиторий, отдаётся наружу.

Закрыты (в `/opt/sites-extra/bit-company.conf`, вне этого репозитория):

```nginx
location ~ /\. { return 404; }      # все dot-файлы: .mcp.json, .git, .github, .gitignore, .env
location ^~ /docs/ { return 404; }  # планы и рабочая документация
location ~* \.md$ { return 404; }
```

**Это по-прежнему blacklist.** Кладёшь в репозиторий файл нового типа — проверь после деплоя,
что он не публикуется:

```bash
curl -s -o /dev/null -w '%{http_code}\n' --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/<новый-файл>
```

Прецеденты: `/.git/config` и `CLAUDE.md` отдавали 200 до 07.08.2026; в тот же день после
мержа наружу уехал `.mcp.json`.

## 🛑 Замер по домену меряет CDN, а не сервер

`curl https://bit-company.ru/...` отвечает с edge-ноды. Вывод «правка не доехала» или
«функции нет», снятый по домену, — утверждение о кэше.

Арбитр — `--resolve` на `89.169.128.195` (origin). Обратный случай тоже был: вывод
«www не редиректится» оказался ложным — редирект в конфиге есть и origin отдаёт 301,
а CDN проксирует с подменой `Host`, поэтому наружу это не видно.

## Порядок деплоя

```bash
git push origin main
ssh deploy@bts "cd /opt/sites/bit-company/site && git pull origin main"
# правил assets/ → обязательно:
yc cdn cache purge --resource-id bc8rtu7bodaccy4hj2sx --path "/assets/*"
```

Никогда не проверять результат деплоя только браузером — сверять origin и CDN.
