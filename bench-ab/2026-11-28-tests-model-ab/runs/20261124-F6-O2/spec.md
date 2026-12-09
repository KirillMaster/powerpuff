# F6: Админка «Интерьеры»

Requirements: FR-010, AS-12
Owned files: frontend/lib/interiorsAdminApi.ts, frontend/app/admin/interiors/page.tsx, frontend/app/admin/page.tsx, frontend/app/admin/interiors/page.test.tsx

## Unit spec

Раздел /admin/interiors (создаёт каталог frontend/app/admin/interiors/; под существующим AdminAuthGuard/AdminPageShell)
и ссылка на него на дашборде админки.
Список визуализаций в порядке SortOrder с превью, alt, типом помещения (русские подписи 7 значений), связанной картиной
и переключателем показа; форма создания/правки: фото (обязательно при создании), alt (обязательно), тип помещения,
картина — существующий ArtworkPicker блога (необязательно), показ; удаление с подтверждением; перестановка
кнопками вверх/вниз → PUT /api/admin/interiors/order со списком id.
Тесты: создание без alt блокируется; сохранение шлёт multipart с alt/roomType/artworkId; «вверх» у второго элемента
шлёт order с переставленными id; удаление после подтверждения вызывает DELETE.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-12
  given: Анжела загрузила интерьер, выбрала картину и включила показ
  when: Посетитель открывает /designers
  then: Интерьер в галерее на заданной позиции со ссылкой на страницу картины
- id: FR-010
  text: Система MUST позволять в админке создавать, редактировать, упорядочивать, скрывать и удалять интерьерные визуализации
    с фото, alt, типом помещения и необязательной связью с картиной
  story_refs:
  - US3
