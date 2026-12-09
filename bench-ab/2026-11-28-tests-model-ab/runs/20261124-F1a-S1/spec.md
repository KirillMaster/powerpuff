# F1a: Тексты /designers по умолчанию и ключи контента

Requirements: FR-001, FR-011, AS-13
Owned files: frontend/lib/designersTexts.ts, frontend/lib/pageTexts.ts, frontend/__tests__/designersTexts.test.ts

## Unit spec

frontend/lib/designersTexts.ts: DEFAULT_DESIGNERS_TEXTS — все тексты 8 блоков дословно из specs/019-designers/source-tz.md
(D18; кнопка hero — «Обсудить сотрудничество»): hero (title H1 «Авторская живопись для дизайнеров интерьера», subtitle,
text, button), interiors (title, «Смотреть картину»), steps 1..5 (title/text), formats (title, 2 карточки title/text/button),
why (title, 6 преимуществ title/text), selection (title, список «что прислать», кнопка «Подобрать картину для проекта»),
форма (заголовок «Давайте обсудим ваш проект», подписи полей, подписи 4 форматов, текст согласия, кнопка «Отправить заявку»,
благодарность «Спасибо за обращение! Ваша заявка отправлена. Мы свяжемся с вами в ближайшее время», тексты ошибок,
текст «пришлите материалы в Telegram/MAX» для режима без файлов), final («Создавайте интерьеры с характером», текст, кнопка),
seo_title «Сотрудничество с дизайнерами интерьера — Анжела Моисеенко», seo_description из ТЗ.
Ключи изображений: hero_photo, why_photo_1..4; флаг: published. resolveDesignersTexts(map) — пустое/пробельное значение
→ дефолт (через существующий resolveText). В pageTexts.ts PageKey расширить 'designers'.
Тесты: пустая карта → все дефолты; заданное значение перекрывает; пробелы → дефолт; в дефолтах нет «%», «скидк» и цифр
условий (AC-10); H1-текст совпадает с ТЗ.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-13
  given: Любое текстовое поле страницы пустое в админке
  when: Посетитель открывает /designers
  then: Показан текст по умолчанию из ТЗ маркетолога
- id: FR-001
  text: Система MUST предоставлять страницу /designers из 8 блоков в порядке ТЗ маркетолога с текстами по умолчанию из ТЗ
  story_refs:
  - US2
- id: FR-011
  text: Каждый видимый текст и изображение /designers, включая SEO-заголовок и описание, MUST редактироваться в админке; пустое
    значение MUST показывать значение по умолчанию
  story_refs:
  - US3
  - US4
