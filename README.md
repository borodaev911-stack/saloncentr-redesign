# Автосалон «Центральный» — premium redesign

Редизайн сайта [saloncentr.ru](https://saloncentr.ru) — премиальный scroll-анимированный лендинг,
построенный на данных конкурентного анализа ниши мультибрендовых автодилеров Москвы.

Сделано навыком **Website Intelligence** (research-driven web build).

## Структура

```
saloncentr/
├── research/
│   ├── 01-client-brand.md         # Извлечение бренда saloncentr.ru
│   ├── 02-competitor-analysis.md  # Анализ топ-5 конкурентов + паттерны
│   ├── 03-build-brief.md          # Мастер-документ сборки (утверждён)
│   └── 04-quality-audit.md        # Финальный аудит
├── competitive-analysis.html      # PDF-ready клиентский отчёт
└── site/
    ├── index.html                 # Главная (one-page premium)
    ├── 404.html
    ├── robots.txt · sitemap.xml
    ├── css/styles.css
    ├── js/main.js                 # GSAP + ScrollTrigger
    └── assets/                    # favicon, og-image, 3D-asset (добавить)
```

## Локальный запуск

```bash
cd site
python3 -m http.server 8080
# открыть http://localhost:8080
```

## Что нужно добавить перед продакшеном (TODO в коде)

- **3D scroll-asset** в hero (`<!-- 3D SCROLL ASSET HERE -->`, 800×800) — сгенерировать
  через навык scroll-stop-builder / image generator.
- **assets/og-image.jpg** (1200×630) и **assets/favicon.ico**.
- **Endpoint формы** заявки + ссылка на политику конфиденциальности.
- Реальные фото авто вместо градиентных плейсхолдеров в карточках.

## Деплой (Vercel / Netlify)

**Netlify:** перетащите папку `site/` в [app.netlify.com/drop](https://app.netlify.com/drop),
либо `netlify deploy --dir=site --prod`.

**Vercel:** `vercel --cwd site` (статический проект, без сборки).

## Стек

HTML5 · CSS (no framework) · Vanilla JS · GSAP 3.12 + ScrollTrigger (CDN).
Mobile-first, semantic HTML, schema `AutoDealer`, OG-теги, `prefers-reduced-motion`.

## Дизайн

- Бренд-красный `#b71c1c` + action `#f0474e`, тёмные премиум-секции `#141414`, paper `#f5f3f0`.
- Заголовки — Unbounded, текст — Inter.
- Trust-стек цифрами над сгибом, «Авто из Китая» как отдельная сцена, scroll-reveal + параллакс.
