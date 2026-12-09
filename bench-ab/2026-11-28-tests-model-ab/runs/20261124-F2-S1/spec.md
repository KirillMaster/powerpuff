# F2: Флаг публикации — пункт меню и sitemap

Requirements: FR-012, FR-015, AS-10, AS-11
Owned files: frontend/lib/designersPage.ts, frontend/components/navItems.ts, frontend/components/Navigation.tsx, frontend/components/LayoutContent.tsx, frontend/app/layout.tsx, frontend/app/sitemap.ts, frontend/__tests__/designersPublishing.test.tsx

## Unit spec

lib/designersPage.ts: isDesignersPublished(texts) — true только при published === "true"; отсутствие записи/ошибка
загрузки → false (A-5). getDesignersPublished() — серверная загрузка page-content designers с revalidate 60.
navItems: функция getNavItems(designersPublished) вставляет { href: '/designers', label: 'Дизайнерам' } перед
«Контакты» (Q18); layout получает флаг на сервере и передаёт в Navigation (шапка и мобильное меню). Остальные пункты
и порядок не меняются (FR-015). sitemap.ts добавляет https://angelamoiseenko.ru/designers только при флаге.
Тесты: TS-12 — флаг выключен/записи нет → в шапке и мобильном меню нет «Дизайнерам», sitemap без /designers;
TS-13 — флаг включён → пункт со ссылкой /designers перед «Контакты» в обоих меню; TS-18 — sitemap содержит /designers.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-10
  given: Флаг «Страница опубликована» выключен
  when: Посетитель открывает /designers или любую страницу сайта
  then: /designers отвечает 404, пункта «Дизайнерам» нет в шапке и мобильном меню, страницы нет в sitemap
- id: AS-11
  given: Флаг включён
  when: Посетитель открывает любую страницу сайта
  then: Пункт «Дизайнерам» есть в шапке и мобильном меню рядом с существующими разделами, ведёт на /designers; страница в
    sitemap
- id: FR-012
  text: WHILE флаг «Страница опубликована» выключен система MUST отвечать 404 на /designers и MUST NOT показывать пункт меню
    и запись в sitemap; WHILE включён — MUST показывать пункт «Дизайнерам» в шапке и мобильном меню на всех страницах
  story_refs:
  - US3
  - US4
- id: FR-015
  text: Существующие страницы, каталог и карточки картин MUST NOT меняться, кроме добавления пункта меню
  story_refs:
  - US2
