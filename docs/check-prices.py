#!/usr/bin/env python3
"""Сверяет цены по всему сайту с каноном в it-activity.html.

Канон — секция id="pricing" на it-activity.html. Любая сумма, показанная
на главной или на странице продукта/услуги, обязана присутствовать там же.
Иначе посетитель видит одну цену, а обязательное раскрытие — другую, и это
расхождение сведений (п. 2 «и» приказа Минцифры N 511).

Запуск из корня репозитория:  python3 docs/check-prices.py
Код возврата 1 — есть расхождение.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Страница → суммы, которые обязаны совпасть с каноном it-activity.html.
EXPECTED = {
    "index.html": ["бесплатно", "от 200 000 ₽", "от 400 000 ₽", "от 700 000 ₽",
                   "от 50 000 ₽ / мес", "от 60 000 ₽ / мес"],
    "products/logistics.html": ["от 50 000 ₽ в месяц"],
    "products/finance.html": ["от 120 000 ₽ в месяц"],
    "products/smeta.html": ["от 80 000 ₽ в месяц"],
    "products/timesheet.html": ["от 60 000 ₽ в месяц"],
    "services/ai-agents.html": ["от 700 000 ₽"],
    "services/integrations.html": ["от 400 000 ₽"],
    "services/development.html": ["от 200 000 ₽"],
}

problems = []


def canon_prices():
    """Суммы из блока стоимости на it-activity.html."""
    text = (ROOT / "it-activity.html").read_text(encoding="utf-8")
    start = text.find('id="pricing"')
    if start == -1:
        problems.append("it-activity.html: секция id=\"pricing\" не найдена — канона нет")
        return set()
    end = text.find('id="rights"', start)
    block = text[start:end if end != -1 else len(text)]
    found = set(re.findall(r'<div class="price-val">([^<]+)</div>', block))
    if not found:
        problems.append("it-activity.html: в блоке стоимости нет ни одной цены")
    return found


def normalized(value):
    """«от 50 000 ₽ / мес» и «от 50 000 ₽ в месяц» — одна и та же цена."""
    v = value.strip().replace(" ", " ")
    v = re.sub(r"\s*/\s*мес\b", " в месяц", v)
    return re.sub(r"\s+", " ", v)


canon = {normalized(p) for p in canon_prices()}
print(f"канон it-activity.html: {len(canon)} цен")
for price in sorted(canon):
    print("  ·", price)

print()
for rel, prices in EXPECTED.items():
    path = ROOT / rel
    if not path.exists():
        problems.append(f"{rel}: файла нет")
        continue
    text = path.read_text(encoding="utf-8")
    for price in prices:
        if price not in text:
            problems.append(f"{rel}: цена «{price}» пропала со страницы")
        elif normalized(price) not in canon:
            problems.append(f"{rel}: цена «{price}» не совпадает ни с одной ценой в каноне")
    # На странице услуги/продукта должна остаться ссылка на полный перечень.
    if "it-activity.html#pricing" not in text:
        problems.append(f"{rel}: нет ссылки на полный перечень цен")

# Ссылка на раскрытие обязана быть в навигации каждой страницы.
pages = sorted(set(ROOT.glob("*.html")) | set(ROOT.glob("products/*.html")) | set(ROOT.glob("services/*.html")))
for page in pages:
    text = page.read_text(encoding="utf-8")
    nav = text[text.find("<nav"):text.find("</nav>")] if "<nav" in text else ""
    if "it-activity" not in nav:
        problems.append(f"{page.relative_to(ROOT)}: в навигации нет пункта «ИТ-деятельность»")

print(f"проверено страниц: {len(pages)}")
if problems:
    print(f"\n🛑 РАСХОЖДЕНИЯ ({len(problems)}):")
    for p in problems:
        print("  ·", p)
    sys.exit(1)
print("\n✅ цены согласованы, навигация на месте")
