# F1b: Раздел «Дизайнерам» в редакторе страниц админки

Requirements: FR-011, AS-13
Owned files: frontend/app/admin/pages/pageFields.ts, frontend/app/admin/pages/page.tsx, frontend/app/admin/pages/designersAdmin.test.tsx

## Unit spec

pageFields.designers: поля сгруппированы withSection по блокам («Первый экран», «Интерьеры», «Этапы», «Форматы»,
«Почему», «Подбор под проект», «Форма», «Финальный блок», «SEO», «Публикация»); каждое текстовое поле — withDefault
с дефолтом из F1a (подсказка DEFAULT_TEXT_HINT); hero_photo и why_photo_1..4 — type 'image'; published — новый тип
'checkbox' (сохраняет "true"/пусто, D7), поддержка рендера чекбокса в admin/pages/page.tsx без изменения остальных типов.
pageNames.designers = 'Дизайнерам'.
Тесты (существующий adminPagesHarness): выбор страницы «Дизайнерам» показывает секции в порядке блоков; у пустого поля
подсказка с дефолтом; переключение чекбокса публикации сохраняет contentKey=published со значением "true";
существующие тесты admin/pages зелёные.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-13
  given: Любое текстовое поле страницы пустое в админке
  when: Посетитель открывает /designers
  then: Показан текст по умолчанию из ТЗ маркетолога
- id: FR-011
  text: Каждый видимый текст и изображение /designers, включая SEO-заголовок и описание, MUST редактироваться в админке; пустое
    значение MUST показывать значение по умолчанию
  story_refs:
  - US3
  - US4
