# SEO Semantic Core pipeline (Phase 2.5)

Search-demand-driven catalog architecture for Автосалон «Центральный».
Three scripts, run in order:

```bash
# 1. Seed generation — expands real brand/model inventory into Wordstat-ready phrases
python3 seo/gen_seed.py
#   inventory.json (88 brands / 682 models, derived from the site /map)
#   -> seed_keywords.txt + seed_keywords.json   (9 582 phrases, tagged brand/model/intent)

# 2. Frequencies from Yandex Wordstat via Yandex Direct API  ← NEEDS A TOKEN
export YANDEX_DIRECT_TOKEN=...        # Yandex Direct OAuth token
python3 seo/wordstat_collect.py       # fills `frequency` in seed_keywords.json (GeoID 213 = Москва)
#   (re-runnable: skips phrases already filled; --limit N to test on a slice)

# 3. Clustering -> landing pages, catalog structure, link map, geo plan
python3 seo/process_core.py
#   -> research/02b-semantic-core.md        (new/used split, clusters, frequencies)
#   -> research/02c-catalog-architecture.md (hub-and-spoke, internal-link scheme, geo-content)
```

Steps 1 and 3 run without a token (frequencies show as `pending`, pages ranked by key count).
After step 2 fills real frequencies, re-run step 3 — pages get ranked by real monthly demand and the
`MIN_FREQ = 200/mo` threshold in `process_core.py` is applied.

## Status
- [x] Step 1 — seed generated (9 582 phrases)
- [ ] Step 2 — **needs `YANDEX_DIRECT_TOKEN`** (Wordstat cannot be scraped directly)
- [x] Step 3 — structure built (frequencies pending)

## Maps to the 7-step idea
1. Сбор ключей из Вордстат → `wordstat_collect.py`
2. Топ марок/моделей, мин. частота 200 → `MIN_FREQ` filter + ranking in `process_core.py`
3. Фильтр New / Used (явные + неявные маркеры) → `segment_of()` in `process_core.py`
4. Группировка по смыслу → посадочные → clustering in `process_core.py` (`02b`)
5. Структура каталога → `02c-catalog-architecture.md` §1
6. Перелинковка по весу частотности → `02c` §2
7. Гео-контент на некоммерческих страницах → `02c` §3
