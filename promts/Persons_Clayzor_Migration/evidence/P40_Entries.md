# P40 · Входы Persons

Источники — Kesco.App.Web.Mvc.Persons 20eb6b4 и Clayzor df35b1b с Persons 5d281df и Controls.Tests 9eb69a7. Проверка только в локальных деревьях. Внешние конфигурации и динамические FormURL требуют сверки до отключения любого входа.

| Вход legacy | Клиент и наблюдение | Решение и проверка |
|---|---|---|
| Person/Index, IndexAjax, CreateIndividual, CreateJuridical, CreateRequisites | PersonController.cs 30–42, 229–236. Нет Views/Person. В Dossier/Menu.cshtml 44–74 открываются действующие редакторы | Search, Natural, Juridical, Requisites. LocalFormsKeepPathBase и PersonDossierP13Tests |
| CreateNewIndividual | PersonController 65–120 вызывает SaveCard и возвращает PersonID/Name. PersonAccessor 205–212 содержит тестовый SaveIssue | Natural/Index 759–764 использует Dispatch. Не дублировать старую запись |
| SetPersonTypeIDs, PostPersonThemes | PersonController 148–225 формирует каталоги и уточнение. PersonTypes.cshtml 49–56 использует ChoosePersonTypes, CheckPersonThemes, SetPersonTypes | Оставить выбор в редакторах, проверять PersonTypeWriteTests. Прямой вызов старых действий не найден |
| Territory | PersonController 239–247, JsonModel. TerritoryField.cshtml 8 использует TerritorySelectAttribute | Справочник в редакторе. Условный внешний клиент остаётся открытым |
| Juridical/CreateNewJuridical | JuridicalController 40–97, PersonID/Name. Juridical/Index 31 содержит Person/CreateNewJuridical с отключённой отправкой. Строки 484–487 и 544–549 вызывают Dispatch | Juridical и JuridicalFormR2Tests, Requisites/Index 301–308 также использует Dispatch |
| Scripts/Search, Test, PersonSelectUsage, Usage, Default.aspx/Test | ScriptsController 12–14 без представления. TestController 19–38,75 и PersonSelectUsageController 53–64 учебные | Не публиковать. Отрицательные GET в PublicRoutesAndVersion. Общее меню настроек и вспомогательные контроллеры требуют внешней сверки |
| search.aspx, Default.aspx/Start, Link.aspx, Card.aspx | Global.asax.cs 179–190, Web.config 81–82, Link.razor 519, PersonDialogEndpoints.Map | Поиск и редакторы. Start проверяет clientContext и перенаправляет. PersonDialogTests.EntryModesAndStartValidation |
| Dossier.aspx, Employee.aspx | Users/web.config 34, UserRedirector.cs 39–82, Home.razor 449–451,552. URI_person_form также в Stores, Inventory, Locations, Resources | id либо employeeid в PersonDossierRequest. PersonDossierP11Tests. Флаг hideOldVer принадлежит окну |
| Natural.aspx, Juridical.aspx, Requisites.aspx, Contact.aspx, Synchronize.aspx | Досье, пункты 9/10 и URI_* редакторов | PersonDossierLinks.Resolve сохраняет PathBase. Синхронизация требует IdPerson и IdEmployee. Тест ссылки не подтверждает загрузку данных |
| Assets.aspx/Logo | PersonInfoEndpoints и PersonLogoEndpoint | Проверки P17 на синтетических данных |
| DialogResult.ashx?version=1 | DialogResultHandler.cs 16–30, ClayDialogResult.HandleAsync | JSON с шестью числовыми полями версии и no-store |
| DialogResult и возврат секции | ControllerEx 412–414, DialogResult.cshtml 46–58, Dossier/Index 379–396,592–609 | Выбор в Home и PersonSearchR4ReturnTests, обновление в PersonDossierSections |

## Воспроизведение

Первый эксперимент с пустой конфигурацией не давал установить ключ. После подключения провайдера в памяти p40red.trx содержит четыре отказа из пяти по причине пустого адреса. Повтор с неизменным PersonEntryP40Tests дал четыре перехода Failed → Passed по check.py proof. Проверены три суффикса через прямой адрес и ключ. Пункт 9 получает PersonID. Субагенты проверили ссылки legacy, потребителей и итоговый патч только чтением.

PublicRoutesAndVersion собирает маршруты в памяти без запуска сервера. Для отрицательных GET использует конвейер ASP.NET, для version вызывает делегат маршрута с синтетическим пользователем. P40SeparateDossierWindowsApplySectionOnce нажимает кнопку в двух отрендеренных секциях. Входной флаг от парсера задан параметром экземпляра. Ответ внедрён через ApplyAsync, чужой ключ отклонён, повтор подтверждён без новых чтений. Изменились DOM и три чтения только первого окна. Окно без флага отменено. Физические окна, параметры IIS, адреса БД и конфигурацию внешних клиентов сверить отдельно до переключения.

`dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName~P40|FullyQualifiedName~PersonDossier|FullyQualifiedName~PersonDialogTests|FullyQualifiedName~PersonSearchR4ReturnTests|FullyQualifiedName~PersonLinkedSectionsTests'` — 78/78, код 0. UI scan трёх файлов без сигналов, persons 114 проверок структуры и Node 54/54.
