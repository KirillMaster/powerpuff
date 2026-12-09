# F3b: Блоки «Почему», «Подбор под проект», финальный блок

Requirements: FR-001, FR-002, FR-011, AS-8
Owned files: frontend/app/designers/page.tsx, frontend/components/designers/DesignersWhy.tsx, frontend/components/designers/DesignersSelection.tsx, frontend/components/designers/DesignersFinal.tsx, frontend/__tests__/designersBlocks.test.tsx

## Unit spec

Каталог frontend/app/designers/ создан в F3a. «Почему» — H2, 6 преимуществ H3, до 4 фото why_photo_1..4 (пустые не
показываются, без фото блок без изображений; Q19, AC-13), alt из подписи блока. «Подбор под проект» — H2, список
«что прислать», кнопка project_selection/`selection`, ссылка на /gallery (AC-18). Финальный блок — H2, текст, кнопка
general/`final`, ссылки на Telegram и MAX из существующей конфигурации ссылок; MAX не настроен → только Telegram
(D16, EC-6). На странице между ними зарезервирован якорь-секция id="designers-form" (форма появится в F5b). Порядок
секций: hero → (интерьеры) → этапы → форматы → почему → подбор → форма → финал.
Тесты: без фото блок «почему» без img; 2 из 4 фото → 2 img; MAX-ссылка отсутствует при пустой конфигурации;
кнопки selection/final шлют designers_cta с нужным block; ссылка на /gallery есть; порядок секций соответствует AC-7.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-8
  given: Ширина экрана 375 px
  when: Посетитель листает страницу
  then: Все блоки читаемы без горизонтальной прокрутки, этапы и карточки выстроены в колонку
- id: FR-001
  text: Система MUST предоставлять страницу /designers из 8 блоков в порядке ТЗ маркетолога с текстами по умолчанию из ТЗ
  story_refs:
  - US2
- id: FR-002
  text: WHEN посетитель нажимает кнопку призыва на /designers THEN система MUST прокрутить к форме, выбрать формат сотрудничества
    кнопки и отправить цель Метрики designers_cta с идентификатором блока
  story_refs:
  - US1
- id: FR-011
  text: Каждый видимый текст и изображение /designers, включая SEO-заголовок и описание, MUST редактироваться в админке; пустое
    значение MUST показывать значение по умолчанию
  story_refs:
  - US3
  - US4
