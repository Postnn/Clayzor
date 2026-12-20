# P15 · Счета, склады, CertificateNP и внешние редакторы

Дата: 20.12.2026.

## Реализация

- `PersonDossierSections` выделяет Stores из плоского общего вывода: группировка по `Caption` внутри уже отфильтрованного `TabId`, подпись группы, отдельная строка для каждой записи, автор и общий `ClayLocalTime`.
- `Link` используется только для перехода/подсказки связанного лица; `Id` — для редактируемой записи. Одинаковое лицо в разных группах не смешивает команды. Безопасные `resourceRef` из прежнего общего вывода сохранены.
- CertificateNP выводится плоско, без группировки по Caption. Обе команды используют метаданные `EditForm`/`FormUrl`, `UrlParameters` и `URI_store_person`; ID строки и sectionId добавляются только после успешного разрешения адреса.
- Недоступный URI отключает конкретную кнопку с причиной, остальные секции читаются. Успешный items-возврат вызывает `ApplySectionChangeAsync` и `RefreshAsync(sectionId)`, а не общий Reload. Отмена/пустой результат не вызывают SQL и не меняют DOM.
- CRUD Stores и отдельное приложение Stores не создавались.

## Проверки

`PersonDossierP15Tests` — **4 passed**:

- `StoresKeepGroupsAndRecordIds`: две группы с одинаковым Link=7 имеют ссылки на лицо 7, но открывают записи 101 и 201; базовые UrlParameters присутствуют.
- `CertificateRecordsStayFlatAndOpenTheirOwnIds`: две плоские записи, открытие ID 302 с sectionId 16.
- `MissingExternalServiceDoesNotBlockSections`: без URI_store_person кнопка disabled с причиной, Info и Stores остаются в DOM, открытие не вызывается.
- `SectionReturnRefreshesOnlyTargetAndCancelKeepsDom`: отмена Rejected сохраняет DOM и число SQL-команд; успех Accepted обновляет Stores, сохраняет Info и добавляет только три чтения одной секции.

Связанные P13/P15 — **19 passed**. Release — **0 ошибок**. Первый общий прогон дал один внешний SSL handshake failure в `DbManagerConnectivityBehavioralTests.QueryStoredProcAsync_Connectivity_ReturnsEmpty`; изолированный тест прошёл без изменений, повторный полный прогон — **3130 passed, 0 failed, 0 skipped**.

Chrome на Release 5024, досье 5: секции загружены, MudAlert=0. Временные Chrome/профиль и Persons остановлены/удалены.

## Ограничение стенда

Реального приложения Stores и работающего возврата из него нет. Поэтому P15-A — PASS по группировке, идентификаторам и интерфейсу; P15-B — IMPLEMENTED по контрактам/фикстурам. Фактический внешний вызов Stores не объявлен проверенным. Рабочие данные, роли, IIS и пакеты не изменялись.
