# P22 · Период действия и диалог новой карточки

Дата: 20.12.2026.

## Реализация

- `SELECT_PersonCardFreePeriod` переносит legacy-алгоритм поиска ближайшего свободного интервала по карточкам ЮЛ/ФЛ: до первого, между и после периодов. Входные даты нормализуются до даты без времени, SQL использует строгое `От < До`.
- `PersonCardPeriodData.CheckAsync` сначала проверяет доступ к лицу и выполняет только SELECT. `ToChoice` отклоняет невалидный интервал и начало от 2050, превращает 1980/2050 в открытые границы и вычитает из исключительной До ровно один день.
- Добавлена страница `/Card.aspx` с alias `/Card` и `/Card/Index`: общие `ClayPageHeader`, `ClayEntityForm`, `ClayDatePicker` и `ClayDialogResult`. Возвращаются PersonID/From/To без записи карточки. Пустые даты остаются null.
- Ошибочный диапазон отклоняется до SQL. При неизменном `idclient` повторный рендер не очищает ошибку и введённые даты; смена лица сбрасывает состояние. Сбой возврата не вызывает повторную запись.
- Card.aspx разрешён в `PersonDossierLinks`, потому что локальный маршрут теперь существует. Основной Launcher содержит `persons.card` с обязательным idclient и сценарием открытия.

## Проверки

`PersonCardPeriodTests` — **4 passed**:

- `ChoiceConvertsExclusiveToInclusiveOnce`: обе открытые границы, високосная дата, один день преобразования, отсутствие сдвига/Kind, отказ From≥2050 и невалидного диапазона.
- `DateInputRoundTripKeepsDayInRuAndEt`: 03.04.2024 и повторное открытие сохраняют день в ru-RU и et-EE; пустой ввод остаётся null.
- `InvalidRangeAndCancelDoNotReadOrWrite`: ошибка видна после рендера, SQL нет, отмена использует штатный finish без записи.
- `AcceptedDialogReturnsChoiceWithoutDml`: PersonID=7, From=03.04.2024, To=04.04.2024 при исходном До=05.04.2024; DML отсутствует.

Release — **0 ошибок**. Общий набор без Browser — **3149 passed, 0 failed, 0 skipped**. Перед финальным прогоном выполнена пересборка тестовой DLL, чтобы удалённая временная проба не оставалась в артефактах.

Read-only SQL Server сначала обнаружил незаключённые алиасы From/To; после исправления реальный расчёт прошёл. Chrome на `/Card.aspx?idclient=5`: два поля, production `ClayDialogResult.finish` получил PersonID=5, MudAlert=0; итоговый JS-возврат перехвачен для проверки без записи.

`config validate --json` — 8 приложений, warnings=[]; `open persons.card --param idclient=5 --url-only` вернул `http://localhost:5024/Card.aspx?idclient=5`. Изменение только launcher.json, EXE не пересобирался. Временные Chrome/профиль и Persons остановлены/удалены. IIS, пакеты, рабочие данные и роли не изменялись.
