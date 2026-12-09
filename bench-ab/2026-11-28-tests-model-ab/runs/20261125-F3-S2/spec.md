# F3: Locale middleware with runtime I18N_EN_ENABLED flag

Requirements: FR-001, FR-014, FR-019, AS-12, AS-18
Owned files: frontend/middleware.ts, frontend/middleware.test.ts, frontend/lib/i18n/flag.ts, frontend/lib/i18n/flag.test.ts

## Unit spec

Full locale routing (T002 frontend part + T005, decisions Q2, D15, D24).
- lib/i18n/flag.ts: isEnEnabled() reads process.env.I18N_EN_ENABLED at call time (runtime, not inlined at build). It returns true only for "true" or "1" and defaults to false.
- Middleware rules:
  - /en and /en/ serve the EN home.
  - /en/... passes through when the flag is on and returns 404 when it is off.
  - /ru/... gets a 301 to the unprefixed path, regardless of the flag.
  - Unprefixed public paths are rewritten to /ru/....
  - Existing legacy redirects (?artwork=, ?video=, ?category=, ?page=, ?q=) run on the path without the prefix. The resulting Location keeps the locale prefix, e.g. /en/gallery?artwork=X -> 301 /en/gallery/<slug> (EC-6).
- Never redirect by Accept-Language, cookie or geo.
- Matcher covers all public paths and excludes: api, _next, admin, internal, static files, sitemap.xml, robots.txt, yml.xml, rss.xml, indexnow-key.
Checks (Jest):
- RU requests behave as before, including all legacy redirects.
- EN gets the same redirects with the /en prefix.
- With the flag off, /en/gallery returns 404.
- /ru/about returns 301 to /about.
- A request with Accept-Language en-US to / is not redirected (AS-18).
- Flipping process.env between calls changes the result without reimporting the module (runtime read).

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

- id: AS-12
  given: Флаг английской версии выключен
  when: Посетитель или робот открывает любую /en/… страницу
  then: Ответ 404; в шапке нет переключателя, плашки нет, в sitemap нет EN-адресов
- id: AS-18
  given: Запрос без Accept-Language или из любой страны
  when: Открывается RU- или EN-страница
  then: Ответ без редиректа на другую локаль
- id: FR-001
  text: Каждая публичная страница MUST иметь английскую версию по адресу /en + тот же путь и параметры; русские адреса MUST
    NOT меняться
  story_refs:
  - US1
  - US5
- id: FR-014
  text: WHILE флаг английской версии выключен система MUST отвечать 404 на /en/… и MUST NOT показывать переключатель, плашку
    и EN-адреса в sitemap; флаг MUST быть выключен по умолчанию
  story_refs:
  - US3
- id: FR-019
  text: Система MUST NOT автоматически перенаправлять посетителей между локалями по языку браузера или геолокации
  story_refs:
  - US5
  - US6
### tasks.yaml: tasks of these requirements

- id: T002
  title: Добавить конфигурацию флага EN и провайдера перевода
  story_ref: US3
  requirement_refs:
  - FR-014
  depends_on: []
  description: Ввести I18N_EN_ENABLED (frontend, рантайм, по умолчанию false) и TRANSLATION_PROVIDER, YANDEX_TRANSLATE_API_KEY,
    YANDEX_FOLDER_ID (backend options, без значений в коде); примеры в env.example.
  files:
  - backend/MomSite.API/Program.cs
  - frontend/middleware.ts
  acceptance: Флаг по умолчанию выключен; Секреты нигде не заданы в коде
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
- id: T034
  title: 'Шапка: LangSwitcher, CTA WhatsApp в EN, переключатель рядом с бургером'
  story_ref: US1
  requirement_refs:
  - FR-002
  - FR-019
  depends_on:
  - T030
  - T005
  description: 'Компонент LangSwitcher (обычная ссылка на двойника текущей страницы, onClick пишет cookie lang на год); в
    Navigation: переключатель перед CTA на десктопе и рядом с бургером на мобильной ширине; в EN CTA = WhatsApp из contactChannels
    вместо PhoneLink; в RU на 1024-1279 телефон - иконка; обновить Navigation.boundary.test.tsx.'
  files:
  - frontend/components/Navigation.tsx
  - frontend/components/PhoneLink.tsx
  - frontend/lib/contactChannels.ts
  acceptance: Переключатель виден на мобиле без открытия меню; RU-шапка не изменилась кроме переключателя при включённом флаге
- id: T037
  title: Sitemap с EN-двойниками и alternates, robots, yml.xml только RU
  story_ref: US5
  requirement_refs:
  - FR-018
  - FR-014
  depends_on:
  - T036
  - T027
  description: "\x01/sitemap.ts: при включённом флаге каждый RU URL (страницы, категории, пагинация, лендинги, блог, видео,\
    \ картины) получает EN-двойника и alternates.languages; поиск вне sitemap; проверить robots и что yml.xml не меняется;\
    \ cacheWarmup обходит EN."
  files:
  - frontend/app/sitemap.test.ts
  - frontend/app/sitemap.ts
  acceptance: Каждый EN URL имеет пару RU; Выключенный флаг убирает EN из sitemap
- id: T042
  title: Плашка предложения английской версии (LangBanner, cookie lang)
  story_ref: US6
  requirement_refs:
  - FR-020
  - FR-019
  depends_on:
  - T025
  description: 'Клиентский LangBanner: после монтирования, нет cookie lang, navigator.languages вне ru, uk, be, kk, не бот
    по User-Agent, флаг включён; ссылка на EN-двойника; закрытие и переход ставят cookie lang на 365 дней; серверного редиректа
    нет.'
  files:
  - frontend/app/[lang]/layout.tsx
  acceptance: Плашка не сдвигает шапку; Роботам плашка не показывается
- id: T043
  title: 'Выкат: ключи Yandex и флаг в compose, секреты GitHub и деплой'
  story_ref: US3
  requirement_refs:
  - FR-014
  - FR-010
  depends_on:
  - T010
  - T002
  description: 'docker-compose.prod.yml: для api переменные TRANSLATION_PROVIDER, YANDEX_TRANSLATE_API_KEY, YANDEX_FOLDER_ID,
    для frontend I18N_EN_ENABLED (по умолчанию false); GitHub Secrets YANDEX_TRANSLATE_API_KEY и YANDEX_FOLDER_ID и передача
    в .env на сервере через deploy.yml и scripts/deploy_remote.sh; docker-compose.yml (dev) c fake; обновить env.production.example.'
  files:
  - .github/workflows/deploy.yml
  - docker-compose.prod.yml
  - scripts/deploy_remote.sh
  acceptance: Секреты только в окружении и GitHub Secrets; Флаг выключен по умолчанию
- id: T044
  title: 'Выкат: массовый перевод, вычитка, включение флага, прогрев и IndexNow'
  story_ref: US3
  requirement_refs:
  - FR-011
  - FR-012
  - FR-014
  - FR-018
  depends_on:
  - T043
  - T035
  - T037
  - T019
  - T023
  - T026
  - T027
  - T033
  - T040
  - T041
  - T042
  - T039
  - T038
  - T020
  description: 'Runbook в specs/021-i18n/quickstart.md и выполнение: проверить оценку на странице Переводы (до 1000 руб.),
    запустить Перевести всё недостающее, дождаться очереди 0 без ошибок, выборочная вычитка владельцем (около 20 картин, главная,
    about), включить I18N_EN_ENABLED, вызвать /internal/revalidate и прогрев, отправить EN-URL в IndexNow, проверить hreflang
    и Search Console.'
  files:
  - specs/021-i18n/quickstart.md
  acceptance: Все поля переведены (не менее 99 процентов) при стоимости до 1000 руб.; Владелец подтвердил вычитку до включения
    флага
