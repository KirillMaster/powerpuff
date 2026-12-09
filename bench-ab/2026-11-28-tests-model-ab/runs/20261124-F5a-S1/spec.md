# F5a: Выбор файлов формы с проверкой в браузере

Requirements: FR-004, AS-4
Owned files: frontend/lib/designersFiles.ts, frontend/components/designers/DesignersFilePicker.tsx, frontend/__tests__/designersFiles.test.tsx

## Unit spec

lib/designersFiles.ts: addFiles(current, incoming) → { accepted, rejected[{name, reason: type|size|count}] };
allowlist расширений jpg/jpeg/png/webp/heic/pdf, размер ≤ 15×1024×1024 включительно, всего ≤5; уже выбранные
файлы сохраняются. DesignersFilePicker: input type=file multiple с accept, список выбранных с удалением, причины
отклонения текстами из F1a; проп disabled-режима не нужен (скрытие решает форма).
Тесты: TS-3 — 6 файлов, один .exe, один 20 МБ → принято 4 допустимых (не больше 5), для .exe — тип, для 20 МБ —
размер; при 5 принятых следующий файл → count; удаление файла освобождает слот.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-4
  given: Посетитель выбирает файл недопустимого типа, больше 15 МБ или шестой файл
  when: Файл добавляется в форму
  then: Файл не принят, показана причина (тип, размер или лимит количества); остальные выбранные файлы сохранены
- id: FR-004
  text: Система MUST принимать до 5 файлов по ≤15 МБ типов jpg/jpeg/png/webp/heic/pdf, проверяя тип по содержимому, и MUST
    отклонять заявку целиком при нарушении
  story_refs:
  - US1
