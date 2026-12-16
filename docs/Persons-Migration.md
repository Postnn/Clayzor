# Миграция Persons в Clayzor

Документ обновлён 16.12.2026 после P43. Он показывает точку продолжения для следующего агента. Оперативный журнал — `promts/_handoff/PERSONS_MIGRATION.local.md`, машинные статусы — `promts/Persons_Clayzor_Migration/Progress.csv` и `Checks.csv`.

## Среда и порядок работы

- Рабочее дерево: `C:\CLAYZOR-KIMI\Clayzor-Persons`, ветка `persons-release`. Отдельное дерево защищает работу агента Resources.
- Приложение: `src/Kesco.App.Web.Persons`, .NET 10, Blazor Interactive Server, MudBlazor 9, Negotiate.
- Development: `http://localhost:5024`; IIS: `http://localhost:9081/Persons/Search`.
- Основное подключение — `DS_person` (OTR-AGENT, Справочники, Domain Users). Оно совпадает с `DS_resource`. Обращения к Инвентаризации — только через `DS_user`.
- Legacy: `C:\CLAYZOR-KIMI\Kesco.App.Web.Mvc.Persons`, ревизия `20eb6b4fe7a410a3ae3350967151f177886db2a7`.
- Промты и 63 задания: `promts/Persons_Clayzor_Migration/00_Persons_Clayzor_Orchestrator.md`.
- Git-коммиты, push, merge и IIS-публикация выполняются только по прямому указанию владельца. Структура БД не меняется.

## Что уже сделано

| Этап | Состояние и результат |
|---|---|
| P01 | IMPLEMENTED: ревизии, потребители, маршруты Users и исходные ограничения. Нужны эталонные профили и legacy scripts. |
| P02 | IMPLEMENTED; P02-A PASS: приложение, Negotiate, DS-контексты, тема, presence, IIS. Два пользователя и reconnect ожидают стенда. |
| P42 | IMPLEMENTED: карта общих скриптов; неподтверждённые обработчики не включены. |
| P03 | IMPLEMENTED; P03-B/C PASS: сигнатуры SQL, read-only уровень, SaveIssue, правила настроек. Актуальность/замещения/удаление имеют блокеры. |
| P04 | IMPLEMENTED; P04-A/B/C PASS: матрица прав 0–4, Verified, global/person роли, PersonAccessGuard. |
| P05 | IMPLEMENTED; P05-A/B/C PASS: типизированные окна, JSON/legacy, адресный выбор и одно обновление секции. Опубликовано. |
| P06 | IMPLEMENTED; P06-A/B/C PASS: CLID, разрешённые настройки, язык, отмена и отключённые черновики. Пока не опубликовано. |
| P43 | IMPLEMENTED; P43-A/B PASS: Enter/Esc, явный ID, отмена устаревших ответов для лица, территории и сотрудника. Пока не опубликовано. |
| P07 | IMPLEMENTED; P07-B/C PASS: единый PersonSearchQuery, маски, внешние блокировки и строгие даты. Выдача процедуры проверяется на P08. Пока не опубликовано. |

Подробные доказательства находятся в `promts/Persons_Clayzor_Migration/evidence/`.

## Архитектура, которую нельзя нарушать

- **Досье читается одним вызовом SQL-процедуры**, как в legacy. Запросы по строкам или вкладкам запрещены. Каркас и активная вкладка отрисовываются сначала, остальные секции независимо в фоне. Банк с тысячами лиц не блокирует страницу.
- Редакторы Persons ориентируются на `src/Kesco.App.Web.Inventory/Components/Pages/Equipment/EquipmentForm.razor` и code-behind: ClayEntityForm, baseline, фокус, клавиатура, отмена и дочерние формы. Предметная логика оборудования не копируется.
- `PersonAccessGuard` отклоняет старое поколение и повторно проверяет Employee, роли, уровень и Verified перед операцией.
- Выбор хранит подтверждённую пару ID/label отдельно от текста. Текст без варианта не даёт ID. Запоздалый ответ игнорируется.
- `ClayDraft:Enabled=false`: endpoint ключа и `clayDraftStore` не подключаются.
- Общие ClayGrid, ClayTree, ClaySelect и их CSS/JS не изменяются без отдельного согласия владельца.
- Запись актуальности контактов, завершение замещений и удаление лица отключены до подтверждения контрактов.

См. `promts/Persons_Clayzor_Migration/evidence/Architecture.md`.

## Основные файлы

- Запуск и DI: `src/Kesco.App.Web.Persons/Program.cs`.
- Поисковая оболочка: `Components/Pages/Home.razor`.
- Окна: `Services/PersonDialogEntry.cs`, `PersonDialogResult.cs`, `PersonDialogCoordinator.cs`, `PersonDialogEndpoints.cs`.
- Выбор: `Services/PersonSelectionSession.cs`.
- Права и SQL: `src/Clayzor.Lib.Entities/Persons/` и `SQLQueries.cs`.
- Настройки: `PersonEditorPreferences.cs`, `PersonSettingsData.cs`, `PersonEditorSession.cs`.
- Тесты Persons: `tests/Clayzor.Lib.Web.Controls.Tests/Person*Tests.cs`.

## Проверка

```powershell
dotnet build Clayzor.sln -c Release --nologo
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName!~Browser' --nologo
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --filter 'FullyQualifiedName~Person' --nologo
```

Последний общий результат после P07: **2809 passed, 0 failed, 0 skipped**.

Для выпуска используются `build/Publish-ClayRelease.ps1`, `Install-ClayRelease.ps1`, `Test-ClayIis.ps1` с активной меткой `configs/styles.active`. Пакеты хранятся в `C:\ClayzorPackages`; прежние Persons-архивы удаляются после успешной проверки, текущий сохраняется для отката.

## Следующее действие

**P08** по `promts/Persons_Clayzor_Migration/tasks/P08.md`: форма поиска и возврат из таблицы. P07 реализован в `PersonSearchQuery`; P07-A требует сравнения реальной выдачи процедуры на синтетических данных.

При возобновлении сначала прочитать `Progress.csv`, `Checks.csv`, handoff и `evidence/P07*`, если появится. Проверить `git status` в суперпроекте и сабмодулях, не теряя незакоммиченные изменения P06/P43.
