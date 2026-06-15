#!/usr/bin/env python3
"""
Phase 2.5 / Step 1 — Seed keyword generation for Автосалон «Центральный».
Reads real brand/model inventory (seo/inventory.json, derived from the site /map)
and expands each into Yandex-Wordstat-ready phrases using intent templates.

Output:
  seo/seed_keywords.txt   — one phrase per line (feed to the Wordstat collector)
  seo/seed_keywords.json  — phrases tagged with brand/model/intent/section for later clustering
"""
import json, re, os

HERE = os.path.dirname(__file__)
CITY = "москва"
YEAR = "2026"

# Intent templates. {b}=brand, {m}=model (readable). section/segment used later for clustering.
# segment: new | used | both ; section: commercial | info ; level: brand | model | trim
BRAND_TEMPLATES = [
    ("{b}",                          "both", "commercial", "brand"),
    ("{b} купить",                   "new",  "commercial", "brand"),
    ("{b} цена",                     "both", "commercial", "brand"),
    ("{b} в наличии",                "new",  "commercial", "brand"),
    ("{b} в кредит",                 "new",  "commercial", "brand"),
    ("{b} с пробегом",               "used", "commercial", "brand"),
    ("{b} официальный дилер " + CITY,"new",  "commercial", "brand"),
    ("{b} отзывы",                   "both", "info",       "brand"),
]
MODEL_TEMPLATES = [
    ("{b} {m}",                      "both", "commercial", "model"),
    ("{b} {m} купить",               "new",  "commercial", "model"),
    ("{b} {m} цена",                 "both", "commercial", "model"),
    ("{b} {m} в наличии",            "new",  "commercial", "model"),
    ("{b} {m} в кредит",             "new",  "commercial", "model"),
    ("{b} {m} комплектации",         "new",  "commercial", "model"),
    ("{b} {m} " + YEAR,              "new",  "commercial", "model"),
    ("{b} {m} с пробегом",           "used", "commercial", "model"),
    ("{b} {m} бу",                   "used", "commercial", "model"),
    ("купить {b} {m} в " + CITY,     "new",  "commercial", "model"),
    ("{b} {m} характеристики",       "both", "info",       "model"),
    ("{b} {m} отзывы",               "both", "info",       "model"),
    ("{b} {m} тест драйв",           "both", "info",       "model"),
]
# Non-brand service / category clusters (money + hubs)
SERVICE_SEEDS = [
    ("автосалон " + CITY,                       "both", "commercial", "hub"),
    ("купить автомобиль " + CITY,               "new",  "commercial", "hub"),
    ("новые автомобили " + CITY,                "new",  "commercial", "hub"),
    ("авто с пробегом " + CITY,                 "used", "commercial", "hub"),
    ("китайские автомобили " + CITY,            "new",  "commercial", "hub"),
    ("китайские автомобили в наличии",          "new",  "commercial", "hub"),
    ("автокредит " + CITY,                      "new",  "commercial", "service"),
    ("авто в кредит без первоначального взноса", "new",  "commercial", "service"),
    ("трейд ин " + CITY,                        "both", "commercial", "service"),
    ("выкуп авто " + CITY,                       "used", "commercial", "service"),
    ("такси в кредит",                          "new",  "commercial", "service"),
    ("автосалон на дмитровском шоссе",          "both", "commercial", "geo"),
]

def readable(slug: str) -> str:
    s = re.sub(r'[_-]+', ' ', slug)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def main():
    inv = json.load(open(os.path.join(HERE, "inventory.json"), encoding="utf-8"))
    rows = []
    seen = set()

    def add(phrase, brand, model, segment, section, level):
        p = re.sub(r'\s+', ' ', phrase).strip().lower()
        if p in seen:
            return
        seen.add(p)
        rows.append({"phrase": p, "brand": brand, "model": model,
                     "segment": segment, "section": section, "level": level,
                     "frequency": None})

    for s, seg, sec, lvl in SERVICE_SEEDS:
        add(s, None, None, seg, sec, lvl)

    for brand, models in inv.items():
        for tpl, seg, sec, lvl in BRAND_TEMPLATES:
            add(tpl.format(b=brand), brand, None, seg, sec, lvl)
        for model in models:
            m = readable(model)
            for tpl, seg, sec, lvl in MODEL_TEMPLATES:
                add(tpl.format(b=brand, m=m), brand, model, seg, sec, lvl)

    with open(os.path.join(HERE, "seed_keywords.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(r["phrase"] for r in rows) + "\n")
    json.dump(rows, open(os.path.join(HERE, "seed_keywords.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"brands: {len(inv)}  models: {sum(len(v) for v in inv.values())}")
    print(f"generated phrases: {len(rows)}")
    from collections import Counter
    print("by section:", dict(Counter(r['section'] for r in rows)))
    print("by segment:", dict(Counter(r['segment'] for r in rows)))

if __name__ == "__main__":
    main()
