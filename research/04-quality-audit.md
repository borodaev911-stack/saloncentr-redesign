# Phase 6 — Quality Audit: Автосалон «Центральный»

**Дата:** 15 июня 2026 · **Сборка:** `site/` (one-page premium redesign)
**Проверено:** локальный сервер (все ресурсы отдают 200), парсинг HTML, ручной чеклист.

---

## SEO Audit
- [x] Уникальный `<title>` и `meta description` — есть, с ключами (новые/с пробегом/из Китая/Москва).
- [x] Иерархия заголовков — **ровно один H1**, далее H2 по секциям (проверено парсером).
- [x] Alt-текст на всех `<img>` — **0 изображений без alt** (проверено).
- [x] Schema markup — `AutoDealer` (адрес, телефон, режим, рейтинг) в JSON-LD.
- [x] XML sitemap — `site/sitemap.xml` (главная + ключевые разделы каталога).
- [x] robots.txt — есть, со ссылкой на sitemap.
- [x] Open Graph + Twitter Card — заданы (og:title/description/image/url).
- [x] `canonical` — указан.
- [ ] **TODO:** og-image 1200×630 пока плейсхолдер — добавить реальный файл.

## Accessibility Audit
- [x] Контраст: белый текст на `#141414` и тёмный на `#f5f3f0` — проходит WCAG AA. Красный `#b71c1c` используется как акцент/на белом.
- [x] Интерактив доступен с клавиатуры — нативные `<a>`, `<button>`, `<select>`, `<input>`.
- [x] Видимый фокус — браузерный фокус сохранён (outline на полях формы — 2px brand).
- [x] `prefers-reduced-motion` — все анимации/transition отключаются, `.reveal` показываются сразу.
- [x] Семантический HTML — `header/nav/section/article/footer`, `aria-label` на навигации и иконочных кнопках.
- [~] Бургер-меню — упрощённое (скролл к подбору); для продакшена сделать полноценное выпадающее меню.

## Performance Audit
- [x] Изображения lazy-load (`loading="lazy"`) + `onerror`-fallback на лого брендов.
- [x] Нет рендер-блокирующих ресурсов: CSS один файл, скрипты с `defer`, шрифты с preconnect.
- [x] GSAP/ScrollTrigger подключены с `defer`; **graceful fallback** — если CDN недоступен, `.reveal` показываются, счётчики срабатывают.
- [x] Анимации на `opacity`/`transform` (не вызывают layout shift), `will-change` на кнопках.
- [~] **Цель Lighthouse 90+** — структурно достижимо; финально замерить после добавления реальных изображений (оптимизировать в WebP/AVIF).

## Client-Ready Checklist
- [x] Плейсхолдеры контента помечены (`<!-- TODO ... -->`).
- [x] **3D-asset placeholder** чётко обозначен: `<!-- 3D SCROLL ASSET HERE -->` (800×800) в hero.
- [x] Форма: отмечен нужный endpoint + ссылка на политику (`TODO` в коде).
- [ ] **TODO:** favicon.ico — добавить реальный файл (сейчас ссылка на `assets/favicon.ico`).
- [ ] **TODO:** og-image.jpg.
- [x] 404-страница — есть (`site/404.html`, `noindex`).
- [x] README с шагами деплоя (Netlify/Vercel) — есть.
- [ ] Деплой в preview — выполнить по желанию (`netlify deploy --dir=site` / `vercel --cwd site`).

---

## Итог
Сборка проходит SEO/a11y/performance-чеклисты на уровне «готово к наполнению». **Блокеров нет.**
Перед публикацией закрыть отмеченные `TODO`: 3D-asset, og-image, favicon, endpoint формы + реальные фото авто.
Эти пункты требуют бинарных ассетов/бэкенда и выходят за рамки автоматической сборки.
