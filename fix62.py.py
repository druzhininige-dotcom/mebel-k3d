# -*- coding: utf-8 -*-
"""Публ-62: 8 правок внешнего агента к index.html (публ-61).
Скрипт делает бэкап, применяет каждую правку, печатает ОТЧЁТ.
Если какая-то правка НЕ НАЙДЕНА — файл не ломается, правка помечается."""
import shutil, sys, pathlib

SRC = pathlib.Path("index.html")
BAK = pathlib.Path("index.61.bak.html")

if not SRC.exists():
    print("НЕТ ФАЙЛА index.html рядом со скриптом"); sys.exit(1)

shutil.copy(SRC, BAK)
s = SRC.read_text(encoding="utf-8")
results = []

def fix(name, old, new, count=1):
    """old -> new; помечает OK/НЕ НАЙДЕНО, не роняет скрипт."""
    global s
    n = s.count(old)
    if n >= 1:
        s = s.replace(old, new, count)
        results.append((name, f"OK (вхождений {n})"))
    else:
        results.append((name, "НЕ НАЙДЕНО — шаблон не совпал"))

# 1. Скрыть кнопки автогенерации (CSS — надёжно, не зависит от HTML-разметки)
if "</head>" in s:
    s = s.replace("</head>", "<style>#auto,#rand{display:none!important}</style></head>", 1)
    results.append(("1. Скрыть #auto/#rand (CSS)", "OK"))
else:
    results.append(("1. Скрыть #auto/#rand (CSS)", "НЕ НАЙДЕНО </head>"))

# 2. Носитель варочной — строго oven (было: первый с фасадом)
fix("2. Носитель hob = только oven",
    "var fb=null;for(var i2=0;i2<list.length;i2++)if(!TL[list[i2].t]&&list[i2].t!='corner'){fb=list[i2];break}",
    "var fb=null;for(var i2=0;i2<list.length;i2++){if(list[i2].t==='oven'){fb=list[i2];break}}")

# 3. Защита от рисования на мойке
fix("3. Условие hob: fb.t!=='sink'",
    "if(S.hob&&fb){",
    "if(S.hob&&fb&&fb.t!=='sink'){")

# 4. Габарит панели 600×510 (правило Кости)
fix("4. Панель .58/.5 → .60/.51",
    "mk(.58,.015,.5,dk,hx,.858,-.03)",
    "mk(.60,.015,.51,dk,hx,.858,-.03)")

# 5. Конфорки под новую ширину/глубину
fix("5. Конфорки .13/.11 → .15/.13",
    "bu.position.set(hx+(b%2?.13:-.13),.868,-.03+(b<2?-.11:.11));",
    "bu.position.set(hx+(b%2?.15:-.15),.868,-.03+(b<2?-.13:.13));")

# 6. sync() в drag-ветке схемаТащить (перерисовка чертежа+сметы)
fix("6. sync() после снятьВыбор() в drag",
    "снятьВыбор();\n    toast('«'+NM[тип]+'» переставлен",
    "снятьВыбор();sync();\n    toast('«'+NM[тип]+'» переставлен")

# 7. Шаг drag через реальный масштаб S.k (было: жёсткие 132*0.9)
fix("7. Шаг drag: 132*0.9 → шМм*S.k",
    "var шаг=Math.round((з.дx||0)/(132*0.9));",
    "var шМм=з.о.а[з.о.и].w||W[з.о.а[з.о.и].t]||600;var шаг=Math.round((з.дx||0)/(шМм*(S.k||1e-4)));")

# 7б. Сохранить S.k в планSVG
fix("7б. S.k=k после вычисления масштаба",
    "var k=Math.min((W-слева-справа)/максX, (H-сверху-снизу)/1300);",
    "var k=Math.min((W-слева-справа)/максX, (H-сверху-снизу)/1300);S.k=k;")

# 8. Угловой: тост при прямой + вынос corner при переключении на Прямая
fix("8. corner → корзина при переключении на Прямая",
    "S.shape=r.value;if(S.shape!='l')S.leg=1;",
    "S.shape=r.value;if(S.shape!='l'){S.leg=1;for(var ic=S.m1.length-1;ic>=0;ic--)if(S.m1[ic].t==='corner')S.bin.push(S.m1.splice(ic,1)[0]);}")

# 9. Маркер версии
fix("9. Маркер публ-61 → публ-62", "публ-61", "публ-62")

SRC.write_text(s, encoding="utf-8")

print("\n=== ОТЧЁТ ПРАВОК ПУБЛ-62 ===")
bad = [r for r in results if "НЕ" in r[1]]
for name, st in results:
    print(("  ✓ " if st.startswith("OK") else "  ✗ ") + name + " — " + st)
print(f"\nВсего: {len(results)}, не нашлось шаблонов: {len(bad)}")
print(f"Бэкап: {BAK}")
sys.exit(0 if not bad else 2)