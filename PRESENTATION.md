# Публикация сайта — что где живёт

> Сверено с живым продом и GitHub Pages 07.08.2026.

Репозиторий публикуется в двух местах, и они отдают **разный объём** содержимого:

| URL | Что отдаёт | Откуда |
|---|---|---|
| https://bit-company.ru/ | **корень репо за вычетом `.md` и dot-файлов** (закрыты в nginx): маркет-сайт + `oc/` + `pitch-decks/` + `reports/` | Production-сервер BTS, `git pull origin main` вручную |
| https://dephaq.github.io/bit-company-website/ | **только маркет-сайт**: корневые `*.html`, `assets/`, `products/`, `services/`, `robots.txt`, `sitemap.xml` | GitHub Pages через GitHub Actions |

🛑 Совпадает только маркетинговая часть. `/oc/`, `/pitch-decks/`, `/reports/` на GitHub Pages отдают **404** — ссылки на дашборд и питч-деки давать только с `bit-company.ru`.

Каталог `presentation/` удалён коммитом `6726405` (01.06.2026) и на проде дополнительно закрыт nginx-правилом (`return 404`).

## Файловая структура

```text
bit-company-website/
├─ index.html              ← главная страница сайта
├─ about.html
├─ contact.html
├─ it-activity.html        ← сведения об ИТ-деятельности (аккредитация Минцифры)
├─ privacy.html            ← политика обработки персональных данных
├─ 404.html                ← брендированная 404 (работает и на проде, и на Pages)
├─ robots.txt              ← индексация; /oc/, /pitch-decks/, /reports/ закрыты
├─ sitemap.xml             ← карта сайта
├─ products/
│  ├─ index.html
│  ├─ timesheet.html
│  ├─ finance.html
│  ├─ smeta.html
│  └─ logistics.html
├─ services/
│  ├─ index.html
│  ├─ ai-agents.html
│  ├─ development.html
│  └─ integrations.html
├─ assets/
│  ├─ style.css
│  ├─ app.js
│  ├─ icon.svg
│  ├─ logo.svg
│  └─ favicon.ico
├─ oc/                     ← дашборд автоматизации бухгалтерии (React, self-hosted)
│  ├─ index.html
│  ├─ react.production.min.js
│  ├─ react-dom.production.min.js
│  └─ support.js
├─ pitch-decks/            ← питч-деки
│  ├─ index.html           ← выбор деки
│  ├─ ai/                  ← AI Pitch Deck (index.html + deck-stage.js + react*)
│  └─ products/            ← «Развитие продуктов» (одиночный index.html ~945 KB)
├─ reports/                ← отчёты заказчику (не публикуются на Pages)
│  └─ otchet-14-07.html
├─ .github/workflows/
│  └─ pages.yml            ← workflow деплоя сайта на GitHub Pages
├─ .claude/rules/          ← path-scoped правила для агентов (не публикуются)
├─ docs/                   ← не публикуется (nginx: location ^~ /docs/)
│  ├─ check-511.py         ← сверка страницы с приказом Минцифры N 511
│  └─ check-prices.py      ← сверка трёх слоёв цен и пункта меню
├─ BACKLOG.md              ← отложенные задачи
├─ CLAUDE.md
├─ AGENTS.md
├─ PRESENTATION.md
└─ README.md
```

## Как править сайт

```bash
git add <changed-files>
git commit -m "..."
git push origin main
```

После push:

- **GitHub Pages** обновится автоматически — но **только если правка попала в `paths:`** (`*.html` в корне, `assets/**`, `products/**`, `services/**`, `robots.txt`, `sitemap.xml`, сам `pages.yml`). Правка внутри `oc/`, `pitch-decks/`, `reports/` или `.md`-доки workflow не запускает. Ручной запуск: `gh workflow run pages.yml`.
- **Production `bit-company.ru`** нужно подтянуть вручную — он не следит за GitHub:

```bash
ssh deploy@bts "cd /opt/sites/bit-company/site && git pull origin main"
```

Если алиас `bts` не настроен:

```bash
ssh deploy@89.169.128.195 "cd /opt/sites/bit-company/site && git pull origin main"
```

Nginx reload не нужен: это статический сайт, файлы читаются с диска.

🛑 **Правил `assets/` — обязательно purge CDN.** `/assets/` кэшируется на 30 дней, и версия в query кэш не обходит (у ресурса `ignore_query_string: true`):

```bash
yc cdn cache purge --resource-id bc8rtu7bodaccy4hj2sx --path "/assets/*"   # лимит 1/мин
```

🛑 **Если на сервере в веб-корне есть untracked-файлы** (`git status --short` показывает `??`), `git pull` может отказаться перезаписывать их. Проверять перед деплоем — и помнить, что такие файлы уже публично доступны.

## GitHub Pages

Workflow собирает `_site` из публикуемых файлов:

- `*.html` (корневые)
- `assets/**`
- `products/**`
- `services/**`
- `robots.txt`, `sitemap.xml`

`.md`-доки, служебные каталоги репозитория (`.claude/`, `docs/`), `oc/`, `pitch-decks/` и `reports/` не публикуются.

**Clean URLs есть только на проде.** Nginx делает 301 с `/about.html` на `/about`; на Pages канонизации нет — там открываются оба варианта.

Для работы Pages в настройках репозитория должно быть:

1. Settings → Pages
2. Source: `GitHub Actions`

## Verification

Прод стоит за YC CDN, поэтому обычный `curl` по домену меряет кэш edge, а не сервер. Проверка деплоя — прямо к origin:

```bash
# origin, минуя CDN (серт origin валиден с 07.08.2026 до 05.11.2026;
# -k нужен только если renewal снова сломается — см. CLAUDE.md)
curl -s --resolve bit-company.ru:443:89.169.128.195 https://bit-company.ru/ -k | grep -E "<title>"

# через CDN — MISS/EXPIRED означает, что ответ пришёл с origin, HIT это кэш
curl -sI https://bit-company.ru/ | grep -E "cache-status|last-modified"

# GitHub Pages
curl -s https://dephaq.github.io/bit-company-website/ | grep -E "<title>"
```

Совпадать между площадками обязан только маркетинговый сайт. Быстрая сверка одной страницы:

```bash
shasum -a 256 index.html
curl -s https://dephaq.github.io/bit-company-website/ | shasum -a 256
```

## Откат

Production:

```bash
ssh deploy@bts "cd /opt/sites/bit-company/site && git log --oneline -10"
ssh deploy@bts "cd /opt/sites/bit-company/site && git reset --hard <prev-sha>"
```

`reset --hard` не удаляет untracked-файлы веб-корня — они переживут откат.

GitHub Pages — через revert в отдельной ветке и PR (прямой push в `main` в этом репозитории не используется, всё идёт squash-мержем):

```bash
git checkout -b revert/<что>
git revert <bad-commit>
git push -u origin revert/<что>
gh pr create --fill && gh pr merge --squash --delete-branch
```
