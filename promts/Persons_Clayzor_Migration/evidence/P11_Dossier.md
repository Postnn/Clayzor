# P11 · Вход в досье по лицу или сотруднику

Дата: 18.12.2026. Изменены Persons, Entities, существующие тесты и запись Persons в `launcher.json`. Схема БД и Users не изменялись.

## Реализация

- `PersonDossierRequest` использует `ClayPageQuery.Parse`: `id`, `employeeId`, `PersonMainMenu`, `hideoldver` читаются без учёта регистра, посторонние параметры игнорируются, дубли и неверные значения отклоняются.
- `PersonDossierEntryData` сначала разрешает сотрудника через `DS_user`, затем читает права и заголовок через `DS_person`. Совпадающие `id` и `employeeId` допускаются; несовпадение возвращает Conflict без чтения сведений лица.
- Исходы Ready, EmployeeWithoutPerson, PersonNotFound, EmployeeNotFound, AccessDenied и Conflict разделены. При AccessDenied и Conflict название не запрашивается и не возвращается.
- Для физлица сотрудник восстанавливается через `SELECT_PersonInfoEmployee`; для юридического лица код сотрудника не выводится, как в legacy.
- `Components/Pages/Dossier.razor` поддерживает `/Dossier`, `/Dossier.aspx`, `/Employee.aspx`. При смене URL прежняя модель сразу очищается, прежний запрос отменяется, результат принимается только текущим поколением.

## Проверка матрицы в Chrome

На `http://localhost:5024/Dossier.aspx`:

- `id=5` — доступное лицо, согласованные заголовок и основные сведения;
- `employeeid=4` — найдено связанное лицо 5, цикла нет;
- `employeeid=10` — показан режим сотрудника без связанного лица;
- `employeeid=999999` — «Сотрудник не найден»;
- `id=5&employeeid=4` — совпадающие ключи приняты;
- `id=4&employeeid=4` — конфликт без данных другого человека;
- `id=999999` — «Лицо не найдено».

При SPA-переходе к `id=5&PersonMainMenu=false&hideoldver=true` заголовок и секции обновились согласованно. На ширине 375 px `clientWidth=scrollWidth=365`, MudAlert и переполнение отсутствуют.

`NavigationChangeDropsStalePerson` подтверждает отмену ответа прежнего лица, очистку DOM и отображение ошибки неверного `id`. `DeniedAndMissingDoNotReadName` отдельно проверяет AccessDenied без второго SQL-запроса за названием.

## Переходы Users

`UsersDialogTests` подтверждает контракты `user.aspx` и `user.ashx`: `employeeid`, нормализацию `id`, `hideoldver` и перенос остальных параметров.

В `src/Kesco.App.Web.Users/web.config` добавлен `URI_person_form=http://localhost:5024/Dossier.aspx`; Users перезапущен на 5022. Публикационный пакет исключает `URI_*`, поэтому IIS-конфигурация не затронута.

- `/user.aspx?id=4` — 302 на `/Dossier.aspx?employeeid=4`; Chrome открывает лицо 5 без цикла.
- `/user.ashx?id=4&hideoldver=true&PersonMainMenu=false` — 302 на `/Dossier.aspx?id=5&hideoldver=true&personmainmenu=false`; Chrome подтверждает те же сведения и отсутствие переполнения на 375 px.

## Launcher

- Добавлена форма `persons.dossier`, путь `/Dossier.aspx`, aliases `/Dossier` и `/Employee.aspx`, параметры `id`, `employeeid`, `PersonMainMenu`, `hideoldver`.
- `config validate --json` — 8 приложений, предупреждений нет.
- `config scan --json` — 52 формы, 119 маршрутов; новые маршруты найдены.
- `open persons.dossier --param id=5 --url-only` сформировал рабочий URL на 5024; второй вызов с `PersonMainMenu=false&hideoldver=true` также подтверждён.

## Сборка и тесты

- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName~PersonDossierP11Tests' --nologo --no-restore -clp:ErrorsOnly` — 6 passed.
- `dotnet build Clayzor.sln -c Release --nologo -clp:ErrorsOnly` — 0 ошибок.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName!~Browser' --nologo --no-build --no-restore -clp:ErrorsOnly` — **3049 passed, 0 failed, 0 skipped**.

P11-A/B — PASS.
