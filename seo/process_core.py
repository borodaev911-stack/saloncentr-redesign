#!/usr/bin/env python3
"""
Phase 2.5 / Steps 3-7 — Turn seed_keywords.json into:
  research/02b-semantic-core.md       (new/used split, clusters -> landing pages, frequencies)
  research/02c-catalog-architecture.md (hub-and-spoke structure, internal-link map, geo plan)

Runs with or without frequencies. If frequencies are still None it reports them as
"pending" and ranks by phrase count; once wordstat_collect.py has filled them, re-run
to rank pages by real search demand and apply the MIN_FREQ threshold.
"""
import json, os, re
from collections import defaultdict

HERE = os.path.dirname(__file__)
ROOT = os.path.dirname(HERE)
SEED = os.path.join(HERE, "seed_keywords.json")
MIN_FREQ = 200  # minimum monthly frequency to keep a phrase (applied only when data exists)

USED_MARKERS = ["с пробегом", "б/у", " бу", "подержан", "пробег", "выкуп"]
NEW_MARKERS  = ["новый", "новые", "в наличии", "комплектаци", "конфигуратор", "2026", "официальный дилер"]

def segment_of(row):
    """Refine new/used from explicit markers, else fall back to template tag."""
    p = row["phrase"]
    if any(m in p for m in USED_MARKERS):
        return "used"
    if any(m in p for m in NEW_MARKERS):
        return "new"
    return row.get("segment", "both")

def freq(row):
    f = row.get("frequency")
    return f if isinstance(f, int) else 0

def has_freq(rows):
    return any(isinstance(r.get("frequency"), int) for r in rows)

def main():
    rows = json.load(open(SEED, encoding="utf-8"))
    have_freq = has_freq(rows)

    # apply min-frequency threshold only when we actually have data
    kept = [r for r in rows if (not have_freq) or freq(r) >= MIN_FREQ or r.get("frequency") is None]
    dropped = len(rows) - len(kept)

    # --- cluster: each landing page keyed by (level, brand, model|section) ---
    pages = defaultdict(lambda: {"keys": [], "new": 0, "used": 0, "freq": 0})
    for r in kept:
        seg = segment_of(r)
        lvl = r["level"]
        if lvl == "model":
            key = ("model", r["brand"], r["model"])
        elif lvl == "brand":
            key = ("brand", r["brand"], None)
        else:  # hub / service / geo
            key = (lvl, r.get("section"), r["phrase"] if lvl in ("hub", "service", "geo") else None)
        pg = pages[key]
        pg["keys"].append(r["phrase"])
        pg["freq"] += freq(r)
        if seg == "used": pg["used"] += 1
        elif seg == "new": pg["new"] += 1

    def rank(items):
        return sorted(items, key=lambda kv: (kv[1]["freq"], len(kv[1]["keys"])), reverse=True)

    model_pages = rank([(k, v) for k, v in pages.items() if k[0] == "model"])
    hub_pages   = rank([(k, v) for k, v in pages.items() if k[0] in ("hub", "service", "geo")])

    # brand hubs: rank by real demand when available, else by model-range breadth (proxy)
    models_per_brand = defaultdict(int)
    for (lvl, brand, model), v in model_pages:
        models_per_brand[brand] += 1
    brand_pages = sorted(
        [(k, v) for k, v in pages.items() if k[0] == "brand"],
        key=lambda kv: (kv[1]["freq"], models_per_brand[kv[0][1]], len(kv[1]["keys"])),
        reverse=True)

    fnote = "реальная частота (Wordstat)" if have_freq else "частоты ещё не собраны (pending) — ранжирование по числу ключей"

    # models grouped by brand for structure
    models_by_brand = defaultdict(list)
    for (lvl, brand, model), v in model_pages:
        models_by_brand[brand].append((model, v))

    # ---------- 02b: semantic core ----------
    L = []
    L.append("# Phase 2.5 — Семантическое ядро (Яндекс Вордстат)\n")
    L.append(f"**Источник частот:** {fnote}.  \n**Порог:** ≥{MIN_FREQ}/мес (применяется при наличии данных).\n")
    L.append(f"**Сид-фраз всего:** {len(rows)} · оставлено после фильтра: {len(kept)} · отброшено по частоте: {dropped}\n")
    L.append(f"**Посадочных страниц получено:** {len(pages)} (бренд-хабы: {len(brand_pages)}, модели: {len(model_pages)}, хабы/сервисы/гео: {len(hub_pages)})\n")

    new_keys = sum(1 for r in kept if segment_of(r) == "new")
    used_keys = sum(1 for r in kept if segment_of(r) == "used")
    both_keys = sum(1 for r in kept if segment_of(r) == "both")
    L.append("## Разделение New / Used\n")
    L.append(f"- **Новые авто:** {new_keys} ключей — маркеры: новый, в наличии, комплектации, конфигуратор, 2026, официальный дилер\n"
             f"- **С пробегом:** {used_keys} ключей — маркеры: с пробегом, б/у, бу, подержанный, пробег, выкуп\n"
             f"- **Общие (both):** {both_keys} ключей — распределяются на обе ветки или по доминирующему модификатору\n")

    L.append("## Топ посадочных страниц по спросу\n")
    L.append("### Хабы и сервисы\n| Страница (кластер) | Ключей | Частота | Сегмент |\n|---|--:|--:|---|")
    for k, v in hub_pages[:15]:
        seg = "used" if v["used"] > v["new"] else "new" if v["new"] > v["used"] else "both"
        fval = v["freq"] if have_freq else "pending"
        L.append(f"| {k[2] or k[1]} | {len(v['keys'])} | {fval} | {seg} |")
    L.append("\n### Бренд-хабы (топ-20)\n| Бренд | Ключей | Частота |\n|---|--:|--:|")
    for k, v in brand_pages[:20]:
        fval = v["freq"] if have_freq else "pending"
        L.append(f"| {k[1]} | {len(v['keys'])} | {fval} |")
    L.append("\n### Модели (топ-30)\n| Бренд / Модель | Ключей | Частота | Сегмент |\n|---|--:|--:|---|")
    for k, v in model_pages[:30]:
        seg = "used" if v["used"] > v["new"] else "new" if v["new"] > v["used"] else "both"
        fval = v["freq"] if have_freq else "pending"
        L.append(f"| {k[1]} {k[2]} | {len(v['keys'])} | {fval} | {seg} |")
    open(os.path.join(ROOT, "research", "02b-semantic-core.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---------- 02c: catalog architecture ----------
    A = []
    A.append("# Phase 2.5 — Архитектура каталога, перелинковка, гео-контент\n")
    A.append("## 1. Структура (hub-and-spoke)\n")
    A.append("```\n/")
    A.append("├── /catalog                      [хаб: новые авто] ← новые-ключи")
    A.append("│   ├── /catalog/{brand}          [бренд-хаб] ← {brand} купить/цена/в наличии")
    A.append("│   │   └── /catalog/{brand}/{model}   [модель] ← {brand} {model} ...")
    A.append("│   │        └── /.../{trim}       [комплектация] ← {model} комплектации")
    A.append("├── /sprobegom                    [хаб: с пробегом] ← used-ключи")
    A.append("│   └── /sprobegom/{brand}/{model}")
    A.append("├── /kitayskie-avtomobili         [категория: авто из Китая]")
    A.append("├── /credit · /tradein · /buyoutcar · /taxi   [сервисные хабы]")
    A.append("├── /deals                        [спецпредложения]")
    A.append("└── /blog · /tth (характеристики) [инфо-раздел: гео-контент]")
    A.append("```\n")
    A.append(f"Бренд-хабов: **{len(models_by_brand)}**. Пример наполнения хаба моделями (по спросу):\n")
    top_brand = brand_pages[0][0][1] if brand_pages else None
    if top_brand and models_by_brand.get(top_brand):
        A.append(f"**/catalog/{top_brand}/** →")
        for model, v in sorted(models_by_brand[top_brand], key=lambda mv: mv[1]['freq'], reverse=True)[:8]:
            fval = v["freq"] if have_freq else "pending"
            A.append(f"  - /{top_brand}/{model}  (частота: {fval})")
    A.append("\n## 2. Схема перелинковки (передача веса)\n")
    A.append("Принцип: внутренний вес течёт **к высокочастотным коммерческим страницам**.\n")
    A.append("- **Силосы по бренду:** модели бренда линкуются только внутри своего бренд-хаба + вверх на хаб (а не крест-накрест между брендами) — концентрирует тематический вес.\n"
             "- **Главная → топ-хабы:** в меню/блоках главной ссылки на самые частотные хабы (новые, авто из Китая, кредит) — по убыванию частоты.\n"
             "- **Бренд-хаб → модели:** блок «Популярные модели», порядок = по частоте (см. таблицы 02b).\n"
             "- **Длинный хвост / инфо → деньги:** статьи и страницы характеристик (`/tth`, `/blog`) ссылаются на коммерческую модель/бренд (анкор = высокочастотный ключ).\n"
             "- **Перекрёстные ссылки трим↔трим** внутри модели; **хлебные крошки** на всех уровнях (бренд → модель → трим).\n"
             "- **Спецпредложения** линкуются на соответствующие модельные страницы (передаёт коммерческий сигнал).\n")
    A.append("## 3. Гео-контент (некоммерческие страницы)\n")
    A.append("На `/blog`, `/tth` (характеристики), FAQ — размещать гео-модифицированный контент, "
             "не каннибализируя коммерческие страницы:\n")
    A.append("- Гео-модификаторы: Москва + округа/районы (САО, Дмитровское шоссе, Лобня, Долгопрудный, Химки) и «у официального дилера в Москве».\n"
             "- Форматы: «где купить {brand} {model} в Москве», «{model}: цены и наличие в Москве 2026», обзоры/сравнения с гео-врезкой, FAQ по кредиту/трейд-ин в Москве.\n"
             "- Каждая инфо-страница ссылается вверх на коммерческий хаб/модель → конвертирует видимость в трафик на деньги.\n")
    open(os.path.join(ROOT, "research", "02c-catalog-architecture.md"), "w", encoding="utf-8").write("\n".join(A) + "\n")

    print(f"have_freq={have_freq}  pages={len(pages)} (brand={len(brand_pages)} model={len(model_pages)} hub={len(hub_pages)})")
    print("wrote research/02b-semantic-core.md and research/02c-catalog-architecture.md")

if __name__ == "__main__":
    main()
