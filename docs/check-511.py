#!/usr/bin/env python3
"""Сверяет живую страницу /it-activity с составом сведений по приказу Минцифры № 511.

Меряет ПРОД мимо CDN (--resolve на origin): замер по домену показал бы кэш edge.
Запуск: python3 docs/check-511.py [--local]
"""
import re
import subprocess
import sys

ORIGIN = "89.169.128.195"
URL = "https://bit-company.ru/it-activity"

# (пункт нормы, что ищем, обязательность)
CHECKS = [
    ("п. 2 «а» — полное наименование", "Общество с ограниченной ответственностью «Бизнес Информационные Технологии»", True),
    ("п. 2 «б» — адрес места нахождения", "129626, г. Москва", True),
    ("п. 2 «в» — ИНН", "9717191718", True),
    ("п. 2 «г» — основной ОКВЭД", "62.01", True),
    ("п. 2 «д» — адрес электронной почты", "hello@bit-company.ru", True),
    ("п. 2 «е» — номер телефона", "877-84-97", True),
    ("п. 2 «ж» — код 1.01", 'class="key num">1.01', True),
    ("п. 2 «ж» — код 1.04", 'class="key num">1.04', True),
    ("п. 2 «ж» — код 2.01", 'class="key num">2.01', True),
    ("п. 2 «ж» — код 8.01", 'class="key num">8.01', True),
    ("п. 2 «ж» — код 10.01", 'class="key num">10.01', True),
    ("п. 2 «ж» — код 26.01", 'class="key num">26.01', True),
    ("п. 2 «ж» — ссылка на приказ № 449", "от 11.05.2023 № 449", True),
    ("п. 2 «з» — описание товаров, работ, услуг", "Что мы разрабатываем и внедряем", True),
    ("п. 2 «и» — сведения о стоимости", 'id="pricing"', True),
    ("п. 3 — правообладатель", "правообладателем которых является ООО «БИТ»", True),
    ("п. 3 — способы предоставления", "Лицензионный договор", True),
    ("п. 4 — языки программирования", "Языки программирования", True),
    ("п. 4 — инструменты разработки", "Инструменты разработки и эксплуатации", True),
    ("п. 5 — сведения о реестре ПО", "не включены", True),
    ("п. 7 — доступ без регистрации и ПДн", "без регистрации и без передачи персональных данных", True),
]

# Требования сверх нормы, которые всё равно важны
EXTRA = [
    ("конкретные суммы, а не «по запросу»", r"от \d[\d\s ]*₽"),
    ("минимальная стоимость проекта названа", r"Минимальная стоимость проекта"),
    ("оговорка про непубличность оферты", r"не является публичной офертой"),
    ("порядок налогообложения раскрыт", r"Порядок налогообложения"),
    ("дословные формулировки приказа сохранены", r"code-full-text"),
]


def fetch():
    if "--local" in sys.argv:
        import pathlib
        return (pathlib.Path(__file__).resolve().parent.parent / "it-activity.html").read_text(encoding="utf-8")
    res = subprocess.run(
        ["curl", "-s", "--resolve", f"bit-company.ru:443:{ORIGIN}", URL, "-k"],
        capture_output=True, text=True, timeout=30)
    if not res.stdout:
        print("🛑 страница не ответила")
        sys.exit(1)
    return res.stdout


html = fetch()
print(f"источник: {'локальный файл' if '--local' in sys.argv else 'прод, мимо CDN'}")
print(f"размер страницы: {len(html)} символов\n")

missing = []
print("СОСТАВ СВЕДЕНИЙ (приказ № 511):")
for label, needle, required in CHECKS:
    ok = needle in html
    print(f"  {'✅' if ok else '🛑'} {label}")
    if not ok and required:
        missing.append(label)

print("\nСВЕРХ НОРМЫ:")
for label, pattern in EXTRA:
    ok = re.search(pattern, html) is not None
    print(f"  {'✅' if ok else '⚠️ '} {label}")
    if not ok:
        missing.append(label)

# Дословные формулировки должны быть в наличии по числу кодов
codes = len(re.findall(r"code-full-text", html))
print(f"\nдословных формулировок приказа № 449: {codes} (ожидается 6)")
if codes != 6:
    missing.append(f"дословных формулировок {codes}, а не 6")

print()
if missing:
    print(f"🛑 НЕ НАЙДЕНО ({len(missing)}):")
    for m in missing:
        print("  ·", m)
    sys.exit(1)
print("✅ все обязательные сведения на месте")
