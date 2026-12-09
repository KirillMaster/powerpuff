# F4: Галерея интерьеров с лайтбоксом и фолбэк первого экрана

Requirements: FR-009, FR-014, AS-7, AS-9, AS-12
Owned files: frontend/lib/interiorsApi.ts, frontend/components/designers/InteriorsGallery.tsx, frontend/components/designers/DesignersHero.tsx, frontend/app/designers/page.tsx, frontend/__tests__/interiorsGallery.test.tsx

## Unit spec

lib/interiorsApi.ts — серверная загрузка GET /api/public/interiors (revalidate 60), ошибка → [].
InteriorsGallery: H2 «Искусство, которое становится частью интерьера», сетка адаптивных next/image с lazy и alt из
админки; клик открывает существующий LazyLightbox с подписью (название связанной картины, иначе подпись типа
помещения — D3), стрелки/свайп, Esc и кнопка закрытия; у связанного интерьера ссылка «Смотреть картину» на
/gallery/{slug}. Пустой список → блок не рендерится (AS-9). Сбой загрузки одного изображения не ломает страницу.
Hero без hero_photo показывает первый видимый интерьер; если нет и его — без изображения, og:image дефолтный (D19).
Тесты: TS-9 — 3 интерьера, один связан → 3 изображения, одна ссылка на страницу картины, блоки в порядке AC-7;
TS-10 — клик по второму → открыт лайтбокс со вторым, Esc → закрыт; [] → секции галереи нет; hero-фолбэк на первый интерьер.

## Shared spec (context only; build just the unit above)

The full spec is too large to inline. Below: only the items this unit references. Read the source files for anything else you need (never implement other units):
- `specs/019-designers/spec.yaml`
- `specs/019-designers/spec.md`

### spec.yaml: the unit's requirements

- id: AS-7
  given: Посетитель на /designers
  when: Он кликает по интерьерному изображению
  then: Изображение открывается в увеличении с подписью; переключение стрелками/свайпом; закрытие по Esc и кнопке; если визуализация
    связана с картиной — есть ссылка на её страницу
- id: AS-9
  given: В админке нет ни одной видимой интерьерной визуализации
  when: Посетитель открывает страницу
  then: Блок галереи интерьеров скрыт, остальные блоки на месте
- id: AS-12
  given: Анжела загрузила интерьер, выбрала картину и включила показ
  when: Посетитель открывает /designers
  then: Интерьер в галерее на заданной позиции со ссылкой на страницу картины
- id: FR-009
  text: Галерея интерьеров MUST показывать до 8 видимых интерьерных визуализаций по порядку из админки с увеличением по клику
    и ссылкой на связанную картину, если она опубликована
  story_refs:
  - US2
- id: FR-014
  text: Страница /designers MUST иметь уникальные title и description, абсолютный canonical, Open Graph, иерархию H1–H3, alt
    у всех изображений и серверный рендеринг
  story_refs:
  - US4
