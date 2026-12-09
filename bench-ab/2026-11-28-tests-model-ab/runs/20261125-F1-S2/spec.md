# F1: Fonts module and standalone admin root layout

Requirements: FR-001
Owned files: frontend/lib/fonts.ts, frontend/app/layout.tsx, frontend/app/admin/layout.tsx, frontend/components/LayoutContent.tsx

## Unit spec

Prepare two root layouts (public and admin) without visible changes (T003).
- Move localFont and lazyFontFaces from frontend/app/layout.tsx into frontend/lib/fonts.ts and import them from there.
- frontend/app/admin/layout.tsx becomes its own root layout: <html lang="ru">, body with the same font classes, Providers, Toaster, AdminAuthGuard as today. The admin must not depend on the public root layout.
- LayoutContent stops special-casing /admin if that branch is no longer reachable. Keep it if it is still needed.
Checks: existing Jest tests for admin and LayoutContent stay green. A new test asserts the admin layout renders html lang="ru" and the same font class names as the public layout. tsc --noEmit passes.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/021-i18n/pp/spec.yaml`
- `specs/021-i18n/pp/plan.yaml`
- `specs/021-i18n/pp/tasks.yaml`
- `specs/021-i18n/pp/contracts.yaml`
- `specs/021-i18n/pp/data-model.yaml`
- `specs/021-i18n/pp/research.md`
- `specs/021-i18n/pp/quickstart.md`
- `specs/021-i18n/pp/prepare/`

### spec.yaml: the unit's requirements

- id: FR-001
  text: Каждая публичная страница MUST иметь английскую версию по адресу /en + тот же путь и параметры; русские адреса MUST
    NOT меняться
  story_refs:
  - US1
  - US5
### tasks.yaml: tasks of these requirements

- id: T003
  title: Вынести шрифты и оболочку html для двух корневых layout
  story_ref: US1
  requirement_refs:
  - FR-001
  depends_on: []
  description: "Вынести localFont и lazyFontFaces из \x01/layout.tsx в \x01/fonts.ts; сделать \x01/admin/layout.tsx собственным\
    \ корневым layout (html lang=ru, body, Providers, Toaster) без изменения вида админки."
  files:
  - frontend/app/admin/layout.tsx
  - frontend/app/layout.tsx
  - frontend/components/LayoutContent.tsx
  acceptance: Админка выглядит и работает как раньше; Шрифты определены в одном модуле
- id: T004
  title: Перенести публичные страницы в frontend/app/[lang] без изменения поведения
  story_ref: US1
  requirement_refs:
  - FR-001
  depends_on:
  - T003
  description: "git mv всех публичных страниц и колокейтед-тестов из app в \x01/[lang]/ (кроме admin, sitemap.ts, robots.txt,\
    \ yml.xml, indexnow-key.txt, internal, blog/rss.xml); \x01/layout.tsx -> \x01/[lang]/layout.tsx с html lang из params\
    \ и generateStaticParams ru/en, dynamicParams=false; \x01/not-found.tsx -> [lang]/not-found.tsx; добавить [lang]/[...rest]/page.tsx\
    \ с notFound(); исправить импорты."
  files:
  - frontend/app/layout.tsx
  - frontend/app/not-found.tsx
  - frontend/lib/publicSurface.ts
  acceptance: Все существующие Jest-тесты проходят после переноса; tsc --noEmit без ошибок; История файлов сохранена (rename)
- id: T005
  title: 'Расширить middleware: rewrite RU на /ru, пропуск /en, флаг, обёртка legacy-редиректов'
  story_ref: US1
  requirement_refs:
  - FR-001
  - FR-014
  - FR-019
  depends_on:
  - T002
  - T004
  description: 'Переписать middleware.ts: локаль по префиксу /en, внутренний rewrite остальных публичных путей на /ru, 301
    с /ru/... на путь без префикса, 404 для /en/... при выключенном флаге; существующие редиректы (artwork, video, category,
    page, q) выполняются над путём без префикса, результат получает префикс локали; расширить matcher (исключить api, _next,
    admin, статику, служебные маршруты).'
  files:
  - frontend/middleware.test.ts
  - frontend/middleware.ts
  acceptance: RU-запросы ведут себя как раньше, включая legacy-редиректы; EN-запросы получают те же редиректы с префиксом
    /en; При выключенном флаге /en/... отвечает 404
- id: T006
  title: Починить служебные маршруты, прогрев и ревалидацию под [lang]
  story_ref: US1
  requirement_refs:
  - FR-001
  - FR-018
  depends_on:
  - T005
  description: Проверить и поправить /internal/revalidate (revalidatePath для /ru и /en либо layout), cacheWarmup обходит
    EN-URL из sitemap, sitemap.ts, robots, yml.xml, rss остаются доступными; задокументировать результат проверки revalidatePath.
  files:
  - frontend/app/internal/revalidate/route.ts
  - frontend/e2e/ssr-cache.spec.ts
  - frontend/lib/cacheWarmup.ts
  acceptance: После ревалидации обновляются страницы обеих локалей; Служебные маршруты работают без префикса
- id: T027
  title: Перевести на английский SEO-лендинги /kartiny/* (frontend/lib/landings.ts)
  story_ref: US1
  requirement_refs:
  - FR-001
  - FR-004
  depends_on:
  - T025
  description: "Разово перевести тексты \x01/landings.ts (label, title, description, h1, intro, lead блоков, FAQ) в \x01/landings.en.ts\
    \ или локализованную структуру; страницы [lang]/kartiny/[slug] берут язык из params; slug не меняются; EN-лендинги входят\
    \ в sitemap и hreflang."
  files:
  - frontend/app/[lang]/kartiny/[slug]/page.tsx
  - frontend/lib/landings.ts
  acceptance: Все лендинги доступны на /en/kartiny/slug; Структура и slug совпадают с RU
- id: T029
  title: 'Слой данных фронтенда: параметр lang во всех публичных геттерах и ключах кэша'
  story_ref: US1
  requirement_refs:
  - FR-006
  - FR-001
  depends_on:
  - T021
  - T022
  - T025
  description: "\x01/useApi.ts (getHomeData, getGalleryData, getAboutData, getPrivacyData, getPageContent, getContactsData,\
    \ footer, videos, reviews, how-to-buy, search), \x01/blogApi.ts, designersApi.ts, interiorsApi.ts, useGalleryCards.ts\
    \ получают lang и добавляют locale=en только для EN; ключи react-query включают lang."
  files:
  - frontend/hooks/useApi.ts
  - frontend/lib/blogApi.ts
  acceptance: RU-запросы неизменны; Ключи кэша разделены по языку
