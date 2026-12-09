# U7: Новые блоки главной и ссылки на квиз

Requirements: FR-007, FR-008, FR-004, AS-10, AS-11, AS-12
Owned files: frontend/components/home/WhyOriginal.tsx, frontend/components/home/QuizInvite.tsx, frontend/components/home/FinalCta.tsx, frontend/components/home/HomeQuizBlocks.test.tsx, frontend/app/HomeClientPage.tsx, frontend/lib/pageTexts.ts, frontend/app/admin/pages/pageFields.ts, frontend/lib/analytics.ts

## Unit spec

Баннер:
- вторая кнопка «Помочь подобрать картину» ведёт на /podbor;
- добавляется строка про единственный экземпляр;
- «Картина на заказ» остаётся в промо-блоке (AC-11).
Новые блоки (компоненты и цвета seaside, AC-12):
- WhyOriginal: заголовок и 5 пунктов why_1..why_5;
- QuizInvite: «Не знаете, какая картина подойдёт?», текст, кнопка на /podbor;
- FinalCta: заголовок, текст, кнопки в /gallery и на /podbor.
Порядок блоков (AC-10): баннер → в наличии → полоса доверия → почему оригинал → подбор → на заказ → галерея → обо мне
→ отзывы → финальный призыв → контакты.
Все тексты через resolveText с запасными значениями из плана маркетолога в pageTexts.ts.
Поля добавляются в pageFields.home, в разделы «Почему оригинал», «Подбор картины», «Финальный призыв»,
плюс поля баннера, на нужных местах.
analytics.ts: Goals.QuizCtaClick. Каждая ссылка на квиз при клике вызывает reachGoal(QuizCtaClick, { block: 'hero'|'invite'|'final' }).
Тесты:
- TS-9: без текстов из админки видны 3 новых блока с текстами по умолчанию и ровно три ссылки href=/podbor;
- значения из админки заменяют тексты по умолчанию;
- клик по каждой ссылке отправляет цель с правильным block;
- порядок data-testid блоков соответствует AC-10.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/018-quiz-home-copy/spec.yaml`
- `specs/018-quiz-home-copy/spec.md`

### spec.yaml: the unit's requirements

- id: AS-10
  given: Посетитель на главной
  when: Он нажимает «Помочь подобрать картину» в баннере, в блоке подбора или в финальном призыве
  then: Открывается квиз; Метрика фиксирует клик с указанием блока
- id: AS-11
  given: Поля новых блоков не заполнены в админке
  when: Посетитель открывает главную
  then: Блоки показаны с текстами по умолчанию из плана маркетолога
- id: AS-12
  given: В админке изменён любой текст главной
  when: Посетитель открывает главную после сохранения
  then: Показан новый текст
- id: FR-004
  text: Система MUST фиксировать в Метрике открытие квиза, первый ответ, отправку и клики по кнопкам подбора с указанием блока
  story_refs:
  - US1
  - US3
- id: FR-007
  text: Главная MUST содержать блоки «Почему выбирают оригинальные картины», «Подбор картины» и финальный призыв со ссылками
    на квиз
  story_refs:
  - US3
- id: FR-008
  text: Каждый видимый текст главной MUST редактироваться в админке и при пустом значении показывать текст по умолчанию
  story_refs:
  - US3
  - US4
