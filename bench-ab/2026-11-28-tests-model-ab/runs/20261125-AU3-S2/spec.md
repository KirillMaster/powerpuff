# AU3: TranslationBlock in page content editor

Requirements: FR-007
Owned files: frontend/app/admin/pages/page.tsx, frontend/app/admin/pages/usePageContentEditor.ts, frontend/app/admin/pages/page.test.tsx

## Unit spec

T017 part (Q9).
- Show a TranslationBlock per PageContent row (entityType PageContent, entityId = row Id).
- Verify that usePageContentEditor updates existing rows instead of deleting and recreating them. If it recreates, change it to update by Id. Rows that are genuinely created are queued anew by the backend.
Checks:
- A test asserts that saving an edited text issues an update for the same row id (no delete+create).
- The block renders for each row.
- The existing page-editor tests stay green.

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

- id: FR-007
  text: Админка MUST показывать для каждого переводимого поля английский текст, статус (авто / в очереди / ошибка / вручную
    / устарело) и кнопку «Перевести заново»; английский текст MUST быть редактируемым
  story_refs:
  - US2
### tasks.yaml: tasks of these requirements

- id: T017
  title: Блок English в остальных редакторах (блог, видео, отзывы, интерьеры, тексты страниц)
  story_ref: US2
  requirement_refs:
  - FR-007
  depends_on:
  - T016
  description: "Подключить TranslationBlock в редакторах блога (\x01/admin/blog), видео и категорий видео, отзывов, интерьеров\
    \ и текстов страниц (usePageContentEditor)."
  files:
  - frontend/app/admin/pages/usePageContentEditor.ts
  - frontend/e2e/admin.spec.ts
  acceptance: Блок есть у каждого переводимого поля; Сохранение формы не ждёт перевода
- id: T015
  title: 'Админ-API полей перевода: список, ручная правка, перевести заново'
  story_ref: US2
  requirement_refs:
  - FR-007
  - FR-008
  depends_on:
  - T012
  description: 'TranslationsAdminController (JWT): GET /api/admin/translations по entityType и entityId, PUT /{id} с ручным
    текстом (IsManual=true, Status=Translated), POST /{id}/retranslate (снимает IsManual, ставит Queued).'
  files:
  - backend/MomSite.API/Controllers/AdminController.cs
  - backend/MomSite.Infrastructure/Blog/BlogHtmlSanitizer.cs
  acceptance: Ручной перевод защищён от автоперезаписи; Все эндпоинты требуют JWT
- id: T016
  title: Блок English в формах картин и категорий
  story_ref: US2
  requirement_refs:
  - FR-007
  depends_on:
  - T015
  description: "Компонент \x01/admin/TranslationBlock.tsx (свёрнутый блок English: текст, статус, кнопка Перевести заново,\
    \ редактирование) и подключение в ArtworkFormFields, ArtworkSpecsFields и форму категорий; хук useFieldTranslations."
  files:
  - frontend/components/admin/ArtworkFormFields.tsx
  - frontend/lib/publicSurface.ts
  acceptance: Админка остаётся на русском; Новая картина без перевода показывает блок без ошибок
