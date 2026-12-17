# P10 · Справочники проекта, территории, сотрудника и ОПФ

Дата: 17.12.2026. Изменения ограничены Entities, Persons и существующими тестами. Схема и данные БД не изменялись; `launcher.json` не изменялся.

## Сверка legacy и реализация

- `IncorporationFormAccessor` фильтрует `ОргПравФормы.ТипЛица` по `PersonKind`; 0 означает полный список. `PersonSearchFilters` применяет фильтр только при точном `PersonType=1` или `2`, сохраняет уже существующее значение ОПФ и не выполняет повторный SQL при смене вида лица.
- `FormatRegistrationAccessor` использует `DB : Database("DS_Person")`. Поэтому `PersonRegistrationFormatData` читает `ФорматНомеровРегистрацииЛиц` через `DS_person`, а не через `DS_user`. Первоначальное подключение через `DS_user` было исправлено после ошибки стенда `Invalid object name`.
- `EmployeeAccessor.HasRolesForBProject` подтверждает роли 71–76. Видимость проекта вычисляет `PersonAccessPolicy.CanSelectBusinessProject`; внешняя блокировка из URL действует независимо от ролей.
- Поле проекта использует `MaxItems=9`; `PersonDialogTests.EntryModesAndStartValidation` подтверждает `CLID=20`, `PersonSearchFormTests.FilterSourcesReadBoundedSetsAndIncorporationKinds` — `Limit=9`.
- Выбор сотрудников продолжает использовать Users `return=2&returnFormat=items`. Обновление списка происходит только в `ApplyEmployeesAsync`; закрытие окна без результата список не вызывает и не изменяет.

## P10-A · Зависимые справочники

Chrome, актуальная Release-сборка на `http://localhost:5024`:

- `PersonType=1`: 145 ОПФ; `PersonType=3`: 149; `PersonType=2`: 4 физические ОПФ. Те же количества получены непосредственно из `ОргПравФормы` через `DS_person`.
- В поле страны быстро выполнены запросы `США` → `Росс`. Итоговый список содержит только «Российская Федерация»; маска поиска осталась `названия лиц=1, реквизиты=0, контакты=0`, набор ОПФ — 145. `ClaySelectTests.StaleSearch_DoesNotOverwriteNewResults` отдельно проверяет отклонение позднего ответа.
- Для Российской Федерации через `DS_person` получены `ИНН`, длина 10, `ОГРН`, формат `#############`. Тест `RegistrationFormatUsesTerritory` проверяет параметр территории и отсутствие запроса для кода 0.

Скрытый проект в legacy Natural/Juridical скрывается только визуальной привязкой строки, а сохранение комментария отправляет ту же модель `Card` с `BusinessProjectID`. В текущей модели поиска `WithSearchText` и `ResetEditable` сохраняют закреплённый проект. Реальная запись комментария относится к сценарию E22 формы P26 и должна быть повторена там; редактор и SQL-запись в P10 не добавлялись.

P10-A — PASS для реализованных справочников и контракта сохранения; зависимая проверка — E22 на P26.

## P10-B · Права и отмена выбора

- Chrome с подтверждённой ролью 71: проект доступен, после сброса его можно включить и изменить.
- `ProjectRequiresDedicatedRole(71–76)`: каждая из шести ролей открывает проект, отсутствие ролей закрывает его.
- `ProjectEditorIsHiddenWithoutRole`: bUnit DOM без ролей не содержит секцию проекта.
- `RevokedProjectRoleBlocksDirectAction`: после отзыва роли свежая серверная проверка не вызывает прямое действие.
- Chrome: при выбранном сотруднике 4 открыто Users `selectedid=4&returnFormat=items&return=2...`, окно закрыто без выбора. В Persons остался тот же сотрудник и его название; кнопка добавления снова доступна.

P10-B — PASS.

## P10-C · PersonAllBProject

Chrome:

- `PersonAllBProject=0&PersonBProject=20`: проект 20 отображается по названию, все переключатели и выбор заблокированы; сброс сохраняет проект, 0 и блокировку.
- `PersonAllBProject=1`: «работающие по любому бизнес-проекту» выбрано, проект и подчинённые заблокированы; сброс сохраняет состояние.
- Параметр отсутствует: после сброса проект выключен и разблокирован; повторное включение доступно сотруднику с ролью.
- `PersonAllBProject=bad`: отображается «Неверный параметр PersonAllBProject.», фильтры и грид не инициализируются.
- `AllBusinessProjectPreservesValueAndLock(0,1)` и `PersonSearchQueryTests` проверяют параметры SQL и восстановление после сброса.

P10-C — PASS.

## Проверки

- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName~PersonSearchP10Tests|FullyQualifiedName~RevokedProjectRoleBlocksDirectAction' --nologo --no-restore -clp:ErrorsOnly` — 12 passed, 0 failed.
- `dotnet build Clayzor.sln -c Release --nologo -clp:ErrorsOnly` — 0 ошибок, 128 предупреждений.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName!~Browser' --nologo --no-build --no-restore -clp:ErrorsOnly` — **3043 passed, 0 failed, 0 skipped**.

Development Persons остановлен после браузерной приёмки. Изменения отправлены в сабмодули и слиты в `main` суперпроекта через PR #104 (`ca9830f`).

## Выпуск

- Установлен `Persons-20261217-203217-019.zip`, SHA-256 `1AFC0C22CA4854D787E3F388CE5C43B83A20CCC3C3DC6E3B78D67EFF2CF60072`.
- `Test-ClayIis` со Styles `20261217-154920-343`: 67 ресурсов и SignalR шести приложений, все маршруты HTTP 200.
- Chrome на IIS: `/Persons/Search` отображает 1198 записей с пагинацией, 145 ОПФ при `PersonType=1`, ошибок MudAlert нет.
- Прежние пакеты Persons удалены; текущий сохранён в `C:\ClayzorPackages` для отката.
