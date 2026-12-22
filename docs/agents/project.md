# Сборка, конфигурация и карта проекта

Команды и пути в примерах приведены от корня суперпроекта.

## Подключение новой формы или приложения

1. В `AGENTS.md` нового модуля укажи [правила форм](forms.md) суперпроекта. Для отдельного репозитория проверь доступность ссылки на закреплённую версию. Учитывай действующие ограничения корневого [AGENTS.md](../../AGENTS.md).
2. Зарегистрируй маршруты и их варианты, путь справки по `URI_wiki_help` и контекст редактора. Подключи общие механизмы отмены, состояния полей, фокуса и темы. Сохрани общую настройку `ClayTheme` и независимую плотность `ClayDensity`. Учитывай режим `ClayDraft:Enabled` конкретного приложения.
3. Для существующей редактируемой сущности сопоставь её тип и полный ключ с другими способами открытия той же записи. Проверь серверные права и область видимости списка редакторов. Поиск и отчёт без редактирования не требуют фиктивной сущности.
4. В результатах приёмки отметь применимость FORM-01–09 и DR-01, фактическое поведение формы и оставшиеся проверки. При изменении общего компонента проверь и существующие приложения.

## Build & Run
```
dotnet build Clayzor.sln
dotnet run --project src\Clayzor.App.Web.MedicalTests
```
Dev URL: `http://localhost:5010`

## Tests
```
dotnet test tests\Clayzor.Lib.Web.Controls.Tests
```
Тестовый проект: xUnit, `net10.0`. Покрывает SQL-билдер, модель фильтра, JSON/URL-сериализацию, описание и индикатор. См. `tests/Clayzor.Lib.Web.Controls.Tests/`.

Watch with hot reload (VS Code task also available):
```
dotnet watch run --project src\Clayzor.App.Web.MedicalTests
```

## Project dependency chain
```
Clayzor.Lib.DALC          ← Dapper, SqlClient
Clayzor.Lib.Entities       ← DALC + Dapper (column mapping)
Clayzor.Lib.Web.Settings   ← config bindings (no DB dep)
Clayzor.Lib.Web.Controls ← Entities + Web.Settings + MudBlazor (Razor Class Library)
Clayzor.App.Web.MedicalTests ← all of the above (web app entry point)
Clayzor.Lib.Web.Menu.Queries ← Entities + Web.Settings + Controls (общее меню Inventory/Locations)
Kesco.App.Web.Inventory ← Controls + DBSelect + Menu.Queries
Kesco.App.Web.Locations ← Controls + DBSelect + Menu.Queries (dev URL http://localhost:5021)
```

## Inventory, Locations и Users — разработка и публикация

Сначала синхронизировать чистую рабочую копию суперпроекта и закреплённые версии сабмодулей. Полный порядок приведён в [руководстве для агентов](../Clayzor-Agents.md). Локальные порты Inventory 5020, Locations 5021, Users 5022, Styles 5040. Сайт IIS Clayzor использует 9081 и общий пул ClayzorPlatform в режиме OutOfProcess.

В начале запуска вызвать ClayCorporateCulture.Apply(configDirectory), затем подключить AddClayDeployment и переменные окружения. На IIS CLAYZOR_CONFIG указывает на C:\WWWROOT_CLAYZOR\Platform\configs. Общие файлы Connections.config, URI.config, Settings.config и Clayzor.Culture.config обслуживают три приложения. Локальные исключения web.config перекрывают общие значения, переменные окружения имеют наивысший приоритет. При автономной разработке действуют appsettings.json, локальный web.config и Clay:DevelopmentConnections для дополнительных подключений. Файл appsettings.Development.json исключён из Git.

BindClaySettings использует имя ClayGrid:Dynamic:ConnectionStringName (в трёх приложениях DS_user, запасное имя библиотеки DefaultConnection). DictionaryConnection и URI_help_clayGrid читаются из общей конфигурации с поддержкой прежнего web.config. Для обязательного подключения использовать RequireConnection, для адресов — ключи URI_* через IConfiguration. Культура управляет отображением. Сохранять технические форматы SQL, JSON и URL.

BindClayDraftSettings читает ClayDraft:Enabled, по умолчанию true. При false сервис пропускает JS, IndexedDB и получение ключа, возвращает пустые регистрации и сохраняет старые черновики. После изменения параметра требуется перезапуск.

### Inventory: раздельные SQL Server

Inventory использует `DS_user` для `Инвентаризация`, `DS_resource` и `DS_person` для `Справочники`, `DS_doc` для `Документы`. Это независимые строки подключения: на стенде базы справочников и документов могут находиться на другом SQL Server и использовать SQL-аутентификацию, тогда как `DS_user` сохраняет Windows Integrated Auth.

Распределённые batch, выполняемые через `DS_user`, обозначают серверы как `{0}.[Справочники]` и `{1}.[Документы]`. Перед выполнением вызывается `DbManager.FormatDistributedQuery`. `Program.cs` заполняет источники из `Data Source` строк `DS_resource` и `DS_doc` через `SqlConnectionStringBuilder`; квадратные скобки и escaping выполняются централизованно. На SQL Server, обслуживающем `DS_user`, связанный сервер должен называться точно так же, как соответствующий `Data Source`. Запросы, уже выполняемые через `DS_person`/`DS_doc` на целевом сервере, не используют linked server и не проходят это форматирование. В частности, все четыре запроса DS_doc к связям документов с лицами используют `dbo.vwЛицаДокументов` в текущей базе `Документы`, без `[Справочники]`.

`Program.cs` registers MudBlazor and MudBlazor.Extensions:
```csharp
builder.Services.AddMudServices();
builder.Services.AddMudExtensions(cfg => cfg.WithDefaultDialogOptions(d => d.DragMode = MudDialogDragMode.Simple));
```

В трёх приложениях Program.cs вызывает UseClayStaticFiles(). В App.razor передать один экземпляр ClayAssetPath через параметр Assets в ClayAssetHead и ClayAssetScripts. Эти компоненты подключают MudBlazor, расширения и общие файлы Clayzor. Для новых динамических модулей обновить карту импортов и Test-ClayIis.ps1. В автономном режиме используется _content, на IIS общие ресурсы находятся под /Styles/Clayzor/, зависимости — под /Styles/Clayzor/Libraries/.

Для IIS собирать пакет через build/Publish-ClayRelease.ps1. Установку через build/Install-ClayRelease.ps1 согласовать с владельцем, поскольку возможен перезапуск общего пула. Скрипту Test-ClayIis.ps1 передавать активную метку Styles из configs/styles.active.

- `Program.cs` регистрирует `ClayErrorService` как Scoped и как `ISqlErrorHandler`, передаёт `ISqlErrorHandler` в конструктор `DbManager`

## Map / где что искать

| Что | Где |
|---|---|
| Доступ к БД, SQL-конвенции, пагинация SQL Server 2008 R2 | **[src/Clayzor.Lib.DALC/AGENTS.md](../../src/Clayzor.Lib.DALC/AGENTS.md)** |
| Entity CRUD & Lookup, добавление новых сущностей | **[src/Clayzor.Lib.Entities/AGENTS.md](../../src/Clayzor.Lib.Entities/AGENTS.md)** |
| Документация по Entity, CRUD, ILookupEntity | [src/Clayzor.Lib.Entities/docs/entity-crud.md](../../src/Clayzor.Lib.Entities/docs/entity-crud.md) |
| Воркфлоу добавления новой сущности | [src/Clayzor.Lib.Entities/docs/adding-new-entity.md](../../src/Clayzor.Lib.Entities/docs/adding-new-entity.md) |
| Роль сборки настроек/конфигурации | **[src/Clayzor.Lib.Web.Settings/AGENTS.md](../../src/Clayzor.Lib.Web.Settings/AGENTS.md)** |
| Правила форм и Services Inventory | **[src/Kesco.App.Web.Inventory/AGENTS.md](../../src/Kesco.App.Web.Inventory/AGENTS.md)** |
| Правила Locations и порт 5021 | **[src/Kesco.App.Web.Locations/AGENTS.md](../../src/Kesco.App.Web.Locations/AGENTS.md)** |
| Общее меню Inventory/Locations и справка по URL | **[src/Clayzor.Lib.Web.Menu.Queries/AGENTS.md](../../src/Clayzor.Lib.Web.Menu.Queries/AGENTS.md)** |
| Shared-компоненты (ClayGrid, ClayComboBox, ClayEditForm, ...), интерфейсы, сервисы, серверная группировка, фильтрация, фильтр-трей, сериализация, локализация | **[src/Clayzor.Lib.Web.Controls/AGENTS.md](../../src/Clayzor.Lib.Web.Controls/AGENTS.md)** |
| Документация ClayGrid | [src/Clayzor.Lib.Web.Controls/docs/clay-grid.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-grid.md) |
| Документация ClayComboBox | [src/Clayzor.Lib.Web.Controls/docs/clay-combo-box.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-combo-box.md) |
| Документация ClayEditForm | [src/Clayzor.Lib.Web.Controls/docs/clay-edit-form.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-edit-form.md) |
| Документация ClayErrorBar | [src/Clayzor.Lib.Web.Controls/docs/clay-error-bar.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-error-bar.md) |
| Документация ClayColumnFilterDialog | [src/Clayzor.Lib.Web.Controls/docs/clay-column-filter-dialog.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-column-filter-dialog.md) |
| Документация ConfirmDialog | [src/Clayzor.Lib.Web.Controls/docs/confirm-dialog.md](../../src/Clayzor.Lib.Web.Controls/docs/confirm-dialog.md) |
| Форма телефонного номера Tel и руководство пользователя | [src/Kesco.App.Web.Inventory/docs/phone-form.md](../../src/Kesco.App.Web.Inventory/docs/phone-form.md) |
| Подтверждённые пропуски EquipmentForm_2 | [promts/EquipmentForm_2_skipped.md](../../promts/EquipmentForm_2_skipped.md) |
| Руководство пользователя ModelEquipmentForm | [src/Kesco.App.Web.Inventory/docs/model-equipment-form.md](../../src/Kesco.App.Web.Inventory/docs/model-equipment-form.md) |
| Руководство пользователя EquipmentIns | [src/Kesco.App.Web.Inventory/docs/equipment-ins.md](../../src/Kesco.App.Web.Inventory/docs/equipment-ins.md) |
| Руководство пользователя EquipmentForm | [src/Kesco.App.Web.Inventory/docs/equipment-form.md](../../src/Kesco.App.Web.Inventory/docs/equipment-form.md) |
| Контракты EquipmentForm | [src/Kesco.App.Web.Inventory/docs/equipment-form-write-contracts.md](../../src/Kesco.App.Web.Inventory/docs/equipment-form-write-contracts.md) |
| Руководство пользователя ClaySelect | [src/Clayzor.Lib.Web.Controls/docs/clay-select-user-guide.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-select-user-guide.md) |
| Динамический режим ClayGrid — план реализации (G0–G14, выполнены) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/_readme_grid_dynamic.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/_readme_grid_dynamic.md) |
| Динамический режим ClayGrid — багфиксы (GF1–GF16) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GF0_README_dynamic_fixes.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GF0_README_dynamic_fixes.md) |
| Динамический режим ClayGrid — группировка (GG1–GG9) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GG/GG0_README_dynamic_grouping.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GG/GG0_README_dynamic_grouping.md) |
| Динамический режим ClayGrid — снятие потолка уровней (GN1–GN4) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GN/GN0_README_grouping_levels.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GN/GN0_README_grouping_levels.md) |
| Динамический режим ClayGrid — печать и Excel (GE1–GE6) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GE/GE0_README_dynamic_export.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GE/GE0_README_dynamic_export.md) |
| ClayGrid — багфиксы UX (GB1–GB11) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GB0_README_grid_ux_fixes.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GB0_README_grid_ux_fixes.md) |
| DynamicGrid: SQL-схема (dev/test стенд) | [scripts/dynamic-grid/schema.sql](../../scripts/dynamic-grid/schema.sql) |
| DynamicGrid: быстрый поиск (QS0–QS9) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/QS/QS0_README_quick_search.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/QS/QS0_README_quick_search.md) |
| ClayGrid — аудит безопасности (GA0–GA9, GA1–GA6 выполнены) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/GA0_README_audit_grid.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/GA0_README_audit_grid.md) |
| Типографика, шрифты, style enforcement (Variant A, build-time, checklist) | **[src/Clayzor.App.Web.MedicalTests/AGENTS.md](../../src/Clayzor.App.Web.MedicalTests/AGENTS.md)** |
| Закон стиля (исходник) | [STYLE_RULES.md](../../STYLE_RULES.md) |
| Промты внедрения стиля (выполнены) | [promts/_done/STYLE_PROMPTS.md](../../promts/_done/STYLE_PROMPTS.md) |
