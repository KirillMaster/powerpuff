# F7: Админка сообщений — фильтр по источнику, поля и вложения дизайнера

Requirements: FR-013, FR-005, AS-6
Owned files: frontend/app/admin/messages/page.tsx, frontend/components/MessagesList.tsx, frontend/__tests__/adminMessagesSource.test.tsx

## Unit spec

Фильтр «Все / Квиз / Дизайнеры / Контакты» → ?source= в GET /api/admin/messages. У заявки дизайнера показаны компания,
email, формат (русская подпись), время согласия и список вложений (имя, размер); клик по вложению запрашивает
GET /api/admin/messages/{id}/attachments/{attId} и открывает полученный url (скачивание). Кнопка удаления сообщения
с подтверждением → DELETE /api/admin/messages/{id}.
Тесты: TS-16 — выбор «Дизайнеры» шлёт source=designers и показывает только заявки дизайнеров с вложениями;
клик по вложению вызывает admin-эндпоинт и открывает url; удаление вызывает DELETE и убирает запись из списка.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-6
  given: Анжела открывает заявку дизайнера в админке
  when: Она нажимает на вложение
  then: Файл скачивается; без авторизации в админке файл недоступен по прямому адресу хранилища
- id: FR-005
  text: 'Система MUST хранить вложения в закрытом хранилище и выдавать временные ссылки: в уведомлениях со сроком 30 дней,
    в админке — только авторизованному администратору'
  story_refs:
  - US1
  - US3
- id: FR-013
  text: Список сообщений в админке MUST фильтроваться по источнику (квиз, дизайнеры, контакты) и показывать поля и вложения
    заявки дизайнера
  story_refs:
  - US3
