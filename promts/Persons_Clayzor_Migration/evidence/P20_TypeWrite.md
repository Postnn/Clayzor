# P20 · Запись типов лица и обновление досье

Дата: 20.12.2026.

## Реализация

- `PersonTypeWriteData.SaveAsync` — единая операция для SaveTypes/SavePersonTypes. В одной транзакции читает `Лица_ТипыЛиц` с `UPDLOCK,HOLDLOCK`, свежий `SELECT_PersonAccessSnapshot` и допустимость желаемых ID через `vwТипыЛицСотрудника`.
- Конфликт определяется по видимым обычным (`Сотрудник=0`) назначениям: Expected должен совпадать с актуальным Visible. Невидимые и служебные строки не входят в разность и не удаляются.
- Только `visible \ desired` вызывает `sp_Лица_InsDel_ТипыЛиц` с WhatDo=2; только `desired \ visible` — с WhatDo=1. Дубли устранены, повтор даёт NoChanges без DML. Исключение любого вызова откатывает транзакцию и повторно выбрасывается с DALC-контекстом.
- Пустой набор ЮЛ отклонён до SQL. ФЛ/создание ИП использует отдельное PersonType=2 и может быть пустым. Отзыв права, посторонний ID и конфликт не вызывают DML.
- `PersonTypeSelectionSession.SaveAsync` блокирует повторную запись, всегда снимает Saving в finally и после Saved/NoChanges вызывает refresh только для переданного sectionId. Denied/Conflict не обновляют секцию. Это общий путь для обоих будущих входов записи, без второго CRUD.

## Проверки

`PersonTypeWriteTests` — **5 passed**:

- `DiffAndIdempotencePreserveInvisibleAndServiceAssignments`: {1,2}→{2,3} даёт ровно удаление 1 и добавление 3; 2/99/500 не затрагиваются; повтор {1,2} не вызывает DML.
- `SecondWriteFailureRollsBackFirst`: два вызова, второй SqlException, Commit=0, Rollback=1.
- `RequiredEmptyConflictAndRevocationAreSafe`: пустой ЮЛ без SQL; конфликт и уровень 0 без DML.
- `NaturalPersonMayBecomeEmpty`: ФЛ снимает последний тип одной процедурой и фиксирует транзакцию.
- `SavingResetsAndRefreshesOnlyTargetAfterSuccess`: повторная запись отклонена; Saving снят после успеха/отказа/ошибки; refresh вызван только для секции 15 после успеха.

Release — **0 ошибок**. Общий набор без Browser — **3141 passed, 0 failed, 0 skipped**.

Read-only SQL Server подтвердил у процедуры параметры `@КодЛица`, `@КодТипаЛица`, `@WhatDo`. Chrome на Release 5024 открыл досье без MudAlert. Рабочие записи не изменялись: поведение DML и rollback проверено на транзакционной фикстуре. Временные пробы, Chrome/профиль и Persons остановлены/удалены. IIS и пакеты не изменялись.
