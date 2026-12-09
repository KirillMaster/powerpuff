# U5b: Отправка квиза — контакт, валидация, благодарность, ошибка

Requirements: FR-002, FR-003, FR-004, AS-2, AS-3, AS-4, AS-5, AS-6
Owned files: frontend/components/quiz/QuizContactStep.tsx, frontend/components/quiz/QuizResult.tsx, frontend/components/quiz/QuizFlow.tsx, frontend/components/quiz/QuizSubmit.test.tsx, frontend/lib/analytics.ts

## Unit spec

QuizContactStep:
- «Имя» (необязательно), «Телефон или ник в мессенджере» (обязательно);
- текст согласия со ссылкой на /privacy;
- подписи берутся из resolveQuizTexts.
Отправка через существующий sendContactMessage (A-2, нового эндпоинта нет). Формат запроса — как у OrderForm:
тема «Подбор картины (квиз)», текст из buildQuizMessage, контакт в поле телефона, имя, ...getStoredUtm().
Пока сервер не ответил, кнопка заблокирована (AC-15).
Пустой контакт: поле помечено ошибкой (aria-invalid), запрос не отправляется.
Ответ сервера:
- успех: reachGoal(Goals.QuizSubmit, utm) и экран благодарности (QuizResult). На экране кнопка Telegram botLink('quiz'),
  кнопка MAX maxBotLink('quiz') — только если она не null (EC-4), и ссылка на /gallery;
- ошибка (сеть, 429): текст ошибки из админки, ссылки на Telegram/MAX. Ответы и контакт сохранены, повторная отправка возможна.
Тесты (sendContactMessage и reachGoal замоканы):
- TS-2: запрос содержит тему квиза, строки «вопрос: ответ» и UTM; показан экран благодарности; отправлена цель QuizSubmit;
- TS-3: пустой контакт — запроса нет, поле с ошибкой;
- TS-4: ошибка 429 — показаны ошибка и ссылки на мессенджеры, «Назад» показывает прежние ответы, повторная отправка уходит;
- двойной клик даёт один вызов sendContactMessage;
- при пустом MAX_BOT_USERNAME ссылки MAX нет.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/018-quiz-home-copy/spec.yaml`
- `specs/018-quiz-home-copy/spec.md`

### spec.yaml: the unit's requirements

- id: AS-2
  given: Посетитель ответил на все вопросы
  when: Он вводит имя и телефон/мессенджер и нажимает кнопку отправки
  then: Показан экран благодарности; Анжела получает заявку с темой «Подбор картины (квиз)» и всеми вопросами и ответами
- id: AS-3
  given: Контакт не заполнен
  when: Посетитель нажимает кнопку отправки
  then: Поле подсвечено, заявка не отправлена
- id: AS-4
  given: Отправка завершилась ошибкой (сеть, лимит частоты)
  when: Посетитель нажимает кнопку отправки
  then: Показана понятная ошибка и альтернатива — написать в Telegram/MAX; ответы не потеряны, можно повторить
- id: AS-5
  given: Заявка отправлена
  when: Посетитель видит экран благодарности
  then: Предложено продолжить в Telegram или MAX (бот с меткой quiz) и посмотреть галерею
- id: AS-6
  given: Посетитель пришёл по рекламной ссылке с UTM-метками
  when: Он отправляет квиз
  then: Заявка содержит его UTM-метки первого визита, как у обычных форм
- id: FR-002
  text: 'WHEN посетитель отправляет квиз с заполненным контактом THEN система MUST сохранить заявку и уведомить Анжелу теми
    же каналами, что и форма контактов, с темой «Подбор картины (квиз)» и парами «вопрос: ответ»'
  story_refs:
  - US1
- id: FR-003
  text: Система MUST NOT отправлять квиз без контакта и MUST сохранять ответы при ошибке отправки
  story_refs:
  - US1
- id: FR-004
  text: Система MUST фиксировать в Метрике открытие квиза, первый ответ, отправку и клики по кнопкам подбора с указанием блока
  story_refs:
  - US1
  - US3
