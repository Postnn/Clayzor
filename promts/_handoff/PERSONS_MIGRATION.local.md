# Persons · миграция на Clayzor

Состояние на 16.12.2026: P01–P08 и P42/P43 — IMPLEMENTED; P08-A/B и прежние автоматические критерии — PASS. Следующий шаг P09; P08-C повторить после P24/P26.

## Среда

- Рабочее дерево: `C:\CLAYZOR-KIMI\Clayzor-Persons`, текущая ветка `persons-release`; исходная feature-ветка `persons-migration` отправлена в GitHub.
- Базовый SHA суперпроекта: `1ee21d650db50645f880815e1efc70482461ef49`.
- Legacy Persons: `20eb6b4fe7a410a3ae3350967151f177886db2a7`.
- Сабмодули инициализированы на закрепённых ревизиях и не изменялись.
- Основное дерево `C:\CLAYZOR-KIMI\Clayzor` оставлено другим агентам. Созданные ранее файлы `promts/Persons_Clayzor_Migration` перенесены в новое дерево; ZIP скопирован в `BETA/`.
- Схема БД не изменялась. Persons подключён как публичный submodule `https://github.com/Postnn/Kesco.App.Web.Persons`, начальный main `ae4ab97a2d015af6413d9b864f807ec899f13889`; gitlink есть в main суперпроекта.
- Feature commit `8a52066`, merge commit `46872b1454d14041a80cc79d5620719638a02a2e`; ветка и merge отправлены в GitHub, IIS-публикация выполнена.

## Реализация P02

- Новый `src/Kesco.App.Web.Persons`: .NET 10 Blazor Interactive Server, Negotiate, fallback authorization, MudBlazor, общие Clay-ресурсы.
- `Program.cs`: DS_person основной; scoped/keyed DS_user, DS_person, DS_doc, DS_Buh; ClayErrorService, окна, тема, плотность, presence; Employee/DbManager без singleton-состояния.
- `Components/Pages/Home.razor`: `/`, `/Search`, `/Search.aspx`, один заголовок «Справочник лиц», серверное получение CurrentUser через DS_user.
- `Components/App.razor`: base href из Request.PathBase. Черновики выключены в `web.config` (`ClayDraft:Enabled=false`).
- `Properties/launchSettings.json`: `http://localhost:5024`.
- `Clayzor.sln`: проект добавлен в `src`.
- `build/Publish-ClayRelease.ps1`, `Install-ClayRelease.ps1`, `Test-ClayIis.ps1`: добавлен Persons и его маршруты.
- Реестры: `promts/Persons_Clayzor_Migration/Progress.csv`, `Checks.csv`, `Interfaces.csv`.
- Доказательства: `evidence/P01_Baseline.md`, `evidence/P02_Shell.md`.

## Проверки

- `dotnet build src/Kesco.App.Web.Persons/Kesco.App.Web.Persons.csproj -c Release --nologo` — 0 ошибок.
- `dotnet build Clayzor.sln -c Debug --nologo -v:minimal` — 0 ошибок.
- `dotnet build Clayzor.sln -c Release --nologo -v:minimal` — 0 ошибок, 262 существующих предупреждения.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Release --no-build --filter 'FullyQualifiedName!~Browser' --nologo` — 2738 passed, 0 failed, 0 skipped.
- Publish win-x64 успешен; web.config: OutOfProcess, forwardWindowsAuthToken=true, Windows Auth=true, anonymous=false, inheritInChildApplications=false.
- Три PowerShell-скрипта прошли синтаксический разбор.
- Anonymous `/Search`: 401 Negotiate.
- Авторизованный Chrome: `/`, `/Search`, `/Search.aspx` — один h1 и общая панель, ошибок нет; 360 px без горизонтального переполнения. Финальный `/Search`: h1=1, панель=1, MudAlert=0, clayDraftStore=0.
- Временные Chrome-профили и publish-артефакты удалены.

## Запущено

- Development Persons на 5024 остановлен перед выпуском.
- IIS Persons: `http://localhost:9081/Persons/Search`, пакет `Persons-20261216-120840-595.zip`.
- Chrome CDP другого рабочего окружения на 9222 использовался только для открытия и закрытия проверочных вкладок; процесс не изменялся.
- Чужие Inventory, Locations, Users, Resources не останавливались.

## Нерешённое и следующее действие

- P02-A: PASS. Установлен пакет `Persons-20261216-120840-595.zip`; `Test-ClayIis` проверил оба маршрута, 60 ресурсов и SignalR пяти приложений. Merge `46872b1454d14041a80cc79d5620719638a02a2e` находится в удалённом main. После слияния Release 0 ошибок, 2745 тестов passed. Прежних архивов Persons не было, текущий сохранён для отката.
- P02-B: проверить двумя Windows-пользователями и reconnect.
- P01: нужны синтетические ID сотрудника с лицом/без лица и рабочий legacy для версий скриптов. Python и Node.js отсутствуют, поэтому verify.py и replay.cjs не запускались.
- Следующий шаг: P42 по `promts/Persons_Clayzor_Migration/tasks/P42.md`; прочитать `04_Client_Review.md`, зафиксировать подтверждённые кодом и неподтверждённые стендом обработчики. Затем P03.

## Этап P42–P03 после публикации

- P42 IMPLEMENTED: `evidence/P42_Scripts.md` содержит карты пяти legacy-страниц и семи действий. Legacy-вход и Node.js недоступны; неподтверждённые команды не включены, продуктовый код не менялся.
- P03 IMPLEMENTED: `evidence/P03_Connections.md` фиксирует совпадение DS_person/DS_resource (OTR-AGENT, Справочники, Domain Users), сигнатуры 8 объектов SQL и правила трёх операций. Изменение конфигурации не потребовалось.
- В Entities добавлены `Persons/PersonAccessLevel.cs`, `PersonAccessData.cs`, `PersonSaveIssue.cs`, `ColumnNames.cs`; в SQLQueries — SELECT_PersonAccessLevel; Dapper map зарегистрирован. Метод только читает уровень 0–4 и отклоняет пустой, SQL-ошибку, отмену и неизвестные значения, включая 256.
- В Controls.Tests добавлен `PersonAccessDataTests`: 5 сценариев. Операции записи не реализованы и не вызывались.
- Настройки подтверждены view и INSTEAD OF trigger: автор по SID, upsert, пустое значение удаляет параметр. Актуальность контакта BLOCKED из-за невидимого объекта и неизвестного автора. Завершение замещений BLOCKED из-за конфликта legacy UPDATE с текущим trigger. master.sp_Delete_Лицо не найден, удаление BLOCKED.
- Финальная проверка этапа: `dotnet build Clayzor.sln -c Release --nologo -v:minimal` — 0 ошибок; `dotnet test ... -c Release --no-build --filter 'FullyQualifiedName!~Browser'` — 2750 passed, 0 failed, 0 skipped.
- Entities main: `255b02cdb2f63678ec43542f5f08b2cecae7b6e6`; Controls.Tests main: `9e67fa0cba0adac7b4243c531faef073b9968b5c`; суперпроект main после слияния: `ed7958af28598e6d71241e954a1c14720b1f1150`.
- Опубликован пакет `Persons-20261216-140856-112.zip`, SHA-256 `6F6CF979793856A225B5768CE1D3DE5345C167548CD4846B3B553D1033019653`. `Test-ClayIis` со Styles `20261216-return` проверил 60 ресурсов и SignalR пяти приложений; оба маршрута Persons 200, anonymous 401, Chrome base /Persons/, один h1 и ноль MudAlert.
- Прежний `Persons-20261216-120840-595.zip` удалён; текущий сохранён в `C:\ClayzorPackages` для отката.
- Следующий шаг: P04 по `tasks/P04.md`, матрица уровней/Verified и свежие серверные проверки при смене владельца.

## Этап P04

- Добавлены `Persons/PersonAccessPolicy.cs` и `PersonAccessGuard.cs`; `PersonAccessData` читает snapshot уровня и Verified. Роли 11/12 и 71–76 добавлены в DatabaseEnums по таблице Роли.
- Матрица 5×2×2, global/person, контакт, проверка/удаление и проект разделены. Guard отменяет старое чтение, отклоняет поколение и повторно проверяет Employee, роли, уровень и Verified перед действием.
- Тесты `PersonAccessPolicyTests` и `PersonAccessGuardTests`; фильтр PersonAccess — 34 passed. Release 0 ошибок, общий набор 2780 passed.
- Один общий тест ClayGrid Date однократно упал на ожидании разметки, изолированно прошёл; повторный общий прогон прошёл. ClayGrid не менялся.
- Протокол `evidence/P04_Access.md`; P04-A/B/C PASS, P04 IMPLEMENTED. Реальные профили и браузер проверяются на формах P05/P11.
- Entities main `7be6da9947b1e270cdf9b0286ce497309d5f4294`, Controls.Tests main `6b50357d045ac70c1d17be304abfe50e521b8154`, суперпроект main `f84160ac14f183657d1576b4d5e101bc81cbf59d`.
- Установлен `Persons-20261216-151124-363.zip`, SHA-256 `A1CF3C481256198FC6D5E19D77146BDB0AC0EEC0D372A605AC438A87F2293B6C`. После слияния Release 0 ошибок и 2783 теста. `Test-ClayIis` проверил 60 ресурсов и SignalR пяти приложений; anonymous 401, Chrome без ошибок.
- Прежний `Persons-20261216-140856-112.zip` удалён, текущий сохранён для отката. Наполнение OTR-AGENT использовать для стендовых проверок P05/P11. Следующий шаг P05.

## Обязательная архитектура досье P11–P12

Владелец зафиксировал: досье получать одним вызовом SQL-процедуры, как в legacy. Отрисовка выполняется асинхронно по вкладкам: каркас и активная секция сначала, остальные независимо в фоне. Для банка с тысячами связанных лиц большие секции не блокируют открытие страницы и уже готовые данные. Запросы по строкам/вкладкам запрещены. Подробнее: `promts/Persons_Clayzor_Migration/evidence/Architecture.md`.

## Этап P05

- В Persons добавлены Services/PersonDialogEntry, PersonDialogResult, PersonDialogCoordinator и PersonDialogEndpoints; Program регистрирует coordinator и Start. Home валидирует параметры окна.
- JSON value/label и legacy ID+U+001F+label разделены. Две вкладки с одинаковым control адресуются уникальными ключами. Секция привязана к owner/personId/sectionId и обновляется один раз. Пустой выбор, отмена, закрытый/поздний/внешний callback действий не вызывают.
- Тесты `PersonDialogTests` — 5 passed. Release 0 ошибок, общий набор 2788 passed. P05-A/B/C PASS, P05 IMPLEMENTED; браузерная демонстрация реальных окон на P08/P11.
- Протокол `evidence/P05_Windows.md`.
- Controls.Tests main `4ee31196b5165238a984aee48d13f89145525cc1`, суперпроект main `a9d901a58c189c0805ef584e46a9f0db37d8c540`.
- Установлен `Persons-20261216-183050-649.zip`, SHA-256 `F833676C7CE574816E243DEFB448406B9DCE9F49E9867348EC5A8B7A9E046A5A`. Release 0 ошибок и 2788 тестов; Test-ClayIis 60 ресурсов и SignalR пяти приложений; Start 302 на /Search.aspx?return=1; anonymous 401, Chrome без ошибок.
- Прежний `Persons-20261216-151124-363.zip` удалён, текущий сохранён для отката. Следующий шаг P06.

## Этап P06

- В Entities добавлены PersonEditorPreferences, PersonSettingsData и PersonEditorSession. Настройки только через DS_user/vwНастройки: CLID, изменённые поля, отдельные J/N, PageSize, DateOld и Change. PersonWhereSearch не сохраняется.
- Два окна одного CLID сохраняют разные параметры. Ошибка настройки останавливает следующие записи и отделяется от бизнес-команды. Close/Reread/Continue различаются; сбой чтения сохраняет ввод.
- Язык ru/et/neutral нормализуется. Persons имеет scoped editor session, штатные presence и ClayDraft:Enabled=false; ключ и clayDraftStore отсутствуют. HelpId hlpIndex проверяется в P13.
- `PersonSettingsTests` — 6 passed. Release 0 ошибок, общий набор 2794 passed. P06-A/B/C PASS, P06 IMPLEMENTED; реальные профили на первой готовой форме.
- Протокол `evidence/P06_Settings.md`. Коммиты и IIS-публикация этапа не выполнялись. Следующий шаг P43.

## Этап P43

- В Persons добавлена `Services/PersonSelectionSession.cs`: подтверждённая пара ID/label, редактируемый текст, backup Esc, версии и отмена запросов. Общий ClaySelect/DBSelect не изменялся.
- Enter не отправляет форму; Esc восстанавливает пару; текст без варианта не даёт ID. Дубли подписей требуют явный выбор. HasMore запрещает автовыбор. Ответ А после Б отклоняется.
- `PersonSelectionSessionTests` — 6 passed для Person/Territory/Employee. Release 0 ошибок, общий набор 2800 passed. P43-A/B PASS, P43 IMPLEMENTED; реальные клавиатура и фокус на P08.
- Протокол `evidence/P43_Selection.md`. Коммиты и IIS-публикация этапа не выполнялись. Следующий шаг P07.

## Этап P07

- В Entities добавлена `Persons/PersonSearchQuery.cs`: единые параметры sp_Лица_Поиск, маски, списки, внешние блокировки и строгие даты. PersonSelectTop не активируется.
- AllBProject 0/1/null различаются; пустой включённый список = один пробел. Повторный поиск стабилен. ResetEditable сохраняет WhereSearchLocked/ProjectLocked. Ранние даты передаются как DateTime без тиков.
- `PersonSearchQueryTests` — 9 passed. Release 0 ошибок, общий набор 2809 passed. P07-B/C PASS; P07-A IMPLEMENTED до сравнения реальной выдачи на P08.
- Протокол `evidence/P07_Search.md`. Коммиты и IIS-публикация этапа не выполнялись. Следующий шаг P08.


## Этап P08

- Реализованы `Home.razor`, `PersonSearchRequest`, `PersonSearchSession` и `Entities/Persons/PersonSearchData`. Поиск через DS_person, текущий сотрудник и настройки через DS_user. Первый пустой вход не читает БД; Enter одна команда; старое поколение отменяется и отклоняется.
- Статический ClayGrid показывает псевдоним/ИНН, лимит PageSize+1 и HasMore. Досье и возврат разделены; Clay возвращает ID, MVC value/label, legacy U+001F. Сброс сохраняет выдачу и внешние ограничения. Создание отложено до P24/P26.
- `PersonSearchFormTests` — 9 passed, включая Razor browse/picker. Release build решения — 0 ошибок; общий набор — 2818 passed, 0 failed, 0 skipped.
- Chrome: первый вход без таблицы; реальный поиск вызвал процедуру, но стенд дважды вернул `Database 'Инвентаризация' is in transition`. ClayErrorBar и состояние ошибки отображаются; 1280/375 px без горизонтального переполнения. Снимки и протокол — `evidence/P08_SearchForm.md`, `P08_Search_Desktop.png`, `P08_Search_Mobile.png`.
- P08-A/B PASS; P08-C IMPLEMENTED до создания P24/P26. P07-A и положительная выдача реальной процедуры остаются непроверенными из-за стенда. Прямой sqlcmd не выполнен: untrusted domain Integrated authentication.
- Development Persons на 5024 и временный Chrome остановлены, CDP-профиль удалён. IIS не менялся: прежний пакет `Persons-20261216-183050-649.zip`. Commit/push/merge и публикация P08 не выполнялись.
- Следующий шаг P09 по `tasks/P09.md`. После восстановления стенда повторить положительный поиск/P07-A; после P24/P26 — отмену создания с сохранением исходного поиска и позиции.


## Завершение фильтров P08

- Добавлены `Components/PersonSearchFilters.razor`, `Entities/Persons/PersonFilterLookup.cs` и `DBSelect/Persons/PersonFilterLookupDataSource.cs`. Восстановлены область/способ поиска, тип, достоверность, проект, страна, ОПФ, ответственные и темы. Маски, включённые пустые списки, роли и внешние блокировки сохраняются.
- Проект/темы/ОПФ читаются через DS_person, страна и сотрудники через DS_user. ОПФ фильтруется по виду лица без потери существующего значения; выбранные сотрудники отображаются по имени. Стендовый справочник тем пуст, выдача без SQL-ошибки; источник тем проверен фикстурами.
- Браузер: PersonType=1 дал 12 строк; добавление Российской Федерации — 2 строки. Повтор с теми же фильтрами вернул те же 2 строки, SHA-256 `8f32ad8cd5a5f159473416e40256250f615a53ef832200d87aafced6cbed7ef7`. ОПФ отображает название, ID только в hidden input. PersonAllBProject=1 и блокировка сохранились после сброса.
- Исправлена отмена запроса при повторной передаче неизменного текста на blur. SQL-отказ и нулевая выдача различаются. Chrome 1280/375 px: body client/scroll 1280/1280 и 375/375, MudAlert=0.
- `PersonSearchFormTests` — 12 passed. Release build решения — 0 ошибок; общий набор — 2821 passed, 0 failed, 0 skipped. P07-A/B/C и P08-A/B PASS; P08/P08-C IMPLEMENTED, создание повторить после P24/P26.
- Development Persons на 5024 остановлен, временный Chrome удаляется. IIS и Git не изменялись. Цель формы поиска выполнена; следующий этап P09.


## Компоновка P08 по legacy

- Добавлен общий `ClayFilterSection` и стили `clay-filter-section` в Controls. Верхние группы поиска и левая панель используют рамки/полосы заголовков в теме Clayzor; старая тема не копируется. Сброс — текстовая `ClayToolbarButton`.
- Chrome: 9 секций, 6 заголовков; поиск работает. На 1280/375 px переполнения нет. Снимки заменены нулевой выдачей без персональных данных.
- Повторная Release-сборка — 0 ошибок; общий набор — 2821 passed. Persons оставлен запущенным на `http://localhost:5024/Search`.


## Финальные исправления панели поиска

- Persons стал публичным submodule `Postnn/Kesco.App.Web.Persons`; gitlink добавлен в main Clayzor через PR 88.
- `SELECT_PersonPreferences` читает все фильтры; пустые маски применяют defaults, URL приоритетен. Добавлены тесты пустых и сохранённых значений.
- Создание вынесено в отдельную верхнюю панель и отключено до P24/P26. Radio строго вертикальные. Поле растянуто через `clay-filter-section__body`; начальный фокус — явный `ClayText.FocusAsync`. Перед сбросом отступ 8 px.
- Chrome: начальный фокус на input, radio=column, input 1038 px при 1440 px, 375/375 без переполнения, MudAlert=0. Снимки нулевой выдачи без персональных данных.
- Для новых Themes и зависимостей выполнены инициализация Themes и merge Entities/Controls с main через stash/pop с сохранением локальных изменений. Полная Release-сборка — 0 ошибок, общий набор — 2823 passed.
- Persons запущен на `http://localhost:5024/Search`.


## Верхняя панель P08 — итоговая компоновка

- Создание размещено в штатном `ClayToolbar`, как на EquipmentForm; отдельных стилей кнопок нет. До P24/P26 нажатие сообщает о неподключённом редакторе.
- Кнопки создания, тема, плотность и справка находятся в общей верхней панели `ClayPageHeader`; золотой разделитель идёт сразу после неё. Ниже WhereSearch, HowSearch и поле ввода образуют одну строку `clay-search-controls`. Видимый заголовок скрыт, название вкладки сохранено.
- Рамки у WhereSearch/HowSearch/поля убраны; поле — 27.5% на десктопе и 100% на узком экране. Между тремя блоками заданы промежутки 24 px. Radio строго вертикальные и выровнены влево. `clay-search-controls` сохраняет `flex: 0 0 auto`.
- Проверка DOM: действия справа присутствуют, разделитель выше заголовка и условий. Release — 0 ошибок, общий набор — 2823 passed. Persons запущен на 5024.
- Устранены двойной разделитель и разрыв фона: лишний `ClayToolbar` удалён из `Commands`, кнопки создания размещены непосредственно в `ClayPageHeader`. Общие стили `ClayToolbar` сохранены без изменений, чтобы не затрагивать остальные формы.
- Для кнопок непосредственно в `ClayPageHeader` подключён существующий селектор тематического оформления. DOM на 1440/375 px: `ClayToolbar` в шапке отсутствует, обе кнопки сохранили класс `clay-form-toolbar-button`, высоту 22 px, шрифт 11 px/700, рамку 1 px и белый фон; одна нижняя рамка панели, горизонтального переполнения нет. Сборка Persons Release — 0 ошибок.
- Заголовок оставлен под разделителем. Для `clay-page-bar__content` задана минимальная высота 34 px; центры обеих кнопок создания и трёх правых действий совпадают на 17 px. На 1440/375 px переполнения нет; сборка Persons Release — 0 ошибок.
- Название вкладки — `Поиск по справочнику лиц`, видимый `h1` отсутствует. Чекбоксы и radio остаются вертикальными и выровнены влево. Всё содержимое под верхним `ClayPageHeader` размещено в `MudPaper clay-search-panel pa-4 pl-8 flex-1`: условия, дополнительные параметры и результаты. Чекбоксы WhereSearch и дополнительных параметров имеют общую координату 38 px; промежуток между границами внешней и внутренней панелей — 17 px на 1440/375 px. Блоки «Показывать только» и «Достоверность лица» повторяют legacy: значения расположены в одной строке на десктопе, с переносом на узком экране. Переполнения нет; сборка Persons Release — 0 ошибок.

## Роли и множественный выбор P08 — 17.12.2026

- Legacy `EmployeeAccessor.HasRolesForBProject` подтверждает роли 71–76. Текущему сотруднику `CurrentUser.Id=4` назначена глобальная роль 71 «Аудитор реализации» через `DS_user` на localhost и на OTR-AGENT. `vwБизнесПроекты` возвращает 20 строк; браузер показывает 9 опций и HasMore. Подпись «только по:» слева, «включая подпроекты» и ClaySelect имеют общий левый край 114 px; ширина выбора 280.6 px.
- Ответственные реализованы без ClaySelect: Add в заголовке открывает Users `return=2&selectedid=...`, возврат value/label через `ClaySelectAdvancedSearchService`; выбранный список и удаление подтверждены в браузере. `URI_user_search` настроен на 5022.
- `sp_Лица_Поиск` через DS_person принял `PersonUsers` с четырьмя ID через запятую без ошибки и вернул пустую выдачу. Сериализация множественного списка также подтверждена существующими тестами.
- Типы лиц реализованы аналогично через Themes `return=2`, `URI_theme_search=5025/search`. Текущий Themes отклоняет `requestId` сообщением «Неподдерживаемый параметр поиска»: его расширенный возврат разрабатывается другим агентом, поэтому сквозной выбор тем остаётся непроверенным.
- Общий набор после изменений: **2823 passed, 0 failed, 0 skipped**; профильные Persons — 20 passed. Persons запущен на 5024, Users на 5022 и Themes на 5025 уже работали.
- Из вызовов Users и Themes удалён унаследованный параметр `t=1`; в браузере оба URL сохраняют только selectedid/return/requestId/returnOrigin/returnAck.

## Выпуск P08 — 17.12.2026

- main: Persons `38a409b`, Entities `7b7613d`, Controls `bce703a`, DBSelect `953b600`, Controls.Tests `61e75da`. Суперпроект main после PR 90: `259514a3e3b7d557912e7c0f3e5cb5260840e9a0`.
- Установлены `Persons-20261217-120626-547.zip` (SHA-256 `C3EEF1799AC96651001A45EB2148F55FB94A65A876A00B85542896A9B3F2D12B`) и Styles с той же меткой (SHA-256 `95B783457604F0D690878E79024FDF01E423F7B6AF2F247EADE1D71C9234633A`). `Test-ClayIis` подтвердил 67 ресурсов и SignalR шести приложений.
- IIS Persons открывается без MudAlert и переполнения, список проектов содержит 9 опций и HasMore. Users на IIS открывается по `/Users/search?selectedid=&return=2...` без t=1. Прежний Persons-20261216-183050-649.zip удалён; новые Persons и Styles сохранены для отката.
- После слияния общих модулей `dotnet build Clayzor.sln` блокируется внешней ошибкой `ResourceWindowTests.cs`: отсутствует `ResourceCardEntry` в текущем Resources. До слияния Release был 0 ошибок, общий набор 2823 passed. Чужая несовместимость не изменялась.
- Development Persons остановлен, созданный CDP Chrome и профиль `build/persons-search-cdp` удалены.

## returnFormat=items — выпуск 17.12.2026

- По актуальным AGENTS.md оба вызова передают `returnFormat=items`; Persons применяет полученные value/label без дополнительного запроса за названиями. main Persons `8d63f62`, суперпроект после PR 93 `21c00df73c42237c07be76f8102386f265489047`.
- Установлен `Persons-20261217-134735-542.zip`, SHA-256 `FEB699BDB2903732D609EF6F0BBDCB0F6573A4BD53DE8E208C6F84F99E41455C`. `Test-ClayIis` с активной Styles `20261217-themes-c04b953`: 67 ресурсов и SignalR шести приложений.
- В IIS Users и Themes открываются с `returnFormat=items` и без t=1. Две темы выбраны и возвращены в Persons с полными названиями, окно закрыто, MudAlert=0. Сквозной возврат подтверждён.
- Старые пакеты Persons удалены, сохранён только текущий. Полная сборка решения по-прежнему блокируется внешним отсутствием `ResourceCardEntry` для ResourceWindowTests; сборка Persons Release — 0 ошибок. Следующий этап P09.

## SQL-пагинация и сортировка P08 — 17.12.2026

- `PersonSearchData` вызывает sp_Лица_Поиск с `PersonSelectTop=NULL`. В том же SQL-пакете создаются временная таблица, `COUNT(*)` и `ROW_NUMBER`; в приложение попадает только запрошенная страница. Сортировка Nickname/INN имеет стабильный вторичный ID.
- `PersonSearchSession` хранит TotalCount, PageNumber, PageSize, SortField и направление. `Home` передаёт их в ClayGrid через `OnQueryChanged`; явный поиск начинается с первой страницы. `FillAvailableHeight=true` и flex-стили заполняют всю правую область.
- main: Entities `74c5230`, Controls `8ab278e`, Persons `0f26e6f`, Controls.Tests `8961781`; суперпроект после PR 96 `8bd6c23661d13b92c9b19d099c1ffdfc948cad51`.
- Прямой DS_person: полный набор 2422 строки, первая страница 2 записи. IIS с сохранёнными фильтрами: 2062 строки, 41 страница по 50; переход на страницу 2 меняет данные. INN ASC сортирует NULL первыми, INN DESC начинается с заполненных значений; бейджи 1↑/1↓ подтверждены.
- Грид при 1440 px занимает 995×687 px и достигает нижней границы рабочей области; при 375 px переполнения и MudAlert нет. `Test-ClayIis` со Styles `20261217-143505-244`: 67 ресурсов и SignalR шести приложений.
- Установлен `Persons-20261217-143505-244.zip`, SHA-256 `090D20B13098D85A36A7F0BCC4467DB6B46EDFA4E30CF6EFCC36BAB4300E599C`. Прежний пакет Persons удалён, текущий сохранён. Полный тестовый проект временно блокируется внешними зависимостями Resources/Themes (`SoapCore`, `System.ServiceModel`); сборка Persons Release — 0 ошибок.
- Дублирующая надпись «Найдено» удалена из `Home`: число отображается только в пагинации, SQL-ошибка сохранена. Persons main `2f9c0d2`, PR 98. Установлен `Persons-20261217-151618-246.zip`, SHA-256 `3AD7DBDB1887DB374036F927ED64ED23BBED7D77DD3C3467E4778190F60559C4`; `Test-ClayIis` 67 ресурсов, DOM без `clay-search-summary` и текста «Найдено», пагинация сохранена.

## Этап P09

- Добавлен отдельный `PersonSimpleSelectDataSource` со всеми фильтрами legacy и проверкой ID по тем же ограничениям. Существующий `PersonSelectDataSource` не изменён.
- `PersonInfoData` проверяет доступ до чтения подсказки; DS_person и DS_user разделены. `PersonInfoHint` читает данные напрямую без HTTP 401, отменяет старое поколение при смене ID.
- Пять тестов `PersonSelectionP09Tests` подтверждают HasMore, регрессию GetByIdAsync, отказ доступа, чтение данных и отклонение устаревшего ответа. Release — 0 ошибок, общий набор **3031 passed**.
- Chrome на 5026: подсказка лица загружается по фокусу и после смены записи не содержит прежних данных. IIS, launcher.json и процесс 5024 не изменялись. Протокол `evidence/P09_Selection.md`. Следующий этап P10.
- После синхронизации всех сабмодулей с origin/main полная Release-сборка — 0 ошибок, общий набор 3026 passed. Установлен `Persons-20261217-154920-343.zip`, SHA-256 `469425221CD1880DEFCE12B93B364C76E9FEF8E0BFF835A320FDD3CC62256547`, и Styles с той же меткой. `Test-ClayIis`: 67 ресурсов и SignalR шести приложений. Прежний пакет сохранён для отката.


## Этап P10 — 17.12.2026

- P09 завершён ранее: `Progress.csv` и `Checks.csv` содержат P09-A/B/C PASS, протокол `evidence/P09_Selection.md`.
- P10 IMPLEMENTED. ОПФ фильтруется по точному PersonType, устаревшие ответы ClaySelect отклоняются, проект использует роли 71–76 и Limit=9, отмена Users сохраняет выбранных сотрудников, PersonAllBProject и внешние блокировки различаются.
- Добавлены `Entities/Persons/PersonRegistrationFormatData.cs` и `SELECT_PersonRegistrationFormat`; маппинг зарегистрирован. Стенд подтвердил, что `ФорматНомеровРегистрацииЛиц` относится к основной БД Persons и читается через `DS_person`; ошибочное первоначальное использование `DS_user` исправлено.
- Тесты: `PersonSearchP10Tests` расширен проверками всех ролей и скрытия редактора без роли; `PersonAccessGuardTests.RevokedProjectRoleBlocksDirectAction` блокирует прямое действие после отзыва роли. Профильный фильтр — 12 passed.
- Chrome: ОПФ 145/149/4 для PersonType 1/3/2; быстрый поиск страны США→Россия оставляет актуальный результат, маску и 145 ОПФ; для России получены ИНН 10 и маска ОГРН. Роль 71 открывает проект, отмена Users сохраняет сотрудника 4. PersonAllBProject=0/1/отсутствие/bad и сброс проверены.
- Скрытый проект в legacy остаётся в модели Card при сохранении комментария; текущий `PersonSearchQuery` сохраняет закреплённый проект. Реальная запись комментария не добавлялась: это зависимый сценарий E22 для P26.
- `dotnet build Clayzor.sln -c Release` — 0 ошибок, 128 предупреждений. Общий набор без Browser — **3043 passed, 0 failed, 0 skipped**.
- Протокол `evidence/P10_Sources.md`; P10-A/B/C PASS для реализованного этапа с явной зависимой проверкой E22. Development Persons на 5024 остановлен. Git, пакеты и IIS не изменялись. Следующий этап P11; `launcher.json` не трогать.


## Выпуск P09/P10 — 17.12.2026

- main сабмодулей: Entities `d39dc17a8d9e5b0e1ecd7e8b026df17ab69e8cff`, DBSelect `72d7569311bce9d60c70f48354eac0f80498c081`, Persons `3dfa00bb9c67c158fd44cfc93a8ec6579e5f9683`, Controls.Tests `5221fbcbbfdc6c3380c8d3c3644c587f23636a13`. Controls закреплён на опубликованном main `9249c7e3f86fd6142b136ca48b3d605bc4516986`.
- Суперпроект: commit `b90c13e`, PR #104 слит в удалённый main `ca9830f7d53ba38d10155a3edd6ee95f9a68c33d`. После слияния Release — 0 ошибок, общий набор 3043 passed.
- Перед публикацией приложение пересобрано и перезапущено на 5024; `/Search` ответил HTTP 200, затем development-экземпляр остановлен.
- Установлен `Persons-20261217-203217-019.zip`, SHA-256 `1AFC0C22CA4854D787E3F388CE5C43B83A20CCC3C3DC6E3B78D67EFF2CF60072`.
- `Test-ClayIis` со Styles `20261217-154920-343`: все маршруты 200, 67 ресурсов, SignalR шести приложений. Chrome IIS: 1198 записей, пагинация 24 страницы, 145 ОПФ при PersonType=1, MudAlert=0.
- Прежние `Persons-20261217-151618-246.zip` и `Persons-20261217-154920-343.zip` удалены. В `C:\ClayzorPackages` остался только текущий Persons для отката. Временные Chrome и CDP-профили удалены.
- Следующий этап P11; `launcher.json` не изменялся.


## Этап P11 — 18.12.2026

- Ошибочная ссылка Controls из выпуска P09/P10 исправлена отдельно: PR #107, удалённый main `d5513d9`, Controls `c3f4b8a`. Release 0 ошибок и 3043 теста прошли перед исправлением P11.
- Реализованы `PersonDossierRequest`, `PersonDossierEntryData` и `Components/Pages/Dossier.razor`: id/employeeId, пять входов, конфликт, AccessDenied без чтения названия, режим сотрудника без лица, PersonMainMenu/hideoldver и отмена устаревших загрузок.
- Chrome подтвердил id=5, employeeid=4 со связью, employeeid=10 без лица, неизвестного сотрудника, совпадающие и конфликтующие ключи, отсутствие лица. SPA-смена id согласована; 375 px без переполнения.
- Добавлена форма `persons.dossier` в `tools/Clayzor.Launcher/launcher.json`; validate без предупреждений, scan видит маршруты, обе команды open --url-only подтверждены.
- `PersonDossierP11Tests` — 6 passed; Release решения — 0 ошибок; общий набор — **3049 passed, 0 failed, 0 skipped**. P11-B PASS.
- Для устранения блокировки в `src/Kesco.App.Web.Users/web.config` добавлен `URI_person_form=http://localhost:5024/Dossier.aspx`; Users перезапущен на 5022. Оба маршрута возвращают 302 и в Chrome открывают лицо 5 без цикла; `hideoldver` и `PersonMainMenu=false` сохраняются, 375 px без переполнения.
- Протокол `evidence/P11_Dossier.md`; Progress P11=IMPLEMENTED, Checks P11-A/B=PASS. Development Persons на 5024 остановлен, Users оставлен запущенным. Git, пакеты и IIS не изменялись после команды на выпуск. Следующий этап P12.


## Этап P12 — 18.12.2026

- Реализованы `PersonDossierData` и `PersonDossierSections`: порядок 7–10/5/6, известные представления, безопасный неизвестный ViewName, независимые состояния и права при каждом RefreshSection.
- На стенде подтверждена сигнатура `sp_Лица_Досье_Context`: только КодЛица, DateOld, Версия. Неподдерживаемый параметр списка удалён после воспроизведения ошибки; фильтрация секции выполняется в модели.
- История 0/1/2 отменяет устаревшие запросы; начальная выдача используется повторно без SQL. Смена лица через `@key` удаляет прежний компонент и его состояние. Общего кэша пользователей нет.
- `PersonDossierP12Tests` — 5 passed; фикстура P11 дополнена новой загрузкой секций. Release решения — 0 ошибок; общий набор — **3054 passed, 0 failed, 0 skipped**. Одиночный промежуточный сбой UsersSearch изолированно прошёл, итоговый прогон зелёный; тест не менялся.
- Chrome: 14 секций, порядок legacy, 1→2→0, RefreshSection без изменения соседних, независимое сворачивание, 375 px без переполнения и MudAlert.
- Протокол `evidence/P12_Sections.md`; P12-A/B/C PASS, Progress=IMPLEMENTED. bind-Message и UsersPhotoFlowTests не менялись. Новых записей Launcher не потребовалось.
- Development Persons и временный Chrome остановлены. Git, пакеты и IIS не изменялись. Следующий этап P13.


## Визуальная доработка P12 — 18.12.2026

- По замечанию владельца заменён сырой вывод секций на общий `ClayFilterSection`: заголовок и действия в одной полосе, строки через `MudText`, HTML legacy из значений удалён.
- Проверены снимки на 1440 и 640 px: выравнивание сохраняется, `<b>` не выводится, переполнения нет. Повторные Release-сборка — 0 ошибок и общий набор — **3054 passed**.
- Development Persons и временный Chrome остановлены. Коммиты и IIS не изменялись.


## Этап P13 — 19.12.2026

- Добавлены `PersonDossierMenuData`, `PersonDossierLinks` и `PersonDossierMenu`: роли, динамические команды, специальные URL, единый возврат и отмена без изменений.
- `PersonDossierSections` поддерживает скрытие меню, внешнее обновление и resourceRef с одиночным открытием текущего ID через общий механизм окон.
- В Persons настроены URI_wiki_help и темы persons/search/persons/dossier. В Controls добавлен общий `clayFormHelp.js`; F1 открывает справку текущей вложенной формы один раз без повторных обработчиков. Вторая полоса действий досье отключена.
- `PersonDossierP13Tests` — 6 passed. Release решения — 0 ошибок; общий набор — **3060 passed, 0 failed, 0 skipped**. Промежуточный ResourcePageTests изолированно прошёл, итоговый прогон зелёный; чужой тест не менялся.
- Chrome: меню и причины недоступности, PersonMainMenu=false, ресурс после refresh, F1 с фактической загрузкой документации. Новых записей Launcher не потребовалось.
- Протокол `evidence/P13_Menu.md`; P13-A/B/C PASS, Progress=IMPLEMENTED. Development Persons и временный Chrome остановлены. Git, пакеты и IIS не изменялись. Следующий этап P14.


## Исправление меню P13 перед общей целью

- Собственный `PersonDossierMenu` удалён. Досье использует существующий `ClayMenu` непосредственно в `PersonDossierSections`; поведение и тесты сохранены.
- Release 0 ошибок, общий набор **3060 passed**. Chrome: три меню и их пункты доступны, PersonMainMenu=false скрывает меню, MudAlert=0.
- По общей цели после этой проверки выполняются commit/push/merge. Затем P14, P15, P19, P20, P21, P22, P23 и P30. P16/P18 остаются DEFERRED.


## Ревью · блок А — 20.12.2026

- Исправлены область ролей по personId, свежие роли перед командой, новые пороги/Verified, потеря доступа с очисткой родителя, поколение меню и владение CTS. Подробности — `evidence/Review_After_P13.md`.
- Release 0 ошибок, общий набор **3066 passed**, Chrome без MudAlert. Следующие блоки Б/В/Г и 1–8 остаются в активной цели. P14 не завершён и не помечен PASS.
- После проверки блока А выполняется commit/push/merge согласно общей цели. Development Persons и временный Chrome остановлены.


## Ревью · блок Б — 20.12.2026

- Досье загружает PersonEditorPreferences через DS_user до контекста, принимает и сохраняет clid при переходах. Восстановлены DateOld, PersonChange и раздельные маски J/N, включая намеренно пустой набор.
- Раскрытие сохраняется после Refresh/Reload и дочернего возврата; записываются только изменённые настройки. Сохранения сериализованы, частичный успех обновляет baseline по подтверждённым полям, последняя осознанная настройка имеет приоритет. Сбой записи не повторяет бизнес-чтение.
- Исправлены подписи DateOld 1/2. Добавлены ресурсы CaptionKey для ru/et/neutral с резервной подписью БД. Подробности и команды — `promts/Persons_Clayzor_Migration/evidence/Review_After_P13.md`.
- Release-сборка решения: 0 ошибок, 133 предупреждения. Общий набор без Browser: **3077 passed, 0 failed**. Связанные тесты: 51 passed и отдельная проверка частичного отказа 1 passed.
- Chrome 159 на Release 5024, лицо 5: изменение раскрытия, Refresh, восстановление и повторная загрузка успешны; новые пункты меню видны, прежняя подпись удалена. Настройка возвращена к исходной, рабочие данные/роли не изменялись. Временный Chrome и профили удалены.
- Persons оставлен запущенным через Launcher, PID 4964, Release, порт 5024. IIS и пакеты не менялись. P16/P18 остаются DEFERRED; P14 не завершён.
- Зафиксированы Persons `63c058e6ced92dfb9531073a12bdbf2c45003e46`, Controls.Tests `77778296fd12ac7bb77535ede4011ec2278253a8`; суперпроект commit `8d56dd2`, PR #112 слит, удалённый main `2c09d0cd4b5d271988ab5ed8e11ba43fe2b2af25`.
- Следующее действие — блок В: единый URL/доступность, return=1, hideOldVer, ресурсы и F1.


## Ревью · блок В — 20.12.2026

- `PersonDossierLinks` едино проверяет/строит абсолютные URL, учитывает BaseUri/PathBase и отключает неперенесённые локальные формы до нажатия. Пункты 9/10 используют действующие URI_requisites_form/URI_natural_form при наличии. hideOldVer передаётся только в редактор версии реквизитов.
- Команды досье используют одиночный return=1/items. Store.aspx и Card.aspx с особыми legacy-возвратами отключены до соответствующих редакторов; Stores-стенд отсутствует. Подтверждённое создание не повторяется при сбое навигации; сбой чтения после успеха имеет отдельный retry.
- Добавлен безопасный разбор нескольких a.resourceRef с собственными ID. F1 учитывает активный модальный стек, repeat/defaultPrevented и двойную загрузку; отсутствие JS не блокирует форму.
- Проверки: P13 **15 passed**, production Chrome F1 **1 passed**, общий набор **3084 passed, 0 failed**, Release **0 ошибок**. Внешний ResourcePageTests.ExtraUnitRoundTrip один раз упал по stale event handler, изолированно прошёл без изменений, полный повтор зелёный.
- Реальный Chrome на 5024: лицо 5, F1=1 click, production script загружен, 13 секций, MudAlert=0. Временный Chrome/профили удалены. Persons после финальной сборки остановлен через Launcher. IIS и пакеты не менялись.
- Код: Persons `5f675e3`, Controls `125038c`, Controls.Tests `56bf212`.
- Протокол — `evidence/Review_After_P13.md`. Следующий этап после commit/push/merge — блок Г; P14 не завершён, P16/P18 DEFERRED.


## Ревью · блок Г — 20.12.2026

- Persons поддерживает два типизированных ключа сортировки с направлениями; КодЛица добавляется последним один раз. Глобальный ClayGrid не менялся.
- Подсказка сохраняет ContactType/InDictionary, различает телефонные типы 20–39, email и сотрудника −1; один +, локальный текст, внешний справочник, пустой список, отказ и SQL-retry разделены. Битый логотип скрывается.
- PersonLogo проверяет полные PNG/JPEG/GIF и доступ при каждом чтении. Users/Themes принимают осознанный [], отклоняют не-массив/дубли, сохраняют ID при отмене.
- Связанные тесты **24 passed**, общий набор **3090 passed, 0 failed**, Release **0 ошибок**. Реальные Chrome-сценарии Users/Themes: значение, отмена и очистка прошли; два бейджа сортировки, направления и снятие ключа подтверждены. MudAlert=0.
- Persons и Themes остановлены через Launcher, Users не останавливался. Временный Chrome/профиль удалены. IIS и пакеты не менялись. Детали — `evidence/Review_After_P13.md`.
- Код: Entities `fd08abd`, Persons `5fa0926`, Controls.Tests `1db591f`.
- Следующий этап после commit/push/merge — пункты 1–8 ревью: сначала пагинация/входные ограничения/доставка, затем поздние ответы, соответствие сотрудника и реестры. P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 1 — 20.12.2026

- Home/ClayGrid используют один PageSize от загрузки настроек до execute, Enter, сортировки и страниц. Смена размера начинает с первой страницы и сохраняет только PersonPageSize через DS_user/CLID; сбой записи не блокирует поиск.
- PersonSearchSession привязывает пагинацию к последнему выполненному запросу. Редактирование условий не подменяет набор при перелистывании.
- Настоящий Home/ClayGrid проверен на 45 записях и смене 30→20→Enter. Детерминированные наборы 0/1/30/31/45/120/1198 проходят без пропусков/повторов. Ошибка записи настройки покрыта.
- Профильные **25 passed**, общий набор **3100 passed**, Release **0 ошибок**. Chrome: 2338 записей, 30 строк, 78 страниц; страницы 1 и 2 без общих ID, MudAlert=0. Persons и временный Chrome остановлены/удалены.
- Код: Persons `2dbb46e`, Controls.Tests `9eea151`.
- Детали — `evidence/Review_After_P13.md`. Следующий этап после commit/push/merge — пункт 2, входные ограничения. P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 2 — 20.12.2026

- Реализованы LockedFilters/InitialValues, legacy-правила непустого/пустого/пробельного ввода и _-стартовых значений; сброс, UI и внешние возвраты используют одни ограничения. Строгие даты/ticks/повторы/флаги и WithDefaults проверяются до БД.
- Home подписан на LocationChanged, сбрасывает старое состояние/requestId и отменяет чтение. Профильные **41 passed**, Release **0 ошибок**. Chrome подтвердил блокировки, сброс, SPA-навигацию и ошибку ticks без грида.
- Первоначально этап не выпускался. Полный прогон содержал: внешние `NetFormTests.OkWithoutChanges_ClosesWithoutSql` и `SocketValidation_DoesNotWrite` стабильно получают +1 SQL, включая изолированный повтор. Остальные 3105 passed. Inventory и чужой тест не менялись.
- Изменённые модули: Entities, Persons, Controls.Tests; evidence и этот handoff обновлены. Persons остановлен, временный Chrome/профиль удалены. IIS не менялся.
- После восстановления диагностики выполнена полная пересборка: Release 0 ошибок, общий прогон **3107 passed, 0 failed**. Код: Entities `842792e`, Persons `bff0a66`, Controls.Tests `25a137e`. Внешний блокер снят; выполняется отложенный commit/push/merge пункта 2, затем пункт 3 (доставка выбора).


## Ревью · пункт 3 — 20.12.2026

- Исправлен items-возврат Home: один объект с числовым value/label; скалярный режим сохранён. PersonDialogEntry строго проверяет режимы, дубли, returnAck и наличие канала; Legacy без канала отключает выбор вместо ложного закрытия.
- Перед выбором ID свежо проверяется через тот же поиск и последний выполненный фильтр; устаревший ID не отправляется. CanSelectAsync читает все страницы. Ошибки/false не имитируют успех.
- Профильные **38 passed**, общий набор **3112 passed, 0 failed**, Release **0 ошибок**. Chrome: два родителя получили по одному сообщению со своими requestId и корректным items, перекрёстной доставки нет.
- Существующие ACK/recovery/AdvancedSearchServiceTests не менялись; доверенные адреса не расширены. PersonSelectionSession остаётся для будущего редактора, второго состояния выбора нет.
- Persons и временный Chrome остановлены/удалены. IIS/пакеты не менялись. Детали — `evidence/Review_After_P13.md`.
- Код: Entities `e0de542`, Persons `74af0a7`, Controls.Tests `5a58dc0`.
- Следующий этап после commit/push/merge — пункт 4: простой выбор и восстановление по ID. P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 4 — 20.12.2026

- Исправлен простой выбор: GetById больше не содержит несвязанный @Search и сохраняет все ограничения. SQL перенесён в Entities/SQLQueries.cs, чтение — в PersonSimpleLookupData; публичный фильтр DBSelect сохранён.
- Восстановлена legacy-семантика поиска по всем словам и StartsWith с начала любого слова; нормализация, RL и спецсимволы LIKE проверены. Полный PersonSelectDataSource не менялся.
- Отрицательный тест до исправления упал на @Search в команде по ID. После: профильные **14 passed**, Release **0 ошибок**, общий набор **3117 passed, 0 failed**. Действующий DS_person: read-only проверки ID/фильтров/пустых наборов/9/10 и синтетических режимов прошли.
- Chrome Release 5024: основной `/Search?execute=1`, грид 1, строк 30, MudAlert=0. Отдельного UI простого источника ещё нет; это не отмечено как интеграция будущего редактора.
- Persons остановлен; временные стендовые/Chrome-тесты, процесс и CDP-профиль удалены. Рабочие данные, роли, IIS и пакеты не менялись. Детали — `evidence/Review_After_P13.md`.
- Код: Entities `d3d8540`, DBSelect `c4c62aa`, Controls.Tests `7b040f7`; все три main отправлены в origin.
- Следующий этап после commit/push/merge — пункт 5: поздние ответы подсказки, поиска и внешних окон; затем пункт 6. P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 5 — 20.12.2026

- PersonInfoHint использует CTS своей операции и безопасно очищает регистрацию при смене лица/Dispose. PersonSearchSession не выпускает позднюю SQL-ошибку после нового результата или Dispose; актуальная ошибка сохраняет Failed и DALC-диагностику.
- Users/Themes получают версии конкретного фильтра: отключение/сброс/повторное включение делают старый ответ Stale. Общий Controls не менялся.
- До исправления новые тесты воспроизвели TaskCanceledException, SqlException и Accepted старого окна. После связанные классы **50 passed**, Release **0 ошибок**, общий набор **3121 passed, 0 failed**.
- Chrome: реальный Users 5022 из Persons 5024, отключение→включение→старый production returnValue вернул false/Stale; старая подпись не применена, MudAlert=0. Рабочие данные не менялись.
- Persons и временный Chrome остановлены/удалены, временные пробы удалены; Users не останавливался. IIS/пакеты не менялись. Детали — `evidence/Review_After_P13.md`.
- Код: Persons `df4440b`, Controls.Tests `7b282b6`; оба main отправлены в origin.
- Следующий этап после commit/push/merge — пункт 6: соответствие сотрудника/лица и неоднозначный TOP(1). P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 6 — 20.12.2026

- SELECT_PersonInfoEmployee принимает EmployeeId и читает до двух связей. Явный сотрудник не подменяется; потерянная связь даёт Conflict. При входе только по лицу неоднозначный сотрудник, его проход/контакты не показываются.
- До исправления воспроизведены подмена А→Б, Ready после потери связи и ошибки двух строк в досье/подсказке. После P11/P09 **25 passed**, Release **0 ошибок**, общий набор **3125 passed, 0 failed**.
- Chrome: read-only выбрана реальная пара сотрудник–физлицо; прямые id+employeeid/id и оба Users user.aspx/user.ashx открывают то же досье без цикла и MudAlert. Персональные данные в протокол не записывались.
- Persons и временные Chrome/профили остановлены/удалены, временные тесты удалены; Users не останавливался. IIS/пакеты/рабочие данные/роли не менялись. Детали — `evidence/Review_After_P13.md`.
- Код: Entities `012faa2`, Controls.Tests `9f68c6c`; оба main отправлены в origin.
- Следующий этап после commit/push/merge — пункт 7: ширина CSV, строгий verify.py, статусы/оркестратор/документация. P14 не завершён, P16/P18 DEFERRED.


## Ревью · пункт 7 — 20.12.2026

- CSV восстановлены стандартным writer: Progress 63 строки/9 полей, Checks 219/7, Interfaces 50/8; badWidth=0. ID, порядок и состав сохранены. Исходные ошибки: 14/41/25 строк соответственно.
- verify.py проверяет заголовки, ширину с номером строки, статусы, уникальные ключи и PASS-свидетельства; прежние 986 ссылок и критерии проходят. verify_tests.py — **6 passed**.
- Оркестратор и docs/Persons-Migration.md обновлены; старые протоколы оставлены историей, фиктивных PASS нет. Детали — `evidence/Review_After_P13.md`.
- Для проверки использован временный portable Python 3.11.9 в build; система и зависимости проекта не менялись. Временный интерпретатор, repair-скрипт и __pycache__ удаляются после финальных проверок.
- Следующий этап после commit/push/merge — пункт 8: финальная приёмка ревью; затем P14. P16/P18 DEFERRED, P31/P44 не входят.


## Ревью · пункт 8 — 20.12.2026

- Повторное ревью завершено: А–Г и 1–7 имеют воспроизведение, исправление, проверки и доказательства. Критические замечания устранены, P14 разрешён.
- Итог: Release 0 ошибок, общий набор **3125 passed**, verify.py 63/219/986 и badWidth=0, verify_tests **6/6**. Chrome и read-only SQL подтвердили критические сценарии.
- PR пунктов 4–7: #119, #120, #121, #122; удалённый main после пункта 7 — `5d82570eae6aaea4a6dcb383b80a48b4cc5f70fd`. Непреднамеренных gitlink нет.
- Будущие редакторы, реальный Stores, подключение простого UI и ранние двухпользовательские/reconnect проверки не отмечены выполненными. P16/P18 DEFERRED, P31/P44 вне цели. IIS/пакеты не менялись.
- Следующий этап после commit/push/merge пункта 8 — P14.


## Этап P14 — 20.12.2026

- Подтверждены Info, локализация, автор/ClayLocalTime, группировка TabId→Sprt, Дата@, права порогов, выбор ID версии, DateOld и скрытие пустых секций.
- Добавлен `PropsReturnKeepsHistoryAndRefreshesDates`: возврат редактора сохраняет DateOld=1, обновляет Props и показывает новые значения/автора/дату. `PersonDossierP14Tests` — **4 passed**.
- Release **0 ошибок**, общий набор **3126 passed, 0 failed**. Chrome на досье 5: Info и «данные юридического лица» присутствуют, MudAlert=0.
- Реальный внешний редактор версии остаётся P27; URL и фактический ApplyChangeAsync проверены отдельно, стенд P27 не объявлен проверенным. Доказательства — `evidence/P14_InfoProps.md`.
- Persons и временный Chrome остановлены/удалены, временная проба удалена. IIS/пакеты/рабочие данные/роли не менялись.
- Следующий этап после commit/push/merge — P15. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P15 — 20.12.2026

- Stores группируются по Caption внутри TabId, Link открывает связанное лицо, Id — свою запись; CertificateNP плоский. Внешний редактор использует метаданные/URI_store_person и недоступен без адреса без блокировки остальных секций.
- Успех вызывает RefreshAsync только нужной секции; отмена сохраняет DOM без SQL. resourceRef сохранены. CRUD/приложение Stores не создавались.
- P15 **4 passed**, P13/P15 **19 passed**, Release **0 ошибок**, общий набор **3130 passed**. Один внешний SSL connectivity тест сначала упал, изолированно прошёл без изменений, полный повтор зелёный.
- Chrome: досье 5, секции загружены, MudAlert=0. Доказательства — `evidence/P15_Stores.md`. P15-A PASS; P15-B IMPLEMENTED, реальный Stores недоступен.
- Persons и временный Chrome остановлены/удалены, временная проба удалена. IIS/пакеты/рабочие данные/роли не менялись.
- Следующий этап после commit/push/merge — P19. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P19 — 20.12.2026

- Добавлены PersonTypeSelection и PersonTypeSelectionSession: отдельная обработка тем 0/1/2, потомки/предки с visited, атомарные каталоги, единый SelectedIds с невидимыми ID, отмена/очистка/удаление и поколения.
- PersonTypeLookup.ByIdsAsync восстанавливает только видимые метаданные. PersonTypes в досье группируются по Caption и сортируются без учёта регистра; запись остаётся P20.
- Профильные **6 passed**, Release **0 ошибок**, общий набор **3136 passed**. Read-only DS_person: доступные типы и непустое дерево. Chrome: раздел типов лица без MudAlert.
- Первый вариант теста гонки остановлен из-за сериализации DbManager; заменён детерминированной проверкой применения поколений после чтения, без блокировки SQL-гейта. Доказательства — `evidence/P19_TypeSelection.md`.
- Persons и временный Chrome остановлены/удалены, временная проба удалена. IIS/пакеты/рабочие данные/роли не менялись.
- Следующий этап после commit/push/merge — P20. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P20 — 20.12.2026

- PersonTypeWriteData атомарно читает/блокирует назначения, проверяет свежий доступ и Visible/Expected, вызывает процедуру только для разности. Невидимые/служебные сохраняются, повтор без DML, ошибка откатывает.
- Пустой ЮЛ запрещён до SQL; ФЛ/ИП отдельно. PersonTypeSelectionSession.SaveAsync даёт Saving с finally, защиту повторной записи и refresh нужной секции после успеха.
- Профильные **5 passed**, Release **0 ошибок**, общий набор **3141 passed**. SQL Server read-only подтвердил параметры процедуры; Chrome без MudAlert.
- Рабочие записи не менялись: DML/rollback проверены фикстурой. Доказательства — `evidence/P20_TypeWrite.md`. P20-A/B/C PASS.
- Persons и временный Chrome остановлены/удалены, временная проба удалена. IIS/пакеты/рабочие данные/роли не менялись.
- Следующий этап после commit/push/merge — P21. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P21 — 20.12.2026

- ResponsibleEmployeeWriteData атомарно сохраняет разность пар, неизменённые Личное и проверяет свежий уровень/сотрудников/Expected. SetPersonalAsync адресует одну пару.
- ResponsibleEmpls получил замену через Users, сортировку, ссылки и Личное. Ответ Users валидируется целиком; Merge вызывает Reload всего досье, флаг — только Refresh секции. Поиск не вызывает Merge.
- Профильные **4 passed**, Release **0 ошибок**, общий набор **3145 passed**. P21-A/C PASS; P21-B IMPLEMENTED: отдельный Chrome из досье не подтверждён из-за недоступной кнопки на выбранном лице, права не менялись.
- Persons и временный Chrome остановлены/удалены, неудачная проба удалена. IIS/пакеты/рабочие данные/роли не менялись. Доказательства — `evidence/P21_Responsible.md`.
- Следующий этап после commit/push/merge — P22. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P22 — 20.12.2026

- PersonCardPeriodData переносит legacy-поиск свободного интервала с read-only доступом. До→To вычитается один день один раз; 1980/2050 открыты, From≥2050 запрещён, время/пояс не сдвигают дату.
- Добавлены Card.aspx/Card/Card/Index с общими контролами и ClayDialogResult PersonID/From/To без записи. Исправлено сохранение ошибки при повторном рендере; смена idclient сбрасывает состояние.
- Профильные **4 passed**, Release **0 ошибок**, общий набор **3149 passed**. Реальный SQL после экранирования алиасов и Chrome production finish прошли. Ru/et и пустая дата покрыты.
- Основной Launcher зарегистрировал persons.card; config validate 8 приложений без предупреждений, URL сформирован. Launcher main commit `d787284`, EXE не менялся.
- Persons и временный Chrome остановлены/удалены, временные пробы удалены. IIS/пакеты/рабочие данные/роли не менялись. Доказательства — `evidence/P22_CardPeriod.md`.
- Следующий этап после commit/push/merge — P23. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P23 — 20.12.2026

- PersonDuplicatePolicy разделяет полное/частичное, роли 11/12, WriteGranted и Granted=false без раскрытия. Snapshot SHA-256 связывает согласие с полями.
- PersonDuplicatesDialog на MudDialog+ClayGrid возвращает Cancel/Existing/Confirmed без анализа подписи Confirmed, поддерживает ID=0 нового и блокирует повтор. Existing не сохраняет текущий объект.
- Профильные **4 passed**, включая реальный IDialogService и все исходы. Release **0 ошибок**, общий набор **3153 passed**. P23-A/B/C PASS.
- Отдельный маршрут ради теста не создавался; запись/Chrome-переход из будущих P24/P26 не объявлены проверенными. Доказательства — `evidence/P23_Duplicates.md`.
- Рабочие данные/роли/IIS/пакеты не менялись. Следующий этап после commit/push/merge — P30, последний в текущей цели. P16/P18 DEFERRED, P31/P44 вне цели.


## Этап P30 — 20.12.2026

- Contacts группируются по Caption, LinkText 20–39 разбирается по U+001F без исходящих вызовов. Редактирование использует ChangedBy/уровень/порог. Пустая секция сохраняет блок актуальности.
- ContactActualData читает автора/UTC и после свежего доступа вставляет CurrentUser.Id+GETUTCDATE() одной записью. ConfirmDialog: отмена без SQL, повторная операция блокируется, успех обновляет только текущую секцию, ошибка откатывается без успеха.
- Профильные **5 passed**, Release **0 ошибок**, общий набор **3158 passed**. Read-only SQL и Chrome Contacts прошли. Доказательства — `evidence/P30_Contacts.md`. P30-A/B/C PASS.
- Persons и временный Chrome остановлены/удалены, временная проба удалена. IIS/пакеты/рабочие данные/роли не менялись.
- После commit/push/merge P30 выполнить финальный аудит активной цели: все требуемые этапы и реестры, verify.py, gitlink, удалённый main. P16/P18 DEFERRED, P31/P44 не входят.


## Этап P31 — 21.12.2026

- Links и LinksEmpls используют Link для перехода и PersonInfoHint, Id — для правки. TabId 11/12 объединяются, сортируются по LinkText+Field; Order=200/300 выводят штатные сообщения. Refresh заменяет снимок без дублей.
- `PersonLinkedSectionsTests` — **3 passed**; Release **0 ошибок**, общий набор **3161 passed**. Read-only SQL и Chrome на Release 5024 прошли без MudAlert. Доказательства — `evidence/P31_Links.md`; P31-A/B/C PASS.
- Persons и временные пробы остановлены/удалены. IIS/пакеты/рабочие данные/роли не менялись. Entities main `cb753634765703625677bd0bb51b2e69102fe74f`; Persons main `6d1626162cd0dab0704c8d8c8fb0bec7e90c758d`; Controls.Tests main `408c5660a1151548ca75df575871368f43ba41af`. Суперпроект слит через PR #132; удалённый main `dbec5993755a267ab1b5e715c3622e8d8ba51e8b`.
- Следующий этап — P32 по `tasks/P32.md`; затем P28 → P24 → P25 → P27 → P26 → P29 → P33. P16/P18 DEFERRED, P44 исключён.


## P32 — реализация и проверки завершены 21.12.2026

- Работа была приостановлена по команде владельца и возобновлена по последующей команде Continue. Сейчас выполняется выпуск P32.
- P32 реализован. Progress.csv и Checks.csv обновлены: P32 IMPLEMENTED, A/B/C PASS. Entities main `c1def300f50c245f03128a9540e1f2306c197d9b`; Persons main `7888bb912f104db2cffc2a8b7fa853a98611f255`; Controls.Tests main `2f8be874996c5f0172dd1f6f1be6c6aa7f254805`. Суперпроект слит через PR #133; удалённый main `81be6cc7f5812ea42d15a820b4aa7f51fe189b73`.
- Изменены `src/Clayzor.Lib.Entities/DatabaseEnums.cs`: добавлены подтверждённые `ТипыСвязейЛиц` 1–4; `SQLQueries.cs`: чтение/запись связи, контакты и падежи; новый `Persons/PersonLinkData.cs`. В Persons добавлены `Services/PersonLinkRequest.cs`, `Components/Pages/Link.razor`, локальный `@link_form` в `Services/PersonDossierLink.cs`. В Controls.Tests добавлены `PersonLinkDataTests.cs` и `PersonLinkFormTests.cs`.
- Домен реализует чтение по ID или новой паре, фиксированную сторону, проверку фактических типов, обязательные стороны, From<To, Description≤300, Parameter 0/1/2, включительную До→исключительную +1 день, свежую Windows-личность, транзакцию, точный повтор без второй вставки, конфликт исходного снимка и запрет удаления при контактах. Процедура `dbo.sp_Лица_InsUpdDel_СвязиЛиц`, WhatDo 0/1/2.
- `PersonLinkDataTests` — **10 passed**, `PersonLink*` с P31 и формой — **15 passed**. Полная Release-сборка решения — **0 ошибок**, общий набор без Browser — **3173 passed, 0 failed**. Проверены четыре пары и обе стороны входа, смена типа, даты/длина/параметр, направление и невалидная пара, идемпотентность, удаление/чужой ID/контакты, неизвестное слово без записи, фильтры ClaySelect и повторный Save без второй вставки.
- Read-only .NET metadata через DS_person подтвердила 9 параметров процедуры (без output), четыре типа 1→1/2, 2→1/1, 3→2/2, 4→2/1, колонки vwСвязиЛиц и vwКонтакты. Определение процедуры и FK недоступны (NULL/пустой список); удаление поэтому предварительно проверяет vwКонтакты в транзакции.
- Прямой `sqlcmd -E` недоступен: login from untrusted domain. Read-only проверка через DbManager показала SQL 208: `Инвентаризация.dbo.fn_SplitIntoWords` отсутствует на DS_person и `dbo.fn_SplitIntoWords` отсутствует на DS_user. `PersonCaseData` разделяет разбор слов DS_user и Падежи DS_person, но фактический стендовый вызов остаётся BLOCKED; фиктивный PASS не записывать.
- UI создан: `/Link`, `/Link.aspx`, `/Link/Index`, строгий parser, фильтрованные ClaySelect, один Save для Enter/кнопки, фокус свободной стороны, FORM-01 отмена/reset, ClayEditorFocusScope, ClayChanged, ConfirmDialog удаления и возвраты. Локальный `@link_form` подключён в `PersonDossierLinks`.
- Chrome/read-only проверка выполнена после исправления перевода строки в составном SQL: новая и существующая связь открываются без MudAlert, фокус на свободной стороне, 375 px без переполнения. Доказательства — `evidence/P32_Links.md`. Следующий этап P28 начать после commit/push/merge P32.
- Временная `build/validation-artifacts/p32-metadata` удалена. IIS/пакеты/рабочие данные/роли не менялись. Persons не запускался.


## Этап P28 — 21.12.2026

- Добавлены типизированные Individual/Juridical InsUpd, SaveAction 0–3, RETURN NewID, SaveIssue и серверная политика Check. Действие 2 не получает карточные поля. Подтверждение совпадения связано со снимком и ролями.
- PersonCompositeSaveData использует одну транзакцию DS_person и внутренние методы P20/P21/P32. Natural 2→1/3, зависимости после NewID, работодатель через P32, один commit, rollback без автоматического retry. PersonSaveOperationSession объединяет Enter/кнопку.
- P28 — **14 passed**; регрессии транзакционных рефакторингов — **19/19**; полная Release — **0 ошибок**; общий набор — **3187 passed**. Chrome Dossier/Link без MudAlert. Доказательства — `evidence/P28_Save.md`; A/C PASS.
- P28-B IMPLEMENTED, не PASS: рабочая запись не разрешена, реальные RETURN/commit не проверялись. Текст процедур недоступен principal; игнорирование полей сервером не присвоено бездоказательно.
- Persons остановлен, временные пробы/профили удалены. IIS/пакеты/рабочие данные/роли/схема не менялись. Entities main `423d63a2506b653a7965fca1c978a38fa487dd49`; Persons main `64e863ad18c9c38e7400dafaf30d94aff09b3251`; Controls.Tests main `485023b3eebcd59b5dda050e6fd26cff9d7794a1`. Выполняется слияние суперпроекта P28; затем P24.


## Persons/Search — шесть исправлений после независимого ревью, Draft PR 22.12.2026

- Выполнены только согласованные исправления существующего поиска; миграция и следующие функциональные этапы не возобновлялись. Добавлены сводка внешних ограничений, состояние отмены чтения с сохранением прежнего успеха, навигация по строке/псевдониму, однокомандная проверка ID, ссылки и подсказки сотрудников, защита отложенного возврата при смене адресата.
- Draft PR: Entities #40 https://github.com/Postnn/Clayzor.Lib.Entities/pull/40 (`90eab45`), Persons #2 https://github.com/Postnn/Kesco.App.Web.Persons/pull/2 (`7835ad7`), Controls.Tests #81 https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/81 (`6e9ca52`). Единая ветка `fix/persons-search-review-20261222`.
- Release `Clayzor.sln` — 0 ошибок, 232 предупреждения. Профиль `PersonSearch/PersonDialog/PersonSelectionP09` — 107/107; обязательный `shared + persons` — 13/13; полный набор без Browser — 3266/3266; PageSize 5/8 — 1/1. UI scan — 0 ERROR и ожидаемый REVIEW UI04; contract — 114/114; budget — 8 расчётных состояний.
- Первый выбранный прогон до исправлений — 20 Failed. Исходные TRX не создавались, поэтому `check.py proof` Failed→Passed для шести дефектов формально не выполнялся. Итоговые TRX, исходные/итоговые файлы, журналы и checksums подготовлены во внешнем `Persons-Search-evidence.zip`.
- Тест `PageSizeFiveWithEightRowsPersistsAcrossReopening` проверяет только PageSize=5 при первом и повторном открытии и TotalCount=8. Отсутствие пагинатора не закреплено как правильное поведение; централизованное исправление и вторая страница — Codex G1.
- Node.js не найден в PATH и доступных локальных средах; установка не выполнялась, `.mjs` остаются непроверенными. Браузер, приложения, IIS и рабочая БД не запускались. Начальный фокус открыт для браузерной проверки.
- По решениям владельца глобальный cookie-протокол и сохранение дополнительных фильтров не реализовывались. ClayGrid/ClayTree/DALC/общие CSS и JS, схема БД и процедуры не менялись. Локальные Natural/P24 и другие чужие изменения сохранены и исключены из коммитов.


## Persons/Search R2 — повторное ревью шести исправлений 22.12.2026

- Исправлены гонки выбора устаревшей выдачи, записи PersonPageSize в чужой CLID, восстановления принятой страницы/размера/сортировки после отмены и передачи фактического SQL с параметрами в ClayErrorBar. EmployeeInfoHint использует focusin на вложенной ссылке. Добавлены проверки 23 аргументов процедуры и задержанных MVC/Legacy возвратов.
- Новые SHA: Entities `6066ad4`, Persons `801881b`, Controls.Tests `feb3e9f`; обновлены существующие Draft PR #40, #2, #81 и gitlink #144. История R1 сохранена.
- Исходный расширенный прогон R2 — 12 Failed/4 Passed; дополнительная поздняя SQL-ошибка — Failed. После исправлений R2 — 17/17; 13 проверок `check.py proof` Failed→Passed успешны. Контрольные SQL-контракт, новый выбор после отмены и два MVC/Legacy сценария — Passed→Passed.
- Release `Clayzor.sln` — 0 ошибок. Профиль — 124/124; shared + persons — 13/13; P10 — 11/11; полный набор без Browser — 3278/3278. UI scan/contract/budget выполнены. Повторный P10-сбой воспроизведён в профиле и устранён последовательным ожиданием тех же пользовательских событий в тесте без изменения бизнес-assert.
- Node.js и доступная portable-копия не найдены; `run --profile persons --dotnet` остановлен на Node, .NET-проверки выполнены отдельно. Браузер, приложения, IIS и рабочая БД не запускались.
- Остатки: видимый внутренний `_sortState` статического ClayGrid нельзя восстановить через публичный API без нового чтения; общий компонент не менялся. Уже начатая запись PersonPageSize защищена поколением/CLID, но управляемая задержка синхронного fake ExecuteNonQuery не реализована и этот участок остаётся без формального async proof. Реальный Tab, межоконная доставка и SQL Server не проверялись.
- Внешний `Persons-Search-evidence-v2.zip` содержит baseline/final, pre/post TRX, 13 proof, журналы и контрольные суммы. Cookie-протокол, сохранение дополнительных фильтров, G1, общие Controls/DALC/CSS/JS, схема и процедуры не изменялись.


## Persons/Search R3 — порядок после отмены, размер страницы и адресат 22.12.2026

- В `Home.razor` восстанавливаются принятые одна или две сортировки при первом запросе нового экземпляра ClayGrid после отмены; явная сортировка ASC → DESC → снятие сохраняет стандартное поведение. Подтверждённые записи PersonPageSize отслеживаются отдельно от желаемого значения: при завершившейся записи 20 и возврате к 30 выполняется компенсирующая запись 30, промежуточные устаревшие значения вытесняются.
- Добавлены четыре комбинации MVC/Legacy с новым явным выбором после смены входа, включая совпадающий ID при другом объекте и фильтре. Старый отложенный выбор молчит; новый возврат вызывается один раз с нормализованным callback URL, control, callbackKey, multiple=false и правильным value/label либо ID + U+001F + label. Рабочий код возврата дополнительно не потребовался.
- SHA: Entities `6066ad4` без изменений, Persons `c7b0da7`, Controls.Tests `d494154`; существующие Draft PR #40, #2, #81 обновлены. В #144 выполнен обычный merge актуального main, включая UI 1.1 и G1/G1-R1; объединённый Controls.Tests содержит обе истории, Controls и Stores сохранены из main суперпроекта. История R1/R2 сохранена.
- Исходный R3: 3 Failed/5 Passed; итоговый расширенный R3: 9/9 дважды, R2: 17/17. Три `check.py proof` Failed→Passed успешны. Остальные исходные Passed сохранены; новые критерии для нового поведения не требовали искусственного падения.
- Профиль Persons: 134/134; shared + persons: 14/14; P10: 11/11; G1: 131/131; обе ветви группировки: 2/2; Stores: 27/27; DataLoader и Users: по 1/1; Persons 8/5: 2/2. Полный набор без Browser: 3447/3447 при повторе. Первый полный прогон дал один внепрофильный сбой `NetFormTests.ExpiredReturnDateDoesNotBlockNormalSave`, изолированный и полный повторы прошли без изменения NetForm.
- Release `Clayzor.sln`: 0 ошибок, 88 предупреждений. UI scan: 0 ERROR и прежний REVIEW UI04; contract: 114/114; budget: 8 расчётных состояний. Node.js и проверенные локальные среды не найдены, `run --profile persons --dotnet` остановлен на Node с кодом 2; .NET-проверки выполнены отдельно.
- Сопоставление исторических TRX 3266→3278: добавлены ровно 17 R2-случаев и отсутствуют пять `NaturalPersonRulesTests`; чистая разница +12. Оба прогона Release/net10.0 без пропусков, полные имена и кратность сохранены во внешнем сравнении.
- Остатки: видимые стрелки нового экземпляра статического ClayGrid после отмены не восстанавливаются через доступный публичный API без нового чтения; порядок последующих страниц исправлен. Реальные браузерный фокус/геометрия, Tab, межоконная доставка и SQL Server не проверялись. Node `.mjs` остаются непроверенными.
- Браузер, приложения, IIS и рабочая БД не запускались. Рабочий код ClayGrid/ClayTree/DALC/общие CSS и JS, схема БД и процедуры не менялись. Cookie-протокол и сохранение дополнительных фильтров не реализовывались; пагинация исправлена централизованным G1 и только интегрирована. Внешний архив доказательств — `Persons-Search-evidence-v3.zip`.


## Persons/Search R4 — восстановление страницы и завершающие проверки 23.12.2026

- `PersonSearchSession` использует `TotalCount` первого ответа: нулевой результат принимает пустую страницу 1, а исчезнувшая положительная страница вызывает ровно одно чтение последней существующей страницы с прежним запросом, размером, сортировками, токеном и поколением. Повторное положительное количество с пустым диапазоном не считается успехом, третьего чтения нет, форма предлагает повторить поиск.
- На отрендерованной форме проверены 8→5, 11→10, 11→6, 11→0, допустимое 8→6, повторные 11→10→0 и 11→10→5, навигация и явный выбор с прежним фильтром. Отмена первого/второго ответа, новый поиск, смена CLID, Dispose, поздние строки/ошибка, актуальная SQL-ошибка и повтор сохраняют поколение и общий баннер.
- R4-02 использует независимый набор 95 ID с повторяющимися ИНН/псевдонимами и ответы по фактическому ORDER BY/границам. Полный проход 1–4 и назад, отмена поиска/сортировки/размера/страницы/фильтра/сброса и двухколоночный порядок не дают пропусков или дублей. Исходная R3-фикстура ИНН исправлена по направлению. Видимые стрелки после пересоздания грида остаются ограничением публичного API.
- R4-03 подтверждает раздельные CLID 20/21, повторный вход, Dispose, позднюю/актуальную ошибку и 30→20→10 с изменяемым хранилищем и журналом начатых/завершённых команд. Начавшаяся запись завершается только в исходном CLID; актуальная ошибка даёт одно предупреждение и допускает следующее сохранение. Поздняя ошибка старого входа не меняет новый Snackbar или общий баннер.
- R4-04 изолированно меняет callbackKey, callbackUrl, CLID и control при неизменных остальных полях, фильтре и ID. Старый выбор молчит, новый возвращает ровно один результат с точными аргументами MVC/Legacy. Прежние четыре комбинации R3 сохранены.
- Исходный финальный R4-набор на R3: 12 Failed/20 Passed; R4: 32/32 дважды. Двенадцать `check.py proof` Failed→Passed успешны. R2+R3: 26/26 на обеих версиях. Два старых модельных теста получили согласованный с запрошенной страницей TotalCount без изменения бизнес-assert.
- Профиль Persons: 166/166; shared + persons: 14/14; P10: 11/11; G1: 131/131; группировка: 2/2; Stores: 27/27; DataLoader/Users: по 1/1; Persons 8/5: 2/2. Полный набор без Browser: 3479/3479; сравнение с R3 — ровно +32, удалений нет. Release `Clayzor.sln`: 0 ошибок, 88 предупреждений.
- UI scan: 0 ERROR; UI24 разобран исполнением 5/8, сокращений и задержанного размера, UI04 остаётся браузерной проверкой. Contract: 114/114; budget: 8 состояний. Node.js и локальные среды не найдены, run остановлен с кодом 2; .NET-проверки выполнены отдельно.
- SHA: Persons `a13b182`, Controls.Tests `ccf8382`; Entities `6066ad4` без изменений. В #144 обновлены только gitlink Persons/Tests и эта запись R4, прежняя история и остальные gitlink сохранены. Браузер, приложения, Launcher, IIS и рабочая БД не запускались. Внешний архив — `Persons-Search-evidence-v4.zip`.


## Persons/Search R5 — восстановление состояния грида и публикация 23.12.2026

- Draft PR: Entities #40 https://github.com/Postnn/Clayzor.Lib.Entities/pull/40 (`6066ad4`, исходники и SQL не менялись), Persons #2 https://github.com/Postnn/Kesco.App.Web.Persons/pull/2 (`daca27e`), Controls.Tests #81 https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/81 (`1d5a31f`), суперпроект #144 https://github.com/Postnn/Clayzor/pull/144. Общая ветка `fix/persons-search-review-20261222`; все PR остаются Open/Draft, auto-merge отключён.
- После SQL-ошибки смены размера и после отклонённой во время возврата команды Persons восстанавливает принятое состояние статического ClayGrid. Enter и обработчик поиска не запускают вторую операцию при Loading. При RecoveryFailed остаётся одно понятное сообщение о повторе без ложной ссылки на SQL-ошибку. Общий ClayGrid, Controls, DALC, Entities, SQL и общие CSS/JS не менялись.
- Тесты различают прежние и восстановленные ID 101–110, проверяют PersonId и точный JS-возврат. Второй ключ сортировки меняет независимый эталон; одинаковые ИНН/псевдоним ID 66/67 расположены на границе позиций 30/31. R3 использует ИНН фиксированной текстовой ширины.
- Локальные проверки v5: исходно 5 Failed/30 Passed, после 35/35; пять `check.py proof` Failed→Passed. R5 4/4 дважды; R2–R5 62/62; профиль Persons 170/170; shared + persons 14/14; P10 11/11; G1 131/131; группировка 2/2; Stores 27/27; Persons 8/5 2/2; DataLoader/Users по 1/1. Полный набор без Browser 3483/3483 (+4 к R4, удалений нет). Release `Clayzor.sln` — 0 ошибок.
- UI scan — 0 ERROR; UI24 разобран сценариями, UI04 остаётся браузерной проверкой; contract 114/114; budget повторён. Node.js недоступен, `.mjs` не выполнялись. Видимые стрелки после пересоздания грида, браузерный фокус/Tab/геометрия, SQL Server и фактическая межоконная доставка остаются открытыми.
- Локальные проверенные SHA-256 и все пять Git blob ID совпали с заданием публикации и доказательствами v5. В #144 обновлены только gitlink Persons `daca27eb6a5fcf7c4ed72b613fd58917b310b92d` и Controls.Tests `1d5a31f702c84776bfef79d9b47e1705cde0c53d`; Entities `6066ad4bdb4e700160b597eb3ee7329c546f1acc` и остальные указатели сохранены. История R1–R4 сохранена.
- Браузер, приложения, IIS и рабочая БД не запускались. Merge в main, снятие Draft и публикация приложений не выполнялись. Результаты независимой проверки чистого опубликованного клона добавляются в описания PR и отдельный отчёт.


## Режим «Сдать ночь» — публикация 24.12.2026 10:54 RTZ

- Сдан подготовленный состав Persons P22/P13, P31/P32 и P24. P25 не начинался; после проверок продуктовые правки не добавлялись. Схема БД, ClayGrid/ClayTree и публикация приложений не менялись.
- Проверка исходников `verify_sources.py`: checked=20, mismatches=0. `dotnet build Clayzor.sln -c Release --nologo --no-restore -v:minimal` — 0 ошибок. Общий набор без Browser — **3651 passed, 0 failed, 0 skipped**. UI Persons с Node 26.15.1, contract **114/114**, профиль **46/46** — успешно на том же составе.
- Entities: base `6450b2469e3cab007810025a5d2fd8e8e13afcdc`, head `e7986363a6e36e8de43973f5248f8adca4e9c854`, ветка `kimi`; compare: https://github.com/Postnn/Clayzor.Lib.Entities/compare/6450b2469e3cab007810025a5d2fd8e8e13afcdc...e7986363a6e36e8de43973f5248f8adca4e9c854. Удалённая ветка проверена после push.
- Persons: base `366b7b8a7d09b4c6e7f2a0e8e40245ab3c0c7556`, head `0dae360424686ac9a44b7da2d76cd878ebf35cbd`, ветка `kimi`; compare: https://github.com/Postnn/Kesco.App.Web.Persons/compare/366b7b8a7d09b4c6e7f2a0e8e40245ab3c0c7556...0dae360424686ac9a44b7da2d76cd878ebf35cbd. Удалённая ветка проверена после push.
- Controls.Tests: base `27d81a3bd1f2bb81bf8026362277177ea3576d50`, head `fb9ae062199e2d1bea46524292728c8a0e65c608`, ветка `kimi`; compare: https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/27d81a3bd1f2bb81bf8026362277177ea3576d50...fb9ae062199e2d1bea46524292728c8a0e65c608. Удалённая ветка проверена после push.
- Entities: `DatabaseEnums.cs` — enum `ОргПравФормы.Индивидуальный_предприниматель`; `SQLQueries.cs` — `SELECT_NaturalPerson`, `SELECT_NaturalCard`, `SELECT_NaturalCurrentForm`, `SELECT_NaturalResponsibleIds`, `SELECT_NaturalTypeIds`, `EXISTS_NaturalNickname`; `Persons/PersonCardPeriodData.cs`, `Persons/NaturalPersonData.cs`, `Persons/NaturalPersonRules.cs`.
- Persons: `Components/Pages/Card.razor`, `Home.razor`, `Natural.razor`, `PersonDossierSections.razor`; `Services/NaturalPersonRequest.cs`, `NaturalTranslitSession.cs`, `PersonDialogResult.cs`; `Program.cs` — регистрация `PersonTypeSelectionSession`; `Services/PersonDossierLink.cs` — `KnownLocalRoutes` пополнен Card/Natural. В Controls.Tests добавлены/изменены шесть профильных файлов: `NaturalPersonFormTests.cs`, `NaturalPersonRulesTests.cs`, `PersonCardPeriodTests.cs`, `PersonDossierP13Tests.cs`, `PersonLinkedSectionsTests.cs`, `PersonSearchFormTests.cs`.
- Статусы: P22 — IMPLEMENTED до реальных SQL/оконных проверок; P31 — PASS на компонентном пути; P24-A — PASS, P24-B/C — IMPLEMENTED; P28-B — IMPLEMENTED, реальные RETURN/commit не проверялись. Существующий UI02 в P30 `ConfirmActualAsync` (`ShowAsync`) не относится к сдаче и не исправлялся. Аудит содержит 8 прежних REVIEW Interfaces без автоматических правок.
- Открытые проверки: реальные SQL, браузерные окна/ACK/фокус/геометрия. Доказательства и TRX: `C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Kimi\result-20261224-104245`; общий TRX — `all-nonbrowser\all-nonbrowser-publish.trx`.
- Суперпроект: базовый SHA `34c25c884fb175d81a515a9455ed702a3b77983c`; отдельный коммит содержит только gitlink Entities/Persons/Controls.Tests и эту запись. Итоговый SHA и compare-ссылка фиксируются в финальном отчёте после проверки удалённой ветки; собственный SHA в эту запись не вписывается.
- Следующее действие: независимое ревью опубликованного состава. P25 и развёртывание приложений не начинать.


## Issue 147 · K1–K11 — исправления и публикация 24.12.2026 13:18 RTZ

- Исходный состав: Clayzor `e85d24460aba62a1aadeec7e154cee4d61b25eea`, Entities `e7986363a6e36e8de43973f5248f8adca4e9c854`, Persons `0dae360424686ac9a44b7da2d76cd878ebf35cbd`, Controls.Tests `fb9ae062199e2d1bea46524292728c8a0e65c608`. P25 и R6 не начинались; Controls, ClayGrid/ClayTree, Inventory, Stores, схема БД, браузеры, IIS и Launcher не изменялись.
- До исправления: Entities **17 Failed / 9 Passed**, Natural форма **7 Failed / 5 Passed**, отдельный K9 **1 Failed**. Итоговый focused-набор — **50/50 PASS**. Для всех **24 уникальных отказов** `check.py proof` подтвердил Failed→Passed с теми же именами. TRX и доказательства: `C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Kimi\issue147`.
- K1 — PASS: внутренние Search и Card→Natural передают `returnFormat=items`; внешний Clay без items получает скалярный ID, с items — один объект с label/sectionId. Проверены BasePath, MVC/Legacy DeliveryError до SQL, Browse, отказ и повтор. Штатный JS в Node подтверждает скаляр/items.
- K2 — PASS на компонентном пути: `personID/from/to` сериализуются явно через Web-контракт и читаются без учёта регистра; обязательные ключи, null, ошибки ID/дат проверены. ACK Card завершается до закрытия Natural; чужой ID, второй requestId, повтор и отказ открытия не создают второе окно или повторное чтение.
- K3 — PASS: включительные даты формы проверяются до `ForSave`; 29.02, один день, открытые края, 03–04.04→[03,05), 1980/2050 и 31.12.2049 подтверждены. Общая проверка P28 не ослаблена, связи не менялись.
- K4 — PASS на фикстуре: `SELECT_NaturalPerson` ограничен `ТипЛица=2`; перед InsUpd повторно проверяются вид, уровень, проект и `Проверено`. ЮЛ, неразрешённая смена проекта и устаревшая проверенность не вызывают InsUpd. Досье не выбирает Natural для ЮЛ.
- K5 — PASS: `id=0` допустим только у реквизитов с владельцем и `act=1`; конфликты и `act=1` без владельца отклонены, `employerId=0` сохранён как отсутствие. Действия 1/3 закрыты до P25, форма версии открывается только для просмотра; запись остаётся 0/2.
- K6 — PASS на реальных контролах bUnit: Razor-привязки используют значения карточки, а не литералы. Ввод и повторный рендер, text с хвостом, ИНН `001`, примечание, ИП 91, варианты и ручная латиница проверены.
- K7 — PASS на изолированном транспорте: `PersonSaveUnknownOutcomeException` различает Commit/Rollback и сохраняет исходную ошибку. При неизвестном исходе повтор запрещён; при потере ACK повторяется только доставка снимка. Поля, назначения и работодатель взяты из первой отправки; существующий дубль возвращает неизменные ID/label/sectionId. Enter+ОК, Types/Responsible/EmployerLink/SaveIssue покрыты профилем.
- K8 — IMPLEMENTED: SQL свободного периода использует пересечения `От<@До AND До>@От` и `ORDER BY От,До DESC`. Пошаговая модель исключает ложный промежуток внутри вложенного занятого интервала и проверяет совпадающие, соседние, раздельные, ранние/поздние и средние диапазоны. SQL Server не запускался; актуальность записи версии остаётся за границей P25.
- K9 — PASS: reset/смена входа/закрытие/Dispose инвалидируют выборы и TransLit; поздние ответы не меняют новый набор. Сериализация DbManager не позволяет одновременно удерживать fn_TransLit и reload на том же соединении: фактический вызов завершён до reload, старая сессия после reload отклонена отдельным тестом. Скрытые назначения сохранены.
- K10 — IMPLEMENTED: текущая ОПФ ограничена `От<=CONVERT(date,GETDATE()) AND До>CONVERT(date,GETDATE())`, конкретная карточка по id читается отдельно. Полученное значение записывается в `Card.КодОргПравФормы`; прошлая/текущая/будущая версии и точная граница закреплены SQL-контрактом и фикстурой, без реального SQL Server.
- K11 — PASS: `ДатаРождения` подтверждена в legacy `NaturalController.Save` и добавлена только в `PersonFields` физлица. Создание, действие 2, очистка NULL и повторное чтение сохраняют день без смещения; параметры юрлица не менялись.
- P22-A — PASS на модели и bUnit; P22-B/C — PASS на компонентном пути и ru/et. Общий P22 остаётся IMPLEMENTED до реального SQL и окон. P13 — PASS на компонентном пути. P24-A — PASS; P24-B/C — PASS на изолированном транспорте и bUnit, внешние окна/ACK остаются открытыми. JS03–05 — PASS на правилах и модели.
- P28-A/C — PASS; P28-B — IMPLEMENTED, реальные RETURN/commit не проверялись и статус не повышался. P31-A/B/C — PASS: 11/12, перекрёстные ID 7/8, одинаковые подписи, отзыв прав, отмена и старый ответ; неподтверждённые контакты не читаются. Регрессии P12/P21, P32 и Search R2–R5 — **215/215 PASS**.
- Общие символы: `SQLQueries.SELECT_PersonAccessSnapshot` получил `PersonType` и `BusinessProjectId`; `SELECT_PersonCardFreePeriod` исправлен поиск пересечений; `SELECT_NaturalPerson` получил фильтр вида; `SELECT_NaturalCurrentForm` ограничен текущей датой. В `PersonCardSaveData` изменены `PersonFields`, `RunAsync`, `SaveInTransactionAsync`, добавлены `CanCreate`, `HasWriteAccessAsync` и поля `AccessRow`. В `PersonCompositeSaveData.SaveAsync` отделены ошибки Commit/Rollback. В `NaturalPersonRules` добавлена `ValidEditor`; `NaturalPersonData.ReadAsync` возвращает открытые даты нового редактора. Добавлен `PersonSaveUnknownOutcomeException` с `Stage` и `RollbackException`.
- Persons: `PersonDialogResult.PeriodValue/PeriodJson/ParsePeriod` задают wire-контракт, `PersonChoice.SectionId` проверяется получателем. `NaturalPersonRequest.Parse` разграничивает P24/P25. В `Natural.razor` изменены привязки, `LoadAsync`, `SaveAsync/SaveCoreAsync`, снимок CompositeRequest, возврат и инвалидация поколений. В `PersonDossierSections` добавлены `ApplyCardPeriodAsync`, `ApplyNaturalChangeAsync`, `ApplyEditResultAsync` и защита одной цепочки Natural.
- Проверки: Release `Clayzor.sln` — **0 ошибок**, 88 существующих предупреждений; общий набор без Browser — **3691/3691 PASS**. UI 1.2: contract **114/114**, Node **54/54**, .NET-профиль **14/14**. Scan Entities/Tests — 0 ERROR; Persons сохраняет прежний ERROR UI02 в P30 `ConfirmActualAsync` (`ShowAsync`) и REVIEW UI04/UI23/UI24/UI26, которые не относятся к этой задаче. Однократный внепрофильный сбой `NetFormTests.ExpiredReturnDateDoesNotBlockNormalSave` изолированно прошёл; полный повтор зелёный, Inventory не менялся.
- Опубликовано: Entities `e7986363a6e36e8de43973f5248f8adca4e9c854` → `4d7a9869bd59c7b6896c9d6a3cce56867d029ae6` ([compare](https://github.com/Postnn/Clayzor.Lib.Entities/compare/e7986363a6e36e8de43973f5248f8adca4e9c854...4d7a9869bd59c7b6896c9d6a3cce56867d029ae6)); Persons `0dae360424686ac9a44b7da2d76cd878ebf35cbd` → `34eb829346e968f7981d596f5dfaa9adcbe11791` ([compare](https://github.com/Postnn/Kesco.App.Web.Persons/compare/0dae360424686ac9a44b7da2d76cd878ebf35cbd...34eb829346e968f7981d596f5dfaa9adcbe11791)); Controls.Tests `fb9ae062199e2d1bea46524292728c8a0e65c608` → `5de91926e43bd8f8fc4bb972a05c95f8d4325294` ([compare](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/fb9ae062199e2d1bea46524292728c8a0e65c608...5de91926e43bd8f8fc4bb972a05c95f8d4325294)). Удалённые SHA `kimi` подтверждены.
- Незакрытые проверки: реальные SQL Server и поведение процедур, RETURN/commit, окна браузера, фактические ACK/фокус/геометрия. Локальный остаток на момент записи: только gitlink трёх модулей и это дополнение в Clayzor; посторонних файлов нет. Следующее действие — повторное независимое ревью issue #147; задачу не закрывать, P25 и R6 не начинать.


## Issue 147 R2 · критичные исправления и подготовка P25 — 24.12.2026

- Применены #153 и уточнения #147 R2 от 24.12.2026. База: Clayzor `e0ee6d25a5c0b628b43c266e71d42e751f3f224f`, Entities `4d7a9869bd59c7b6896c9d6a3cce56867d029ae6`, Persons `34eb829346e968f7981d596f5dfaa9adcbe11791`, Controls.Tests `5de91926e43bd8f8fc4bb972a05c95f8d4325294`. P25, действия 1/3, R6 и merge не начинались.
- R2.1: PersonDialogEntry статически отклоняет неверный callback до InsUpd; сохранены Browse, Clay ID/items, MVC/legacy, относительный URL, BasePath, callbackKey из URL и доверенный origin.
- R2.2/R2.3: Card сохраняет период после асинхронной отмены Natural и открывает следующее окно только по явному повтору. Обычная правка Natural принимает один результат с ID владельца; старый двухаргументный ApplyChangeAsync сохранён для остальных потребителей.
- R2.4: фактические ClayConfirmedDateInput блокируют сохранение ошибочного ручного ввода. Card не отправляет SQL до 1980, после 2050 и при обратном диапазоне; 01.01.1980 и открытое 01.01.2050 остаются допустимыми.
- R2.5/K4/K5: снятие ОПФ очищает скрытые ОКОНХ/ОКВЭД/КПП/КодЖД, не затрагивая ИНН/ОКПО. Уровень 1 получает inert-просмотр и запрет команды; серверная проверка AccessLevel/вида/проекта/Проверено сохранена.
- R2.6/R2.8: Natural и Link имеют одну активную доставку. Потеря ACK/false/JSException повторяет только исходный снимок без повторной транзакции; ResetAndStay очищает сохранённый ID. Проверены создание, изменение, удаление и настоящий конфликт связи.
- R2.7: оба API выполняют не более одного rollback; Issues/Denied, ошибка операции и Commit сохраняют стадию, исходную причину и ошибку отката через PersonSaveUnknownOutcomeException. Публичные сигнатуры не менялись.
- K9–K11/P31: reload разрешает новый выбор и отклоняет поздний ответ; повреждённый ответ отклонён, явное очищение принято, скрытые ID типов сохранены. Выбранная ОПФ не подменяется текущей, точное До и отсутствие ОПФ проверены. Действия 0/2, NULL и контроль юрлица сверены по фактическому ParameterLog. При одновременных определениях 11/12 строки распределяются по TabId без дублей, ответ прежнего окна после нового открытия получает Stale. P30 ConfirmActualAsync переведён на ShowExAsync с DragMode.Simple по UI 1.2.
- Исходные 13 отказов R2 подтверждены check.py proof Failed → Passed на итоговом TRX. Адресный расширенный набор 73/73, границы 4/4, Persons-регрессии 460/460. Полный итоговый набор без Browser — 3727/3727, Release Clayzor.sln — 0 ошибок, 82 существующих предупреждения. UI: scan трёх модулей — 0 ERROR, два REVIEW UI23; contract 114/114; run persons --dotnet — 14/14 и все 14 JS-файлов успешно. TRX: `C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Kimi\issue147\issue147-r2-final-all-nonbrowser.trx`.
- Опубликовано: Entities `c48db6e0e52387401d1221bab28b5338fbd9d680`, Persons `e5ef68b6ac59bce82830bed6dd2d4eec20352ebb`, Controls.Tests `0fa834e542667adf7789879e3bb06fd1c22f3d8b`, ветки `kimi` отправлены и проверяются по удалённым SHA перед gitlink.
- Очередь некритичных улучшений: браузерная пара Enter+ОК и фактическое ожидание >15 с, реальная двухоконная доставка ACK, фокус/геометрия, более детальная фикстура для REVIEW UI23. Это не заменяет уже выполненные bUnit/Node-проверки повторной записи и поздних ответов.
- P25 preparation: P22 CheckAsync/ApplyPeriod и границы доступны на изолированном транспорте; реальный SQL остаётся BLOCKED. P23 DuplicatePolicy и привязка согласия к снимку доступны, согласие после смены версии/владельца/данных неприменимо. P24 NaturalPersonData.ReadAsync читает выбранную версию и её ОПФ, Natural оставляет запись только 0/2; различие первичной загрузки и явной смены ОПФ закреплено. P28 UpdatePersonFirst задаёт одну транзакцию 2→1/3, отказ и rollback не допускают слепого повтора; P28-B остаётся IMPLEMENTED до реальных RETURN/commit и отказа второго действия.
- Вывод: P25 можно начинать на изолированном транспорте после отдельного поручения: две версии с разной ОПФ, первичная загрузка без очистки, атомарность 2→1/3 и запрет удаления последней карточки. Реальные права, SQL, окна и ACK возвращаются на интеграционную приёмку. Локальный остаток до коммита суперпроекта — только три gitlink и это дополнение handoff.


## Issue 147 R2 · адресное ревью 8032525939 — 24.12.2026

- База продолжения: Clayzor `72b52c17ede7ac05fdb2010c3afa94da4a93ad02`, Entities `c48db6e0e52387401d1221bab28b5338fbd9d680`, Persons `e5ef68b6ac59bce82830bed6dd2d4eec20352ebb`, Controls.Tests `0fa834e542667adf7789879e3bb06fd1c22f3d8b`. Изменены только названные ревью остатки; P25, действия 1/3, R6 и merge не начинались.
- R2.2: завершённый отменой Natural A сохраняет период только для явного повтора той же операции. Новый Card B использует собственный период и владельца; незавершённое старое окно по-прежнему запрещает второе. Проверены A→A, A→B, открытые границы, поздний ответ A и смена PersonId.
- R2.1: PersonDialogEntry проверяет эффективные callbackKey/control, включая query callbackUrl. Natural и Link останавливают непригодный канал до InsUpd/InsUpdDel. Рабочие legacy получают control из callbackUrl; Browse, Clay, MVC и разрешённые вызовы без ключа сохранены. Старые Search-фикстуры получили валидный effective control без изменения смысла проверок адресата.
- Link: Save/Delete выполняют не более одного rollback. Commit+Rollback формирует PersonSaveUnknownOutcomeException с обеими причинами; форма показывает неизвестный исход и блокирует повторную бизнес-команду. Потеря ACK по-прежнему повторяет только доставку подтверждённого результата.
- Исходные сбои: смена периода — 1 Failed, канал/Link — 7 Failed / 1 Passed. На итоговом TRX шесть уникальных случаев формально подтверждены check.py proof Failed → Passed; две theory-строки R21CallbackKeyRequiresEffectiveControl также перешли Failed → Passed, но объединены TRX под одинаковыми сокращёнными именами и поэтому отдельно не проверяются proof без неоднозначности.
- Проверки: адресный набор 15/15, Search callback 10/10, Persons-регрессии 466/466, общий набор без Browser 3737/3737. Release Clayzor.sln — 0 ошибок, 88 существующих предупреждений. UI run persons --dotnet — 14/14, contract 114/114, Node успешно; scan трёх модулей — 0 ERROR, один REVIEW UI23. Итоговый TRX: `C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Kimi\issue147\issue147-r2-followup-all-nonbrowser.trx`.
- Опубликовано и сверено с удалёнными `kimi`: Entities `8a997d5576f286353fb8181b550dbee010709b0f`, Persons `4f12528386adb5d90f22e1c31adf6f3cefe6bc59`, Controls.Tests `330002ed3878c2242683eaca10dc5085e2ae24c1`.
- Очередь остаётся прежней: реальные SQL RETURN/commit, права, браузерные окна/ACK/фокус и ожидание >15 с; P28-B — IMPLEMENTED. P25 по-прежнему подготовлен только для изолированного транспорта и не начат. Локальный остаток до коммита суперпроекта — три gitlink и это дополнение handoff.


## Issue 147 R2 · последние случаи 8034239617 — 24.12.2026

- База: Clayzor `643b682de497990d77d2412849e3b150f8d08430`, Entities `8a997d5576f286353fb8181b550dbee010709b0f`, Persons `4f12528386adb5d90f22e1c31adf6f3cefe6bc59`, Controls.Tests `330002ed3878c2242683eaca10dc5085e2ae24c1`. Изменены только Persons и тесты; P25, действия 1/3, R6, merge и синхронизация не начинались.
- R2.1: присутствующий пустой callbackKey внутри callbackUrl отклоняется до записи, если нет непустого внешнего ключа. Natural, Link и Search не выполняют изменения и не сообщают ложный успех. URL без параметра ключа и внешний ключ с control сохранены.
- R2.2: после Rejected в той же Card revision 2 использует фактически подтверждённый новый период вместо pending.Choice прежней попытки. Проверены A→B, повтор A, открытые границы и ранний Rejected; прежний Card остаётся доступным для отмены/следующей ревизии.
- Baseline журнал: `C:\Users\devadmin\.kimi-code\sessions\wd_clayzor_60129609d22f\session_580dc68a-b762-450a-b87c-aafde18aa85c\agents\main\tasks\bash-fgor60kc\output.log` — пустой ключ и три варианта Rejected Failed; Link Delete остановлен на исходном ожидании диалога. После: адресные 16/16. Диагностический ожидание Card перенесено после CancelAsync, продуктовый контракт Rejected сохранён.
- Итоговый цикл: Persons 473/473, общий набор без Browser 3745/3745, Release — 0 ошибок, 88 существующих предупреждений. UI run persons --dotnet — 14/14, contract 114/114, Node успешно, scan Persons/Tests — 0 ERROR/REVIEW. Итоговый TRX: `C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Kimi\issue147\issue147-r2-last-all-nonbrowser.trx`.
- Опубликовано и сверено с удалёнными `kimi`: Persons `eb9f1f0727fb7e896ca20fba43ffb4723c672ff8`, Controls.Tests `11d0e4bbc69ba1b967ef72119d3dc4757d4e99ad`. Entities остаётся `8a997d5576f286353fb8181b550dbee010709b0f` без новых изменений.
- Готовность: P22–P28 допускают P25 на изолированном транспорте после отдельного поручения; новый выбор периода и непригодный канал больше не блокируют подготовку. Первая интеграция возможна после адресного ревью опубликованного состава и решения владельца. Реальные SQL RETURN/commit, права, окна, ACK и фокус остаются BLOCKED до интеграционной приёмки; P28-B — IMPLEMENTED. Локальный остаток до коммита суперпроекта — два gitlink и это дополнение handoff.

## GOAL #159 · P25–P45 сдано для независимого ревью

- Общая база суперпроекта: `b116f93697112774308dedf919256c2f7cfcaf37`; рабочая ветка везде `kimi`.
- Все 10 этапов имеют код и изолированные проверки: P25, P27, P26, P29, P33, P35, P34, P36, P37, P45. P38, R6 и этап 11 не начинались.
- Entities: `721aa6a0ce210338ee7a925046ab0bf520a39e56` (base `ad059ad29d2f5a8faf396387f00a1b91cb39a1d9`). Persons: `e74a94a89d20272fbca89dce82bb2801af21aba5` (base `eb9f1f0727fb7e896ca20fba43ffb4723c672ff8`). Users: `6d20d3f8fc8cee3c0fc2f51114be5395f31eee14` (base `55b593a`). DBSelect: `f9d6278f1d36b01812c70e1b25de3a1ecad2c8ad` (base `f28f3572f3dd747e71631bd38ffa19b8f5f3b15b`). Controls.Tests: `de8c09396fc9b461e7d16b35df7f80a80010aeb3` (base `53584ca3342098a5c705cc95ba095d74da0e14b6`). Controls оставлен на закреплённом `22943d742933bf1a1db97f10000213dfd62457fd`.
- P25: собственная ОПФ версии, очистка 92–94 только при явной смене, одна транзакция 2→1/3, защищённое удаление. P27/P26: вложенные реквизиты без SQL и Juridical с банковским режимом. P29: Verified через действие 2 с уровнем 4 и исходным состоянием. P33: раздельные DBSelect связи/контакта. P35/P34: телефон и CRUD контакта с владельцем. P36/P37: прямые переходы Persons ↔ Users и существующий EmployeeWorkplace. P45: два read-only направления истории, физическое удаление убрано из UI UserFilling, завершение не активировано.
- Финальный `dotnet build Clayzor.sln -c Release --no-restore`: 0 ошибок, 260 предупреждений. Полный `dotnet test ... -c Release --no-build --no-restore`: 4063 passed, 0 failed, 2 skipped из 4065. TRX: `/tmp/clayzor-goal-full.trx`.
- UI 1.2: scan изменённых Entities/Persons/Users/DBSelect — errors=0; Persons contract 114 и Users contract 20 — differences=0; Node 14 файлов/54 checks — pass; Persons .NET 14 и Users .NET 9 — pass. REVIEW UI07 у read-only MudTextField и UI23 у ClayEntityForm — эвристики без доказанного дефекта. Фактическая геометрия/фокус/ACK не проверялись.
- Реестры `Progress.csv` и `Checks.csv`: 29 новых строк IMPLEMENTED; `check.py audit` — 0 review flags. Внешние проверки реальной БД, реальных Windows-прав, IIS и браузерных окон — BLOCKED по границам задания, фикстуры не выдаются за внешнюю приёмку. P28-B остаётся IMPLEMENTED.
- Реальные БД, записи, службы, Launcher, IIS, merge и публикация в GitHub Pages не выполнялись. Git push разрешён заданием и выполнен только в `kimi` перечисленных модулей; затем gitlink и этот handoff фиксируются в суперпроекте.
- Следующее действие: независимое ревью #159. Локальный остаток после коммитов модулей — только gitlink и handoff суперпроекта до его commit/push.

## GOAL #159 R2 · PE-010–PE-028 исправлены для повторной приёмки

- Исходный состав: Clayzor `dd7d6082bb96eecc07f566b9ae3993a2bf397f04`, Entities `721aa6a0ce210338ee7a925046ab0bf520a39e56`, Persons `e74a94a89d20272fbca89dce82bb2801af21aba5`, Users `6d20d3f8fc8cee3c0fc2f51114be5395f31eee14`, DBSelect `f9d6278f1d36b01812c70e1b25de3a1ecad2c8ad`, Tests `de8c09396fc9b461e7d16b35df7f80a80010aeb3`.
- Все 19 блокеров получили исправления и адресные проверки. Сохранены первые воспроизведения: SQL исторической записи по умолчанию, неверный callback до DELETE, литерал `_card.КраткоеНазваниеРус`, ID 7 вместо 11, прежнее примечание при Verified, ошибки прав и направлений. Подробности до/после добавлены в Progress.csv и Checks.csv.
- Опубликованы и проверены удалённые SHA: Entities `981af823048c7ab393ab1771c26e46871bd33fe7`, Persons `50bfb35eb17984456433e564039a092668d0e917`, Users `4573bb8e53fc4c3a4d619631be40c4364cc8923e`, DBSelect `0be09df9fe1bed96d904874b2024dbf6841a357e`, Controls.Tests `dc7b81c0707f836f995316ad532d3ec91083cd47`.
- Главные изменения: историческая запись Natural отключена по умолчанию на всех серверных API; каналы/ID/повтор доставки разведены; строковые поля стали выражениями; Requisites и Juridical защищены поколениями; Verified читает актуальные поля под UPDLOCK/HOLDLOCK; XML SQL исправлен для TSql100; Contact получил владельца/направление/версию; Users получил нормализацию /user и роли рабочего места; направления замещений исправлены в DOM.
- Финальный Release: 0 ошибок, 85 предупреждений. Полный набор: 4080 passed, 0 failed, 2 skipped из 4082. TRX `/tmp/clayzor-r2-full.trx`. Семь полных текстов SQL приняты Microsoft ScriptDom TSql100 без сервера.
- UI 1.2: изменённые модули scan errors=0; Persons 14 .NET, Users 9 .NET, Stores 15 .NET — pass; Node 54 — pass. Старый тест UsersSearch получил только ожидаемые ClickAsync и повторный поиск элементов после перерисовки, assertions не изменены.
- `check.py audit`: 0 review flags. Внешние реальные SQL/права/профили, IIS, браузерные окна, фокус и ACK остаются BLOCKED. P28-B остаётся IMPLEMENTED. P38, R6, merge, развёртывание и запуск приложений не выполнялись.
- Следующее действие: отметить PE-010–PE-028 FIXED в #157, опубликовать единый отчёт #159 R2 и остановиться для независимой проверки. После модульных commit локальный остаток — только gitlink и этот handoff суперпроекта до его commit/push.


## GOAL #159 R2 · остаток 14 OPEN исправлен и опубликован

- Исходный суперпроект: `201eacc884ec978c1a201a5b39641a4a8932bd9d`, ветка везде `kimi`. Область: только PE-010, PE-013–PE-017, PE-019, PE-022–PE-028. Пять VERIFIED не переоткрывались. P38, R6, merge, синхронизация веток, реальные записи и развёртывание не выполнялись.
- Опубликованы и сверены удалённые SHA: Entities `9e58248ffa96b65da6ad446cf8f77dbebafc436c` ([compare](https://github.com/Postnn/Clayzor.Lib.Entities/compare/981af823048c7ab393ab1771c26e46871bd33fe7...9e58248ffa96b65da6ad446cf8f77dbebafc436c)); Persons `cd73518667b2cffa5cc8680137bcb8eeda565d53` ([compare](https://github.com/Postnn/Kesco.App.Web.Persons/compare/50bfb35eb17984456433e564039a092668d0e917...cd73518667b2cffa5cc8680137bcb8eeda565d53)); Users `d8cae290b7a65821cdcf49d98035a9bb13066889` ([compare](https://github.com/Postnn/Kesco.App.Web.Users/compare/4573bb8e53fc4c3a4d619631be40c4364cc8923e...d8cae290b7a65821cdcf49d98035a9bb13066889)); Controls.Tests `a42ad5d14ecf1cf5de4b479ab6f31d36957388a5` ([compare](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/dc7b81c0707f836f995316ad532d3ec91083cd47...a42ad5d14ecf1cf5de4b479ab6f31d36957388a5)).
- PE-010: историческая запись доступна только через внутренний `PersonHistoricalWriteGate` на явно зарегистрированном изолированном `DbManager`; обычный флаг конфигурации не даёт записи. Положительные прежние сценарии 2→1/3 и откат второго шага сохранены через isolated seam.
- PE-013/014/015/016/017: проверка канала до DML, `requestId`/`sectionId`, поколения загрузок и DELETE, отмена вложенных реквизитов, `OperationTypeId` в `Check`, обязательный ответственный и неизменный набор назначений до/после `Issues`.
- PE-019: первое действие 2 берёт актуальные скрытые поля ФЛ под `UPDLOCK,HOLDLOCK`, включая `NULL`; прежние публичные сигнатуры, positional ctor и `Deconstruct` восстановлены. Отдельный потребитель, скомпилированный с Entities `721aa6a0ce210338ee7a925046ab0bf520a39e56`, запущен с новой DLL: `legacy-api-ok`.
- PE-022/025: контакт связи типа 1 перечитывается в контексте ФЛ и ЮЛ, чужая связь и тип 2 отклоняются; UPDATE уровня 1 сверяет фактического `c.Изменил`, DELETE не изменён. PE-023/024: коды телефона не дублируются, поздние нормализация и предпросмотр не применяются к новому вводу.
- PE-026/028: команды Users зависят от фактических прав; история и примечания закрыты SQL principal и `fn_Подчинённые`, разрешённый переход нового `uid` добавлен, завершение/физическое удаление не активировано. PE-027: первый рендер передаёт `ActorId=4`, полный `UPDATE_WorkplaceState` принят `TSql100Parser`.
- Исходные доказательства: 22 Failed / 1 Passed в адресном стартовом наборе; Juridical/Requisites — 7 Failed / 1 Passed; PE-017 отдельно — исходные два InsUpd. Итоговый адресный набор — 33/33. Формальные `check.py proof` подтверждены для всех 14 ID и обеих отказов P37.
- Регрессии: Entities/Persons 117/117, Natural 29/29, Users 21/21 + старый поиск 12/12. Финальный Release `Clayzor.sln`: 0 ошибок, 82 предупреждения. Полный набор без Browser: 4097/4097. Сравнение с R2 TRX: +33 новых сценария, исключены только 18 Browser-тестов текущим фильтром, небраузерные сценарии не удалены.
- UI 1.2: Persons 14/14, Users 9/9, Node 54/54, контракты 114/114 и 20/20. Scan изменённых файлов: 0 ошибок; прежние REVIEW UI23 у Persons и UI07 у read-only Users разобраны как эвристики без нового дефекта. Реальная геометрия, браузерный фокус/ACK, SQL Server, Windows-профили и IIS не проверялись.
- Доказательства и TRX: `/tmp/clayzor-159-r2-followup` (`baseline-initial.trx`, `juridical-baseline.trx`, `pe017-baseline.trx`, `after-core-final.trx`, `full-nonbrowser-final.trx`, `access-final.trx`, `users-search-details-final.trx`). Первый полный прогон имел один старый сбой `EmployeeDetails_LatePreviousResultKeepsNewLoadingIndicator` из-за неполной фикстуры прав; она дополнена без изменения бизнес-assert, изолированный и полный повторы зелёные.
- Остаток: реальные SQL Server, права Windows/БД, IIS, браузерные окна/ACK/фокус/геометрия остаются BLOCKED. P28-B остаётся IMPLEMENTED. Следующее действие — независимая адресная приёмка только этих 14 ID; первый проход не расширять.


## GOAL #159 R2 · последние шесть OPEN исправлены и опубликованы

- Исходный суперпроект: `b0b15534b29c3488e0f999392815784784c39b7e`, ветка везде `kimi`. Область: только PE-013, PE-014, PE-016, PE-019, PE-022 и PE-028. Остальные 13 VERIFIED не переоткрывались. P38, R6, merge, развёртывание и реальные записи не выполнялись.
- Опубликованы и сверены удалённые SHA: Entities `a00222d9c23aa016fb53ca3ac269318598d2819f` ([compare](https://github.com/Postnn/Clayzor.Lib.Entities/compare/9e58248ffa96b65da6ad446cf8f77dbebafc436c...a00222d9c23aa016fb53ca3ac269318598d2819f)); Persons `2b720dcd2e136126a91e7598f316b81fd8b7102c` ([compare](https://github.com/Postnn/Kesco.App.Web.Persons/compare/cd73518667b2cffa5cc8680137bcb8eeda565d53...2b720dcd2e136126a91e7598f316b81fd8b7102c)); Users `6e4ed66a08966908c683280218ec6a23339bfc0b` ([compare](https://github.com/Postnn/Kesco.App.Web.Users/compare/d8cae290b7a65821cdcf49d98035a9bb13066889...6e4ed66a08966908c683280218ec6a23339bfc0b)); Controls.Tests `142257a4d8617b762818cab6e058a65f83090521` ([compare](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/a42ad5d14ecf1cf5de4b479ab6f31d36957388a5...142257a4d8617b762818cab6e058a65f83090521)). Все 16 проверенных Git blob ID совпали с опубликованными коммитами; рабочие копии модулей чистые.
- PE-013: DocView и локальные реквизиты передают массив одного item только при `returnFormat=items`; прежние скалярные режимы и останов несовместимого канала до DML сохранены. Штатный JS в Node отклоняет строку/объект и применяет оба массива ровно один раз.
- PE-014: Contact/Requisites используют отмену контекста адреса, снимки записей и проверки поколения до DML и после ожидания. Поздний DELETE/чтение A не меняет B; уже отправленный DELETE выполняется один раз с параметрами A; потеря ACK повторяет только доставку. Подтверждение очистки банка A не меняет B.
- PE-016: `@Check` обеих команд 1/3 определяется типом операции: type=0 false→false, type=1 true→true. Подтверждение отдельно разрешает повтор с двумя свежими чтениями доступа; отмена второй команды не создаёт.
- PE-019: первое действие 2 обновляет скрытый проект из того же `UPDLOCK,HOLDLOCK` снимка, что и остальные поля. При 3→4 параметры: действие 2 получает проект 4 и новое примечание, действие 3 — проект 3, карточное примечание и новый адрес; адрес в действии 2 отсутствует. Прежние публичные API и бинарный потребитель `legacy-api-ok` сохранены.
- PE-022: lookup связывает `@OwnerType` со стороной, чтение проверяет фактический тип владельца. Для 7→42 контексты 7/1 и 42/2 согласованы в GetById/Read/INSERT/UPDATE/DELETE; для 42→7 и типа 2 все отклоняют. Режим совместимости `ownerType=0` сохранён, рабочий DBSelect передаёт явный тип.
- PE-028: прямые `userFilling.aspx?id=1` и `uid=42` передают actor 4 и ограничены SQL principal и доступом к фактическому замещаемому. Профиль без доступа не получает Notes, разрешённый открывает существующий id и новый uid; прежний `ReadAsync` и оба направления истории сохранены и защищены.
- Исходные отказы: PE-013 — 2, PE-014 — 6, PE-016 — 3 (включая политику), PE-019 — проект 3 вместо 4, PE-022 — две обратные ориентации, PE-028 — 3. Все 17 формальных `check.py proof` подтвердили Failed→Passed с теми же именами. Адресный независимый набор — 48/48, смежный — 49/49.
- Независимое read-only ревью отдельного субагента: все шесть PASS в заданных ветвях, 17/17 proof. Финальная сверка PE-019 подтвердила отсутствие адреса в действии 2 и новый адрес в действии 3. Полный независимый набор — 4119/4119.
- Финальная Release `Clayzor.sln`: 0 ошибок, 82 предупреждения. Полный набор без Browser: 4119/4119, пропусков нет (+22 сценария к прежним 4097). UI: Persons 14/14, Users 9/9, Node 54/54, контракты 114/114 и 20/20. Scan изменённых файлов: 0 ошибок; прежние REVIEW UI23 у Persons остаются эвристиками. Изменённые SELECT контактов и замещения приняты `TSql100Parser`.
- Доказательства и TRX: `/tmp/clayzor-159-r2-remaining`, независимые — `/tmp/review-159-r2`. Реальные SQL Server, Windows/БД права, IIS, браузерные окна/ACK/фокус/геометрия остаются BLOCKED. P28-B остаётся IMPLEMENTED. Следующее действие — адресная приёмка только этих шести ID; первый проход не расширять.


## GOAL 02 #162 · P17 реализован и проверен

- База суперпроекта `7fd0a480e9e0480ccab76a996930c783cfcc921b`, fast-forward от `ae2ea00`, все 17 репозиториев были чисты. Модули получены по gitlink, Controls `077eb45b`. Исходная Release — 0 ошибок; baseline 4238 passed, 1 skipped.
- P17: `PersonLogoEndpoint` читает последнюю фотографию по пересечению id/phId, возвращает GIF с приоритетом h, ETag с w/h/SHA-256 и приватным кэшем. Доступ проверяется до 304, повреждение и отсутствие дают заглушку. Старый `ReadLogotypeAsync` сохранён.
- P17-A/B PASS: профильные P17/P09 — 22/22. Доказательство `evidence/P17_Logo.md`. Реальные IIS, браузер и SQL Server не проверялись по #162.
- Следующий этап P38, затем P39/P40/P41. P16/P18/P44/Q01/Q02 не начинались. Схема БД, процессы, main и Stores не менялись.


## GOAL 02 #162 · P38 реализован и проверен

- `PersonEmployeeComparisonData` проверяет доступ и связь до чтения деталей через DS_user/DS_person. Сравнение только для чтения, SyncUser и DML отсутствуют.
- Разный регистр должности и лишняя строка лица не дают различий; отсутствующая работа сотрудника выводится в направлении сотрудник → лицо. Отсутствие действующей карточки объясняется без ложного равенства ФИО.
- P38-A/B PASS: 4/4. Доказательство `evidence/P38_Comparison.md`. Внешний стенд не проверялся.
- Следующий этап P39 на изолированном транспорте.


## GOAL 02 #162 · передача H1 после P17/P38/P39

- Рабочая копия `C:\CLAYZOR-KIMI\Clayzor`, ветки `kimi`. Опубликованы и сверены с удалёнными: Entities `75d20825ef6300f322bede162d2ebcd69da815c6`, Persons `4fe41b722e1d9c921d2f348c6e891cff3d9dbdcd`, Controls.Tests `d999d7d16c4ca5ca6f70f5746455331a190abfc5`.
- P17-A/B PASS: 23/23 P17/P09. Добавлены route-id и совместимые Assets-маршруты, доступ проверяется до чтения байтов, прежний API сохранён. `evidence/P17_Logo.md`.
- P38-A/B PASS: 4/4, прежнее доказательство `evidence/P38_Comparison.md` действует.
- P39 IMPLEMENTED: data 4/4, dialog 2/2, session 2/2; общий P17/P09/P39 31/31, TRX `/tmp/clayzor-goal02/p17-p39-final.trx`. P39-A/B PASS. P39-C IMPLEMENTED: устаревший ответ и очистка проверены, но одно соединение сериализует чтения, поэтому обратный порядок ответов Б/В не воспроизведён. `evidence/P39_Delete.md`.
- Release `Clayzor.sln`: 0 ошибок. Полный небраузерный набор: 4253 passed, 1 skipped, 2 failed; сбои `PersonLinkedSectionsTests.R22NewCardPeriodOverridesCancelledChoice` (Expected Accepted, actual Stale) и `JuridicalFormR2Tests.Pe014RequisitesInflightDeleteDoesNotReturnOrBlockAnotherCard` (ConfirmDialog не найден). Они не относятся к изменённым P17/P39-файлам и не исправлялись в этом проходе. TRX `/tmp/clayzor-goal02/full-nonbrowser-final.trx`.
- `check.py audit`: 8 прежних REVIEW-флагов Interfaces/TODO/BLOCKED; новых ошибок формата после исправления кавычек P38 нет. UI scan/contract в этом проходе не запускались; фактическая геометрия, браузер, Windows/SQL-права, IIS и реальные записи не проверялись.
- Следующее действие: сначала завершить P39-C на двух независимых соединениях с контролируемым обратным завершением; затем P40 по `promts/Persons_Clayzor_Migration/tasks/P40.md`, далее P41 → S01–S16 → P16 → P18 → P44 → Q01 → Q02. P40/P41 и последующие этапы не начинались. Два полных сбоя воспроизвести отдельно перед Q01.
- Фоновые dotnet-процессы остановлены или завершены, субагентов и запущенных приложений нет. Схема БД, main, процессы Codex, реальные данные, merge и развёртывание не изменялись. GOAL 02 остаётся активным.


## GOAL 02 #162 · P39-C завершён после возобновления

- Пользователь отметил преждевременную передачу; работа возобновлена 26.12.2026 23:02 MSK до фактического срока 00:04 MSK. Прежний H1 остаётся промежуточным.
- `PersonDeleteSession` создаёт независимый `DbManager` для каждого чтения замены. Тест запускает Б и В параллельно, завершает В первым, затем очищает замену и освобождает поздний Б. Прежнее превью и согласие не возвращаются, DML нет.
- P39-A/B/C PASS; общий P17/P09/P39 — 31/31, TRX `/tmp/clayzor-goal02/p17-p39-independent.trx`.
- Опубликованы: Persons `6f2e99bf5f505b2ac6e5d6a1b0dd4079b06bc5d6`, Controls.Tests `51cf504a041470dcb2fd7cac4a880a72c6ae2129`; Entities остаётся `75d20825ef6300f322bede162d2ebcd69da815c6`.
- Следующий этап P40. Независимые read-only проверки P39 и P40 выполняются субагентами; их результаты ещё не включены в этот статус.


## GOAL 02 #162 · HANDOFF H2 · 26.12.2026 23:33 MSK

- Передача запрошена пользователем сейчас. Опубликованы и сверены после push: Entities `75d20825ef6300f322bede162d2ebcd69da815c6`, Persons `2f718f19184ba392068586660ee9c6485375baec`, Controls.Tests `60a874560e799674c4f13e14d6f1a1a8092384ac`.
- P17-A/B и P38-A/B PASS. P39 IMPLEMENTED: P39-C PASS на изолированном транспорте; P39-A/B оставлены IMPLEMENTED после независимого read-only ревью. Общий P17/P09/P39 — **35/35**, TRX `/tmp/clayzor-goal02/p17-p39-final-reviewed.trx`; Release `Clayzor.sln` — **0 ошибок**.
- После ревью исправлены: независимые соединения и обратное завершение Б/В, сохранение `Uncertain` при любых сменах, раздельная отмена сторон, очистка скрытой замены и UI `_replacementId`, запрет повтора после успеха, `_completed`/`_disposed`, одиночное подтверждение, передача `PersonId` и Windows principal из досье. Добавлен отказ исчезнувшей замены.
- P39-A/B остаток: проверить переключение режимов фактическими чекбоксами и результат `PersonDossierSections` после успеха без замены (закрытие/переход и формат), затем повторная приёмка. Реальные права, SQL, браузер и IIS не проверялись по границам #162.
- P40 не реализовывался. Read-only аудит входов получен: живые потребители направлены на существующие Search/Natural/Juridical/Requisites/Dossier; тестовые Test/Usage/Default.aspx/Test маршруты отсутствуют. Для P40-A/B/C нужны реестр решений, route-level проверки 404, тело version, фактический возврат/обновление секции и изоляция hideOldVer. Полный аудит сохранён в логе субагента, следующий исполнитель должен сверить его с исходниками.
- Прежний полный небраузерный прогон до последних исправлений: 4253 passed, 1 skipped, 2 failed (`R22NewCardPeriodOverridesCancelledChoice`, `Pe014RequisitesInflightDeleteDoesNotReturnOrBlockAnotherCard`). После последних правок выполнены профильные 35/35 и Release; полный набор повторить при продолжении.
- Точное следующее действие: завершить два оставшихся проверочных сценария P39-A/B, затем реализовать P40 по `tasks/P40.md` и полученному аудиту; далее P41 → S01–S16 → P16 → P18 → P44 → Q01 → Q02. Все субагенты завершены, фоновых операций и приложений нет. GOAL 02 не закрыт.

## GOAL 02 #162 · H3 · 26.12.2026 23:57 МСК

Codex принял 670af053 по H3. Старт 26.12.2026 23:39:02, передача H4 с 27.12.2026 05:19:02, предел 05:39:02 МСК. Controls, DBSelect, Stores остаются только для чтения в detached HEAD по разрешению 8102882675.
P39-A PASS на фикстуре, B IMPLEMENTED, C прежний PASS. См. evidence/P39_Delete.md. Entities b795b1d98d5bd92e717f3b0b4bf98ee80ad0e69d, Persons 52c9192ca74c1031da58bf2940661ce160975ee5, Controls.Tests 05c07c13058d54ba7d2b31178dd4c59fda1fa0f8. Release без ошибок, P39 18/18, полный небраузерный 4265 успешных, 1 пропуск. E36 BLOCKED. Рабочих операций, неизвестных результатов и запусков приложений нет. Далее P40-A по tasks/P40.md, сопоставить PersonController и старые .aspx с маршрутами и получателями. Затем очередь #162 до Q02, ревью и исправления.

### H3 · P40 · 27.12.2026 00:04 МСК

Persons 5d281dfd36d19c856bd176890f7cfc269f838007, Controls.Tests 9eb69a79b8dd0e00046e897823f0012e2c52426f. P40 IMPLEMENTED, локальные маршруты и изоляция, 78/78. См. evidence/P40_Entries.md. Старые входы не отключались. Далее P41-A по tasks/P41.md, сверить srv.asmx.cs и синтетические вызовы 16 методов. Реальные вызовы запрещены.

### H3 · P41 · 27.12.2026 00:08 МСК

Controls.Tests 1249def6ac39a356790e3ba6a784c4edeb752726. Сохранён legacy URL. PersonSoapP41.py 16/16 на локальных исходниках и синтетических ответах, P40 6/6. P41-B BLOCKED до стенда. См. evidence/P41_Soap.md. Далее S01-A/B/C по tasks/S01_Search.md и srv.asmx.cs 79–292. Изолировать SQL и лимиты SOAP от веб-поиска и подсказки. Не расширять пустой idlimit резервом рекомендаций.

### H3 · S05 · 27.12.2026 00:16 МСК

S01–S05 IMPLEMENTED на изолированном транспорте. Entities b55b63cd2b11582dfdda52096fdc771fd38e6510, Persons bb98c854a3ca94962413efb60df1977eb3961008, Controls.Tests b0561d72b266d63c7f244aca4e07950580d3f4cd. Release профиль 131/131, команды и пробелы в evidence/S01-S05.md. Нет рабочих операций. Далее S06-A в tasks/S06_GetFullName.md по srv.asmx.cs 516–549. Сохранить краткое имя, пустую латинскую строку и отдельное правило отсутствия карточки.

### H3 · S16 · 27.12.2026 00:23 МСК

S06–S16 IMPLEMENTED изолированно. Entities 793d5c8d60b85c7dfee979135af422cf20b33ecf, Persons baf3b35c901f9cc4568a784d80b19c83c8bae6d5, Controls.Tests 6124a0a6b9de365720fa269faeffa62f6ddccb39. Профиль 192/192, см. evidence/S06-S16.md. Рабочие маршруты не менялись. Далее P16-A/B по tasks/P16.md, DS_Buh только после доступа к текущему лицу, затем P18, P44, Q01/Q02, полное ревью и исправления.

### H3 · P16 и P18 · 27.12.2026 00:31 МСК

Entities 3fd3cc3ed2fa8af13660e7b9a0faa5a53afc8217, Persons 0c985aaae2698a59d6071a34f5bda803c1364a4e, Controls.Tests e92def590495d48cf97608735a9ddc42950c5e20. 114/114, см. evidence/P16-P18.md. Реальный мост не найден, листы и права на стенде не подтверждены. Далее P44-A/B по tasks/P44.md. Не вызывать внешнего клиента, сверить номер, владельца и получателя на имитаторе.

### H3 · P44 · 27.12.2026 00:37 МСК

Persons 60bc7c2c3e3e7b900e5c98d37f1b32878a9c673e, Controls.Tests 383aef40300411cb5ce3e89b339aee591c12c155. P44 IMPLEMENTED на имитаторе. 102/102, см. evidence/P44_Contacts.md. Нет внешних действий и операций с неизвестным результатом. Далее Q01, восстановить отставшие записи P24 и #159 по исходникам, тестам и передаче. Затем Q02, полный проход и исправления #157.

### H3 · Q01 и Q02 · 27.12.2026 00:44 МСК

Проверен f62322e01bfc709a94765a78e1a81fd150ffc0ed, gitlink перечислены в Q02_Rollback.md. 61 этап IMPLEMENTED, Q01/Q02 BLOCKED. Реестры 63/163/56, отдельные 59 критериев #162. Release 0 ошибок, общий 4405/1/1 (успешные/ошибки/пропуски), PE-032 отдельно 1/1. Профили UI Persons 14 и Users 9, Node 54. Повтор JS01–10, модель Q02. Никаких внешних действий. Далее полное ревью кода всех этапов на опубликованном составе. Сначала список в #157, затем исправления с адресной проверкой. Не считать Q01 независимым ревью.

### H3 · #157 · PE-032-038 058 061 · 27.12.2026 00:58:03 МСК

src/Clayzor.Lib.Entities 91cd3534a67937ec45806ac19b1746da56b85c4f

src/Kesco.App.Web.Persons b127e3e8e03aea85226f5f0530b69f5f40a149a9

tests/Clayzor.Lib.Web.Controls.Tests b020f34c55c6b5b6fdfe1ce4c1868c880b1bdf6c

Ревью на 6b3fc507, список https://github.com/Postnn/Clayzor/issues/157#issuecomment-8104103382 от Codex, отдельный от #159. Режим исправлений. Release 97/97 по фильтру PersonEmployeeComparisonP38, PersonLinkDataTests, PersonLinkFormTests, PersonLogoP17, JuridicalFormR2, ContactFormR2, NaturalPersonFormTests, RequisitesFormTests. Исходные r1 и r2 дали 7 и 5 отказов. Проверены смена связи при удалении, недоступная карточка, отзыв доступа при сравнении, невалидные дата и id. В r2ok сбой Pe014SavedDeleteOnlyRedelivers, возврат команды повторной доставки восстановлен. Субагент указал на отмену после подтверждения, дополнительно исправлены токены и отказ устаревших ACK. PE-032 требует общего повтора. Рабочих операций нет.

Следующий шаг — PE-048 фокус и отзыв прав у PersonInfoHint, PE-029/053/054. Остальные ID из списка, затем финальная проверка и сообщение либо H4. Старт 26.12.2026 23:39:02, окно передачи 27.12 05:19:02, предел 05:39:02.

### H3 · #157 · PE-029 040 041 048 053 054 · 27.12.2026 01:03:44 МСК

src/Clayzor.Lib.Entities 5c57b76ac554bfe119f510aebf8e3e48a465434c

src/Kesco.App.Web.Persons 555c0c20655c54ef312d24ff62db75ccbfe88e7b

tests/Clayzor.Lib.Web.Controls.Tests 0317d851d43ecf28613be47e3f2d81a50231d85e

Release r34all 132/132, включая PersonSelectionP09Tests, PersonContactRulesTests, PersonLookupSelectDataSourceTests, PersonContactP44Tests, Issue159R2ContactRemainingTests, PersonTypeWriteTests, PersonResponsibleP21Tests, PersonCompositeSaveTests, NaturalPersonFormTests и JuridicalFormR2Tests. r3 7 отказов, r4 2, r48 дополнительный отказ при повторном фокусе в ожидании. Поиск проверен до параметров и синтаксиса TSql100Parser. Реальная выборка SQL открыта.

Следующий шаг — PE-039/043 редактор типов, затем текущий перечень #157. До H4 остаются также PE-001–009,030–031,042,044–047,049–052,055–057,059–060,062 и итоговые прогоны.

### H3 · #157 · PE-005 039 042 043 · 27.12.2026 01:13:27 МСК

src/Clayzor.Lib.Entities ea0653478153422f8ed267917d5ef43f0b968c14

src/Kesco.App.Web.Persons de72d6a0d8d19b0860bfc935291002eefd6cb56a

tests/Clayzor.Lib.Web.Controls.Tests 18f64c89bff5c02220b5eee827a1a2d89140e09c

Release r42all 128/128, фильтры PersonTypeSelectionTests PersonTypeWriteTests PersonDossierP13Tests JuridicalFormR2Tests NaturalPersonFormTests PersonCompositeSaveTests PersonVerificationDataTests PersonCardSaveTests PersonDuplicatePolicyTests PersonResponsibleP21Tests RequisitesFormTests. r39b отсутствовала команда, некорректный выбор принят, проверка уточнена с разрешённым меню и отзывом choosetypes. r42 и r42stage три отказа → Passed, чужой снимок, ИНН и действие отклонены. Проверки отката 2→1 и 2→3 на фикстуре. Без рабочих записей.

Следующий шаг — PE-001/004/006/044/045, передача периода и результаты редактора. Далее остальные пункты #157, адресные и итоговые прогоны.

### H3 · #157 · PE-001 004 006 044 045 047 060 · 27.12.2026 01:21:56 МСК

src/Kesco.App.Web.Persons 19960fd85e1759489b05f7c0936fb6e7e9db5a3c

tests/Clayzor.Lib.Web.Controls.Tests 02812a7490c577dbf872f967a81c7f909a34e970

Release r47final 142/142, фильтры PersonLinkedSectionsTests PersonCardPeriodTests JuridicalFormR2Tests RequisitesFormTests PersonDossierP13 PersonDossierP14 PersonDelete PersonContactActualTests PersonDossierP12Tests PersonContactP44Tests. Контрпримеры r45, r45extra2, r60 и r47b. Два нестабильных теста PE-006/032 прошли пять парных прогонов до финального усиления отмены. PE-060 проверены адреса двух инертных рамок и повтор чтения, не готовность их содержимого. PE-001 уточнён текст вместо обещания повтора. Старая операция не переносится на новый канал.

Следующий шаг — PE-049–052, поиск и возврат. Остаток #157 PE-002/003/007/008/009/030/031/046/055/056/057/059/062. Итоговый прогон и отдельная публикация статусов в #157 обязательны.

### H3 · #157 · PE-049-052 · 27.12.2026 01:29:11 МСК

src/Clayzor.Lib.Entities 036f67cadcfa7bfd2cd034abd928af22475baa90

src/Kesco.App.Web.Persons 231eeb3623246756ca6fd04e3180f26e9adf0006

tests/Clayzor.Lib.Web.Controls.Tests 89bcab79603e9a493af903b639f969e0f5c687dd

Release r50all 220/220. Фильтры PersonSearch PersonLinkForm PersonEntryP40 PersonDialog PersonSelectionP09 PersonSettings. r49, r49b, r50, r52 — 14 Failed → Passed. В r50ok один лишний запрос по стартовому тексту. Проверка при создании применяется к ограничениям вызова, не предлагаемой подписи. POST модели адресован локальному маршруту, подтверждён отказ другому владельцу. Users и Themes получают CLID. Эффект флагов UserOur/UserStaffMembers в Users не подтверждён.

Следующий шаг — PE-002/003/007/008/009, затем 030/031/046/055/056/057/059/062. Проверки общего набора и отчёты #157, #162 обязательны.

### H3 · #157 · PE-002 003 007 008 009 062 · 27.12.2026 01:38:17 МСК

tests/Clayzor.Lib.Web.Controls.Tests 8c7ce937663ce4e59a68bacfdc845692294a4816

Release r62final 209/209 по NaturalPersonFormTests PersonLinkedSectionsTests PersonLinkFormTests JuridicalFormR2Tests ContactFormR2Tests PersonDossierP13 PersonDossierP12 PersonLookupSelectDataSourceTests ClaySelectTests PersonSelectionP09 PersonSearchP10 EmployeeSelect PersonSelectionP09Tests. Реальные bUnit события и имитаторы. PE-002 два разных транспорта и ОПФ, PE-003 Link→досье через ApplyAsync, PE-007 проверен SQL-предикат при фиктивном нулевом результате, PE-008 создание до JS и отмена, PE-009 смена владельца с тем же ID, двойной клик, ввод 017 вместо 009 блокирует старую запись и новая сохраняет 017. PE-062 история с игнорированием отмены, клавиатура и ID в ClaySelect трёх моделей. Реальная клавиатура, БД и межоконный JS не запускались.

Следующий шаг — PE-030/046/055/059 для редакторов, PE-031/056/057 в Users. Затем общий Release и адресная сдача #157, #162.

### H3 · #157 · PE-030 046 055 · 27.12.2026 01:45:36 МСК

src/Kesco.App.Web.Persons 2f2dc6ecfac17e03712823994127d78b0767376e

tests/Clayzor.Lib.Web.Controls.Tests df653c031cb79563d01fc8040379c26d428184fe

Release r55final 61/61 по JuridicalFormR2 ContactFormR2 PersonPhoneDataTests PersonContactRulesTests RequisitesFormTests. Исходные r46, r55, r55extra. Фокус — до вызова JS, внешний справочник имитирован. Смена ручного БИК не допускает старый ответ. Код города без страны разделяется через нормализацию. Внешние окна не открывались.

Следующий шаг — PE-031/056/057 в Users, PE-059 в редакторах, повторная приёмка и отчёты #157 и #162.

### H3 · #157 · PE-057 · 27.12.2026 01:54:06 МСК

src/Clayzor.Lib.Entities ba425d2cd0d5d699f047d87c42fa9ff4fa0ff6cd

tests/Clayzor.Lib.Web.Controls.Tests 7b2a1b5940ff08040ea8510211372cc02ea832bd

src/Kesco.App.Web.Users 747e2d6efe85cddb1cc3b3c6505c7a084c27084d

Release r57final 26/26, UserFillingR2Tests, UsersDialogTests, EmployeeReplacementHistoryTests, UsersAccessR2Tests. Применить в Users сохраняет ID замещения, открывает запись и повторно читает узел. Следующая правка выполняет UPDATE. Триггер INSTEAD OF требует отдельного стенда, без рабочего SQL.

Следующий шаг — PE-031/056 интеграция рабочего места, PE-059 общая панель, итоговая приёмка и отчёты.

### H3 · #157 · PE-031 056 · 27.12.2026 02:00:35 МСК

src/Clayzor.Lib.Entities 06890963f27d36732062a8fcdc9f1ffa1f35ed41

src/Kesco.App.Web.Persons a487106d1141115f312758ef9f4f94c8730fa407

tests/Clayzor.Lib.Web.Controls.Tests 0bf9358840a3fcc243a0c8618bdb25c3e1156123

src/Kesco.App.Web.Users 0651c5ffbcaf3938596211fa1206804b795b97f3

Release r56all 47/47. Входы и границы по сотрудникам в evidence/P36_Employee.md. Тип места 0 отклонён до записи, успешный ответ Users применён один раз в досье на двух bUnit экземплярах.

Следующий шаг — PE-059 в карточках Persons. Затем полные проверки, публикация #157 и единая сдача #162 либо H4. Три read-only модуля в detached HEAD неизменны.

### H3 · #157 · PE-059 · 27.12.2026 02:27:14 МСК

src/Kesco.App.Web.Persons 4b2354dad2ae84a0bc601d7fbcb68661fe951710

tests/Clayzor.Lib.Web.Controls.Tests 1f2362b66148719f5b0e1525161fbfb9f1101ef3

Release rev2build 0 ошибок, rev2full 4493 прошли, пропущен внешний клиент Stores, 0 падений. В rev1full было одно падение bUnit при обходе общего словаря вызовов JS в DossierHandlesDeletion, адресная проверка изменена на коллекцию конкретной команды. Проверено 169 тестов редакторов. Пять форм используют ClayEditorToolbar, локальная передача реквизитов отдельна. Для операции 1 новая версия не получает ID версии из RETURN, только код лица, полный Apply этой ветки открыт.

Следующий шаг — Финальная приёмка по закреплённым SHA, актуализация рабочих матриц и сводки, статусы оставшихся 4 ID в #157, итог #162. Не запускать повторный полный проход ревью.

### H3 · GOAL 02 · итог 27.12.2026 02:37 МСК

Исходный отсчёт 26.12.2026 23:39:02, окно передачи 27.12.2026 05:19:02, предел 05:39:02 МСК. Разрешённый объём обработан досрочно. Проверенный код Clayzor kimi 9f78c1c38b12fc09adf6dad40a5e1c1496cfe71b. Последняя фиксация содержит только Progress, Checks, Interfaces, свидетельства Q01/Q02, P39, GOAL02_Final и эту передачу. Все 16 gitlink и команды в promts/Persons_Clayzor_Migration/evidence/GOAL02_Final.md. Controls, DBSelect, Stores остаются detached без изменений.

P и S — 61 IMPLEMENTED. Q01 и Q02 BLOCKED по внешним зависимостям. По 43 ID ревью 42 FIXED и PE-059 частично BLOCKED. Результаты https://github.com/Postnn/Clayzor/issues/157#issuecomment-8106466233. Release 0 ошибок, 253 предупреждения. Общий прогон 4493 успешных, 1 пропуск клиента Stores, 0 падений. Профиль 974/974. UI scan 12 REVIEW. verify.py и 6 тестов прошли. audit вернул 1 по P30. Открытые проверки, их владельцы и воспроизведение в GOAL02_Final.md.

Приложения, службы и браузер не запускались, незавершённых команд и операций с рабочими данными нет. Переключение и выпуск заблокированы. Следующий шаг по #153 — независимая приёмка #149 на опубликованной версии. Для PE-059 владельцу контракта P28-B подтвердить способ получения ключа новой версии в ответе существующей операции. Без этого не включать автоматическое перечитывание по коду лица. Не возобновлять по старой передаче.

### Persons #164 · PE-059 and PE-063

Новый GOAL на базе 2bfd789e2ab5f83edd6fa807b6e7b3321a400b71. Изолированная сборка из gitlink без предшествующего локального UI в пяти модулях. Windows Release 0 ошибок, 256 предупреждений. Исходная регрессия без Browser 4493 успешно, один пропуск Stores. Пять сбоев Audit059 воспроизведены и исправлены в Natural, Juridical, Requisites, Link и Contact, ключ новой версии остаётся BLOCKED. Авторизация назначения ответственных при создании по ролям 11 и 12, 10 исходных отказов в Audit063. После правок 174/174, включая повтор после Apply, смену объекта, отзыв доступа и обе роли. Следующий шаг PE-064 и PE-065. На реальных данных ничего не выполнялось, состояние ранее запущенных процессов не менялось. Открыты остальные восемь ID, итоговые проверки и публикация результатов.
- src/Clayzor.Lib.Entities 12d3d7ec1d00528d50c48f432a6e6e92ba621921
- src/Kesco.App.Web.Persons b4bce52bd4c4cd3f9d35691661327aa1e3214ade
- tests/Clayzor.Lib.Web.Controls.Tests bddfd225929f493bd27e1418aa49f4f8dda0be89

### Persons #164 · PE-064 to PE-066

Пять блокирующих ID обработаны локально и опубликованы. Доступ к контакту зависит от фактической секции владельца и текущей проверенности. UPDATE и DELETE повторяют проверку, исключение автора действует только на изменение. Связанный контакт без контекста получает родителя. В момент сохранения ЮЛ сравниваются четыре исходных банковских поля с текущими под UPDLOCK/HOLDLOCK. Исправлен случай отзыва доступа перед таймаутом и заблокирован повтор возврата при перечитывании Apply. Последний адресный результат 327/327. Фикстуры и проверка грамматики SQL не подтверждают фактический триггер. Внешний ключ PE-059 открыт. Следующий шаг PE-067/068 на двух компонентах, далее PE-069–071 и сдача.
- src/Clayzor.Lib.Entities 1fde9fb482b24535706e1ef12361795d74757c68
- src/Kesco.App.Web.Persons 4da830c841aee63ca9a7d5bb6e26c8720a24aa93
- tests/Clayzor.Lib.Web.Controls.Tests 5f205e092c611398063d4c22b27363162790f286

### Persons #164 · PE-067 to PE-069

Восемь ID обработаны. Исправление URL и приёма одного результата внешнего редактора, повтор чтения при занятости или ошибке, безопасный выход в досье после удаления связи без владельца. Адресно 145/145, включая один DML в модели настоящего StoreEditor, ответ через ApplyAsync, смену типа секции, потерю прав и отмену. Внешняя доставка и фактические службы не проверялись. Дальше PE-070–071, общие прогоны, реестры и сдача.
- src/Clayzor.Lib.Entities 1fde9fb482b24535706e1ef12361795d74757c68
- src/Kesco.App.Web.Persons 4f59278e2ffa3e9ee9939a70a5f6e5ae681f5317
- tests/Clayzor.Lib.Web.Controls.Tests 2939b489cb43ce845c2f345cb194dd8dc96b8bee

### Persons #164 · PE-070 and PE-071

Все десять ID обработаны. Вызов синхронного клиента Styles через HandleAsync на синтетических источниках 8/8. Вход с неоднозначным амперсандом отклоняется до SQL. Модели границ GetInfo и строки Contact различают ошибку даты и эхо. Две намеренные подмены выполнялись только в изолированном каталоге для проверки чувствительности тестов и удалены до публикации. SOAP 111/111. Внешние SQL, WSDL и ключ версии остаются открыты. Следующий шаг — сверить полные регрессии, обновить матрицу и опубликовать статусы #157 и единую сдачу #164.
- src/Clayzor.Lib.Entities 5cbc4a62ea845e92993d43071fff27fd119c14e4
- src/Kesco.App.Web.Persons 51cdc89409cfa52a3f1b5e6479763865bdbde7bf
- tests/Clayzor.Lib.Web.Controls.Tests 037b5cc80dcec6fd3ca306c284ec564dbd306813

### Persons #164 · final delivery and evidence

27.12.2026 МСК. Весь адресный список #164 обработан на f0075af47a7398c8f3542a6cd7a4eecee62e7e14. Последующий коммит только реестры, свидетельства и handoff. Результаты https://github.com/Postnn/Clayzor/issues/157#issuecomment-8120884120. Команды, отказ до правки, повторы и ограничения приведены в promts/Persons_Clayzor_Migration/evidence/Audit164.md. Изолированная часть PE-059 и PE-063–071 FIXED. Внешний ключ версии WhatDo=1 BLOCKED. На отдельном стенде нужны проверка SQL, WSDL и доставка между окнами.

Release 0 ошибок, адресно 79/79, профиль 1050/1050, потребители 816 и пропуск Stores. В первом полном запуске 4568 успешных, один пропуск и отказ Tel на переходе /next. Отдельно 1/1, полный повтор 4569 успешных и пропуск Stores, без падений. UI Persons 114 и 14, Users 20 и 9, Node 54/54, SOAP 111 и синтетические контракты 16. verify.py и 6 тестов прошли. audit 1 по P30. Q01/Q02 BLOCKED. Ветки не переключались, merge и интеграционные конфликты не затрагивались. Рабочие данные, приложения и процессы не использовались для проверок. Ранее запущенные Persons и Users остаются без перезапуска на прежних версиях.

Предшествующие 40 локальных путей UI в Entities, Controls, Menu.Queries, Persons и Controls.Tests сохранены отдельно от коммитов #164. Дополнительно собрана локальная версия с этими правками, профиль 1068/1068. Для независимой приёмки использовать точные опубликованные gitlink. Следующий шаг #149 — проверить только переданные ID по #153. Для P28-B получить от владельца процедуры надёжный ключ версии. Не открывать прежнюю смену автоматически.
- src/Clayzor.Lib.Entities 5cbc4a62ea845e92993d43071fff27fd119c14e4
- src/Kesco.App.Web.Persons 51cdc89409cfa52a3f1b5e6479763865bdbde7bf
- tests/Clayzor.Lib.Web.Controls.Tests 037b5cc80dcec6fd3ca306c284ec564dbd306813

### Передача Kimi · Persons · 27.12.2026 МСК · интерфейс опубликован в kimi

Копия C:\CLAYZOR-KIMI\Clayzor. Поверх [сданного #164](https://github.com/Postnn/Clayzor/issues/164#issuecomment-8120927259) на 6d670bbfbc847626d3bee6e8b427076582325957 по отдельному поручению владельца опубликованы все 40 локальных путей в пяти модулях. Состав закреплён gitlink коммита с этой записью. В Controls локальная ветка kimi привязана к существующей origin/kimi. Все пять SHA сверены с GitHub.

- src/Clayzor.Lib.Entities c402e2b4637b6898b4c9c1ac585757754bcfd8d1
- src/Clayzor.Lib.Web.Controls a197bf63b26e78a6c535ec342b9cf158943255e9
- src/Clayzor.Lib.Web.Menu.Queries 24b49a73a79310bc8ced2a0bcd66873fa16b7325
- src/Kesco.App.Web.Persons 7c323af29fa5107496afe4f52d79d77acf7ba355
- tests/Clayzor.Lib.Web.Controls.Tests 025d9955bbdb9ef85ec4ef738037e5bd9bf80e12

**Состав изменений.** Все редакторы Persons и досье, кроме поиска. Компактные подписи слева, адаптивность, заголовок в окне, главное меню ClayNavigationMenu по образцу Inventory с общей группой оформления, скрытие пустых разделов и редактирование данных лица. Проверка актуальности только при наличии контактов, сводка долга при настроенном DS_Buh. Для ЮЛ без страны при изменении периода сохранены прежние КПП и полное название. При правке связи передаётся ключ строки без параметров создания. Поиск, ClayGrid и ClayTree не менять. Общая отрисовка меню затрагивает также Inventory и Locations.

**Проверки.** Release Clayzor.sln --no-restore, 255 предупреждений, 0 ошибок. На полном составе с интерфейсом dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName!~Browser' дал 4588 успешных тестов и 0 падений. Единственный пропуск StoreSoapContractTests.Framework требует отдельной сборки legacy-клиента. Ранее профиль с UI прошёл 1068/1068. Проверки в браузере до #164 охватывали открытие и отмену редакторов лица, реквизитов, работников, ответственных и типов. Реальные записи не выполнялись.

**Следующее действие Kimi** — после команды владельца сверить HEAD и origin/kimi, gitlink и статус модулей, прочитать AGENTS.md и применимые инструкции. Архив поверх копии не накатывать. Прежние GOAL и передачи H1–H4 не возобновлять. Для проверки итогового интерфейса нужны отдельные прогоны на разрешённом стенде, включая заполненные контакты, внешние счета, склады и свидетельства. Ограничения P28-B, P39, Q01/Q02, ASMX и независимая приёмка #149 остаются в силе. См. promts/Persons_Clayzor_Migration/evidence/Audit164.md и [результаты #157](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8120884120).

Persons 5024 и Users 5022 при подготовке передачи работали на прежних сборках. Перед запуском сверить статус, каталог и владельца через Launcher. При публикации в Git процессы не перезапускались. Не трогать main и чужую копию Stores.

### Persons #164 R2 · Kimi · PE-059 завершён в изолированном контуре · 27.12.2026 МСК

Работа выполнена в режиме Goal на базе bd07356dbe133616ed1b67b2a341faf6b9ef0151. Все 40 ранее опубликованных UI-путей сохранены, архив и прежние H1–H4 не использовались. Изменены только Components/Pages/Juridical.razor и Contact.razor в Persons, JuridicalFormR2Tests.cs и ContactFormR2Tests.cs в Controls.Tests.

- src/Kesco.App.Web.Persons 870007c1cc22ebb7c5c48ff42fad63a587bb33d9
- tests/Clayzor.Lib.Web.Controls.Tests 8c4bbb1544948546b3276d791a825ef60895a013

Juridical сохраняет скрытый черновик при таймауте чтения ролей, закрывает чтение и запись до подтверждения, защищает навигацию и Cancel. Обычный Refresh повторно читает роли и лицо, восстанавливает ввод только для того же сотрудника, лица и AccessLevel. Явный повторный ResetAndStay загружает БД. Contact применяет свежий AccessLevel до нормализации, при 4→1/0 и смене сотрудника скрывает старый ввод и закрывает CanWrite; при неизменном уровне 4 временная ошибка сохраняет правку. Post-Apply сбой ролей не вызывает повторный InsUpd.

Audit059Contact получил одноразовый сбой строго на SELECT_PersonContact с подсчётом чтений. Новая теория Contact назначает задержку и SqlException -2 только исходному Phone=12345 через отдельный DelayResetPhone, проверяет права во время ожидания, OK без DML и штатный следующий Refresh. До исправления новые проверки дали 3 падения из 5: Juridical терял «Правка», Contact при 1/0 сохранял _ready=true. Дополнительный случай смены сотрудника дал 1 падение из 4 по CanWrite до добавления границы _ready.

Проверки Windows/.NET 10 Release: Audit059 пять итоговых прогонов по 13/13; профиль Persons 1074/1074; полный набор без Browser 4594 успешных, 0 падений, один прежний пропуск StoreSoapContractTests.Framework. Полная Release-сборка Clayzor.sln --no-restore: 34 предупреждения, 0 ошибок. UI Persons: 114 структурных проверок без расхождений, Node успешно, 14/14 .NET. Scan двух форм: 0 ошибок и прежний REVIEW UI04; scan двух тестов: 0/0. Четыре blob ID до прогонов совпали с коммитами. Субагенты k3.2-flash независимо проверили итоговые патчи только чтением; повторное заключение — блокеров PE-059 нет.

Браузер, рабочие БД, IIS и приложения не запускались. Persons 5024 и Users 5022 не перезапускались. Реальные права, геометрия, Escape/крестик и внешняя доставка остаются стендовыми проверками. P28-B остаётся BLOCKED по достоверному ключу версии; PE-072 и другие принятые ID не открывались. R6, merge и развёртывание не выполнялись. VERIFIED остаётся за назначенной независимой приёмкой. Координатору рекомендовано после приёмки выполнить merge накопленного kimi в main. Локальный остаток после коммита gitlink и этой записи — отсутствует.

### Persons #162 · Kimi после третьего merge · PE-072 и подготовка Q01/Q02 · 27.12.2026 МСК

Новый Goal на базе c46140bf7cc3f969bf0fd11982908cdb9e6fce65. Изменены только Persons, профильные тесты и материалы Persons. Общие сборки, Users, Stores и S21-03 не менялись. Предыдущие H1–H4 не возобновлялись, PE-072 не включён в #164.

- src/Kesco.App.Web.Persons 0d2951af983e9efc722dfb2da26a64a4f22e9842
- tests/Clayzor.Lib.Web.Controls.Tests ebc5bd10375ff5de455adfb3ea100e90c8fc0574

PE-072 воспроизведён на PersonDossierSections: ConfirmAsync=false после удаления последнего контакта другим сеансом оставлял старую строку без сообщения. После исправления выполняется один Refresh и Warning для того же владельца, успех различается от отказа, повторного INSERT нет. Ручной Refresh Contacts во время записи заблокирован. Проверены ошибка Refresh, AccessLevel=0, смена PersonId 7→8 и Employee 4→5, отмена, успех и однократность. Независимый субагент нашёл исходную гонку по ссылке Definition; после исправления повторное чтение блокеров не нашло.

P30/P37/P45 после merge: адресный набор 61/61. Для Workplace подтверждены смена владельца, потеря ACK, повторная доставка и Apply. Для P45 добавлены даты истории и повторная доставка с двумя одинаковыми value=1 и одним UPDATE; замечание субагента о неверном аргументе JS устранено. Пользователи и общие сборки не правились.

P28-B переведён в BLOCKED по стендовому критерию: локальная реализация и #164 R2 сохранены, но RETURN при WhatDo=1 содержит КодЛица, а не ключ новой версии. Нужен доверенный контракт владельца процедуры; подмена кодом лица запрещена. P18-A и P41-B получили точные стендовые сценарии печати и старого SOAP-клиента. Q01/Q02 получили сценарии однократности, отката, истории и обратного перехода. Checks/Progress/Rollback и evidence синхронизированы; контрольные риски указывают на P28-B/P41-B/Q01-C/Q02-C.

Проверки Windows/.NET 10 Release: сборка 0 ошибок, 41 предупреждение; PersonContactActualTests 15/15; адресно 61/61; профиль 1092/1092; полный набор без Browser 4677 успешных, 0 падений, один прежний пропуск StoreSoapContractTests.Framework. UI Persons 114, Node успешно, .NET 14/14; scan 0 ошибок/REVIEW. verify.py код 0, verify_tests.py 6/6, rollback.py три модели. Checks 127 IMPLEMENTED/62 PASS/30 BLOCKED. Audit имеет один известный REVIEW P30 по BLOCKED КонтактыАктуальность. Первый параллельный профиль дал один Pe055FullCode; три изолированных повтора 1/1 и последовательный профиль 1092/1092 успешны, сбой сохранён в evidence/Q01_Coverage.md.

Внешние проверки остаются BLOCKED: реальные БД/права/транзакции, метаданные КонтактыАктуальность, браузерная геометрия и печать, две учётные записи и reconnect, живой WSDL/ASMX, пилот Q02 и ключ WhatDo=1. Приложения, браузер, рабочие БД, историческая запись, P39, ASMX, R6, IIS, merge и развёртывание не запускались. Пользовательские процессы не останавливались. VERIFIED и дальнейший порядок определяются #149/#153. Следующий шаг — независимая адресная приёмка опубликованного HEAD; недоступные стендовые условия перечислены в Q01_Coverage.md и Q02_Rollback.md. Локальный остаток после коммита gitlink и этой записи отсутствует.


### Persons #166 · Browser 04 · Kimi · 28.12.2026 МСК

Goal после четвёртого merge выполнен на базе `df1e9620ff111a1594cf35ad32fe68963c7d4405`, Persons `0d2951af983e9efc722dfb2da26a64a4f22e9842`, Controls.Tests `5dc292dfa8d71cc7dbcb435698bdbd4e2549d806`. Изменены только сценарии, обезличенный `evidence/Browser-04.md` и этот handoff. Продуктовый код, общие сборки, Users, Stores, тестовый модуль и прежние реестры не менялись.

Браузером проверены поиск и спецсимволы, сортировка/страницы/пустая выдача, одиночный выбор через разрешённый JS-перехватчик, отмена, досье по ID/сотруднику и из Users, меню, печать/PDF, четыре ширины, ЮЛ/ФЛ/ИП, исторические реквизиты, период карточки, контакты, рабочие места и замещения. Подтверждены четыре новых дефекта: B04-01 пустая печать; B04-02 Enter не открывает меню после стабилизации; B04-03 пустой справочник типов контакта без сообщения; B04-04 перекрытие фильтров результатами на 360. Клик меню, один Escape, tooltip и ширина ФЛ после корректного ожидания прошли; прежние поспешные FAIL сняты. Прямой legacy, многостраничная печать, реальная доставка/focus opener, множественный выбор с живым вызовом, две личности, запись, P28-B, P39, P41-B и Q02 остаются BLOCKED по внешним условиям.

Проверки: общий не-Browser 4695 passed/0 failed/1 прежний skip; Persons 1099/1099; P30/P37/P45 61/61; Audit059|PersonContactActualTests 28/28; UI Persons 114, Node PASS, .NET 14/14; ChromeFixture 2/2. `verify.py` OK: 63 задания, 219 критериев, 1003 ссылки; Node syntax и JSON PASS; `git diff --check` PASS. Субагенты k3.2-flash выполнили независимый разбор legacy и две сверки доказательств; финальное заключение — блокирующих несоответствий нет.

При проверке сворачивания досье до чтения обработчика инициированы два штатных сохранения настройки разделов; второй клик восстановил исходный набор. После этого команды настроек выполнялись только на имитации. Во время серии сеансов собственный Persons однажды исчерпал пул SQL; собственный процесс перезапущен, повтор прошёл. Это не выдано за дефект продукта.

Собственные Persons 15240 и Users 15241 остановлены. Все Chrome с профилями `clayzor-browser04-profile-*` остановлены, профили удалены. Пользовательские 5022/5024/5026 сохранены и отвечают 401 на корень без встроенной сессии. Рабочие доказательства и SHA-256: `%TEMP%/clayzor-persons-browser04`, реестр в `Browser-04.md`; сырые рабочие JSON/PNG/PDF не публикуются. Следующий шаг — передать B04-01/B04-02/B04-04 владельцу общих компонентов через координатора, B04-03 владельцу Persons; исправления, merge, R6 и выпуск не начинать. VERIFIED остаётся #149/#153.


### Persons #168 · Browser 04 R2 · Kimi · 28.12.2026 МСК

Goal продолжен после пятого merge на базе Clayzor `9ab5f810050cd1ec149812e253fca7edce0e2e31`. Прежние наработки сохранены, собственные коммиты перенесены на новую `origin/kimi`; reset/clean/force и повторная инициализация не применялись. Codex/#167 и общие файлы не затрагивались. Controls остаётся `56c8f4f2761cc90b064fc6725ac47945cb7878b2`.

- src/Kesco.App.Web.Persons `7907813428390eae88dc93c4f650fb287f49bc24`
- tests/Clayzor.Lib.Web.Controls.Tests `77b5452e500436de8595319f0a1c77ca47ecd75b`

B04-01 исправлен в Persons: полный печатный HTML всех доступных секций, включая свёрнутые; экранное форматирование HTML/дат/телефонов; блокировка печати при обновлении; тёмный текст на белом; production print root, один native print и очистка `afterprint`. B04-02 оказался дефектом эмуляции: настоящий CDP Enter с `keydown/keypress/click/keyup` открывает меню один раз, продуктовый Enter и ClayNavigationMenu не менялись. B04-03: типы строго из справочника 1..54, ошибки/пустой список блокируют запись и preview, адрес типа 0 скрыт, прежние `personcontacttext` и реквизиты сохраняются. B04-04 исправлен локальной прокруткой фильтров Persons без общих CSS/ClayTree/ClayGrid.

Все операции изолированы: per-instance `ScriptedConnection`, очищенные источники, in-memory тема/плотность и настройки, обязательные preflight/postflight, strict unknown SQL, остановка Chrome до postflight. Во всех шести браузерных манифестах `realSqlConnections=0`, `realRecipientCalls=0`, `unknownCommands=[]`. Тест отдельно подтверждает запись настройки и независимый `DbManager` только через фиктивный транспорт. Реальные записи, журналы и внешние получатели не использовались.

Проверки Windows/.NET 10 Release: адресно **29/29 PASS**, включая шесть Chrome/CDP; длинный PDF A4 — 2 непустые страницы и `ROW-001..040`, короткий — 1 страница, свёрнутый тёмный — 2 страницы; `afterprint` очищает root/class. Release `Clayzor.sln -m:1` — 0 ошибок, 63 предупреждения. UI Persons: contract 114/114, Node 54/54, .NET 14/14; scan семи файлов `errors=0`, `review=12` (`UI12/UI26/UI24/UI04/UI15`). `verify.py`: 63/219/1003; `verify_tests.py`: 6/6; audit — прежний REVIEW P30. Полный небраузерный набор на опубликованном коде: **4716 passed, 11 failed, 5 skipped**; обе новые регрессии прошли. Все 11 падений — прежние Link/Natural с пустой очередью ответов для добавленного новой базой чтения авторов `ClayChanged`; новых групп сбоев нет, посторонние фикстуры не правились.

Два субагента выполнили повторные независимые read-only проверки. Их находки по форматированию, печати при Loading и подмене production JS устранены; финальные заключения — блокеров нет. Обезличенные JSON/PNG/PDF/TRX и SHA-256 опубликованы в `evidence/browser04-r2/`, реестр — `evidence/Browser-04.md`. Blob ID проверенных исходников совпали с опубликованными деревьями Persons и Controls.Tests.

Собственные хосты и Chrome остановлены; временные профили удаляются runner. Пользовательские 5022/5024/5026 не останавливались. Merge, R6, IIS и развёртывание не выполнялись. VERIFIED остаётся за назначенной приёмкой. Следующий шаг — независимая приёмка опубликованных gitlink; прежние внешние BLOCKED и 11 старых фикстур Link/Natural остаются отдельной работой. Локальные изменения `tools/Clayzor.Launcher` и неотслеживаемые `src/Kesco.App.Web.BProjects`, `src/Kesco.App.Web.Residences` чужие и в публикацию не входят.


### Persons #168 R3 · Browser 04 R3 · Kimi · 28.12.2026 МСК

Новый Goal по поручению владельца и обязательной приёмке R2. База сохранена: Clayzor `4e48baa6a383eeccc2d7edfbaeeba810ae988632`, Persons `7907813428390eae88dc93c4f650fb287f49bc24`, Controls.Tests `77b5452e500436de8595319f0a1c77ca47ecd75b`. Прежние материалы R2 не менялись. Codex/main, общие компоненты, БД, публичные контракты, Launcher и посторонние каталоги не затрагивались.

- src/Kesco.App.Web.Persons `a400dc5c8e768dd4538dee079d5eb70194a9a705`
- tests/Clayzor.Lib.Web.Controls.Tests `da9af589f0e0ea675589c784e12315a965331f87`

B04-01 исправлен: печать исключает UnknownView, недоступные/пустые/загружаемые разделы, скрытые LinkText и `Дата@`; доступные и свёрнутые строки остаются. Пустое досье не печатается. JS гарантирует одну активную сессию и очистку root/class/listener при повторе, исключении и afterprint; старый callback не очищает новую сессию. Печать ClayGrid через iframe не перехвачена. B04-03 исправлен: 1→41/54 не переносит старый ContactText/OtherContact и UPDATE до ввода нет; параметры после ввода проверены. Сохранены 0→20/54 `personcontacttext`, черновики и фильтры. Refresh при типе 0 не требует страну. B04-04 получил 44 состояния полной матрицы геометрии, клики, Tab/resize и искусственное перекрытие как контрпример. B04-02 сохранён без изменений продукта.

Изоляция измеряет фактические guarded-обёртки по всем 10 транспортам, отклоняет null/чужой SqlConnection до Open, использует in-memory настройки и console logging. Postflight после Chrome: seal с `openConnectionsAtSeal`, 2 секунды наблюдения, forced close с `forcedConnectionCloses`, ещё 3 секунды снимков; поздние команды попадают в blockedTransports. Во всех девяти манифестов изоляция подтверждена, поздних нарушений нет.

Проверки Windows/.NET 10 Release: адресно **49/49**; итоговые Chrome **13/13** (12/13 общим запуском плюс отдельный PASS B04-04 после CDP screenshot timeout). Proof Failed→Passed для шести ключевых регрессий. Node **6/6**, UI 114/114, Node 54/54, .NET 14/14; scan `errors=0`, `review=12`. Release **0 ошибок**, 62 предупреждения. Полный небраузерный набор **4724/13/5**: прежние 11 Link/Natural и два дополнительных сбоя DynamicGridPrint/NetForm; изолированный повтор последних **3/3 PASS**. verify 63/219/1003 и 6/6, прежний REVIEW P30. Независимые субагенты проверили весь R3; все три замечания drain/transport закрыты повторным ревью.

Обезличенные R3 evidence: `evidence/browser04-r3/`, включая TRX до/после. `SHA256SUMS` содержит 40 сумм по staged canonical bytes, собственный SHA `e9d40afb11195c527119fcbd37555d96c167e6a4a68be0c29012817ca1cfb9f4`. Причина расхождения R2 TRX — нормализация CRLF/LF, XML 29/29 совпадает. Подробности в `evidence/Browser-04.md`.

Собственные хосты/Chrome остановлены. Пользовательские 5022/5024/5026 и чужие Launcher/BProjects/Residences сохранены. Merge, R6, IIS и развёртывание не выполнялись. VERIFIED остаётся за назначенной независимой приёмкой; следующий шаг — приёмка опубликованного gitlink. Локальные посторонние изменения не публикуются.


### Persons #168 R4 · Browser 04 R4 · Kimi · 29.12.2026 МСК

Goal выполнен на общей базе `05a36062bf3aba292f670df808f6752c4fa537f3` после шестого merge. Прежние наработки и материалы R2/R3 сохранены, самостоятельный merge не выполнялся. Опубликованы только ветки `kimi`:

- src/Clayzor.Lib.Web.Controls `d59770af8c7581f83f2b13d673e122fc39a81581`
- src/Kesco.App.Web.Persons `22771e6827bac072fb9aa4ae833a8c7cadb634c0`
- tests/Clayzor.Lib.Web.Controls.Tests `af8281dc63906b62191d255dd61846efb07bbb89`

B04-01: Props при Link=42 не раскрывает LinkText в DOM/PDF; после `afterprint` нет старого содержимого и listener. B04-03: черновики по записи/типу восстанавливают свои поля и телефон, UPDATE относится только к активной группе. B04-04: воспроизведён и исправлен невидимый keyboard focus команды поиска; правило ограничено commands в `ClaySearchPage`. B04-02: настоящий CDP Enter даёт ровно четыре события и одно открытие, продукт не менялся.

Изоляция: 9/9 DI, 11 guarded-транспортов, настройки только в памяти, seal отдельно от postflight, остановка собственного Chrome подтверждена PID и отсутствием процессов профиля. До mitigation четыре моих Chrome вызвали 4625 и lockout 00:06:06; PID установлены точно. Добавлен seeded Local State только disposable-профиля. Финальные 9/9 Chrome PASS за 00:21:17–00:23:44: 4625=0, 4740=0, cache=false/string во всех девяти, postflight=9/9, оставшихся тестовых процессов нет.

Проверки: Release 0 ошибок/98 предупреждений; targeted 26/26, isolation 9/9, contact 16/16, print 6/6, Chrome 9/9. Матрица B04-04: 48 direct, 44 resize, 68 проверенных DOM досье, 68 циклов поиска 30→15→30. Persons contract 114/114, Node 60/60, .NET 14/14; scan errors=0/review=0. Полный небраузерный набор 4823 passed/11 failed/3 skipped; все падения — прежние Link/Natural, новых групп нет. Три read-only ревью учтены, финальное новых дефектов не нашло.

Обезличенные доказательства и Security-сводка: `promts/Persons_Clayzor_Migration/evidence/browser04-r4/`, отчёт `evidence/Browser-04.md`, `SHA256SUMS` по canonical staged bytes. Исходники модулей сначала опубликованы в `kimi`, затем в суперпроекте закрепляются gitlink, сценарии R4, UI runner, отчёт и эта запись.

Собственные хосты и Chrome остановлены. `tools/Clayzor.Launcher` и неотслеживаемый `src/Kesco.App.Web.Docs.Vacation/` — посторонние изменения, в публикацию не входят. Реальные БД/записи, физическая печать, IIS, R6, merge и развёртывание не выполнялись. VERIFIED остаётся за независимой приёмкой. Следующий шаг — опубликовать итог в #157/#168 и ожидать приёмку по опубликованным SHA.


### Persons #168 R5 · Browser 04 R5 · Kimi · 29.12.2026 МСК

Goal R5 выполнен на R4 `e55cda6ec189ade418521e87cdcf5c1f3aee6797`, самостоятельный merge не выполнялся. Опубликованы модули в `kimi`: Persons `b459c77fe62f8e2a53f0db53fef19bd25638e110`, Controls `aeaa3a2abb4fa34990286c2bc6f150772df9db15`, Controls.Tests `a116bd50ba439f6f4d1a3a8d03f2b02eed9bb526`, затем Clayzor `ba5d65a0bb733a6624255f80a60da0d026a7cf91` с gitlink, сценариями и доказательствами.

Оба P1 B04-03 исправлены: черновики по конкретному типу, сброс после успешного чтения, preview по ContactTypeId команды. До 3 FAIL → после 3/3. UPDATE для 40/41 и 20/21 проверен отдельно, временная ошибка сохраняет скрытый ввод, успешный сброс не возвращает его. Печать получила cancel/DisposeAsync, очистку Caption Links/LinksEmpls и SPA A→B без A в DOM/PDF; до 2 FAIL → после 2/2, Node 7/7. Общий CSS R4 удалён, фокус находится только в Persons, Persons JS отделён от shared. B04-02 сохранён.

Изоляция: DI 10/10, process-stub 5/5, fail-closed инвентаризация и проверка PID/профиля перед kill, полное отслеживание HTTP+Execute* с Release. Один /postflight, строгие условия на последнем poll. Финальные 10/10 Chrome: 4625=0, 4740=0, cache/stop/postflight/pending подтверждены 10/10, процессов R5 нет. R4 материалы обезличены новым коммитом, включая найденный старый b0401-print-failure.json; история не переписана, старые версии остаются до e55cda6. R5 материалы обезличены тем же sanitizer.

Чистые сборки по отдельным worktree и gitlink: 05a36062 — Release 0/367, 4815/11/3; ba5d65a — Release 0/365, 4831/11/3. Имена 11 прежних падений Link/Natural совпадают, новых нет, пропуски 3, ранее нестабильные тесты PASS в обеих. Targeted 91/91, isolation+preview 12/12, Persons 66/66, shared 54/54, UI .NET 14/14, verify 63/219/1003, verify_tests 6/6. Три read-only ревью учтены.

Обезличенные доказательства: `promts/Persons_Clayzor_Migration/evidence/browser04-r5/`, R4 SHA256SUMS обновлён 29, R5 36. Проверка GitHub raw: R4 29/29, R5 36/36, исходники модулей 14/14. `tools/Clayzor.Launcher` и `src/Kesco.App.Web.Docs.Vacation/` сохранены вне публикации. Собственные хосты и Chrome остановлены. Merge, R6, IIS и развёртывание не выполнялись. Следующий шаг — итоговая сдача в #157/#168 и ожидание независимой приёмки.


### Persons #168 R6 · Browser 04 R6 · Kimi · 29.12.2026 МСК

Goal R6 выполнен на общей базе Clayzor `3849574250f5ed179e682c1d277c01dedfd3c8fa`. Оба P1 B04-03 предыдущего прохода не открывались. Опубликованы только ветки `kimi`: Persons `5d4df96e44dd564e1534797974895a86bdf6fb4e`, Controls.Tests `645b026b3673ef4a9ac3b58704601354411096d3`; Controls остаётся `aeaa3a2abb4fa34990286c2bc6f150772df9db15`. Codex, общие компоненты и следующий этап Persons не затрагивались.

B04-01: timestamp-фильтр не даёт позднему afterprint A очистить B, собственное событие B очищает сессию; Node 8/8. B04-02: настоящий CDP Enter и одно меню подтверждены, продукт не менялся. B04-03: синтетический перенос адресного индекса воспроизведён, но рабочая пара типов и раздельная семантика не подтверждены, а legacy использует общие адресные поля. Экспериментальное разделение и его assert отозваны, адресный риск остаётся OPEN до решения владельца; before/after TRX сохраняют историю эксперимента. Preview 21 вычисляется из текущих телефонных параметров и ContactTypeId. B04-04: Tab/Shift+Tab, outline и forced-colors проверены локально в Persons.

Безопасность процессов: 13/13 stub. Точный разбор `--user-data-dir`, повторная проверка PID/профиля, fail-closed инвентаризация, 255 всегда FAIL, 128 — исчезновение. Первый новый полный прогон был 9/10 из-за реального descendant 255 при пустом профиле; сбой сохранён. Добавлен штатный Browser.close собственного CDP-экземпляра с guarded taskkill резервом. Финал 10/10 за 09:53:18–09:55:50 +03: graceful close 10/10, taskkill/descendant stops отсутствуют, 4625=0, 4740=0, password cache/postflight/pending подтверждены 10/10, оставшихся тестовых процессов 0.

Проверки: targeted 94/94; Release 0 ошибок/99 предупреждений, в изменённых Contact-файлах предупреждений нет; Persons contract 114/114, Node 75/75, .NET 14/14; shared Node 54/54; scan errors=0/review=0; verify 63/219/1003 и verify_tests 11/11. Небраузерный набор 4833/11/5: 11 прежних Link/Natural, TelAsyncStateTests PASS. К трём прежним пропускам добавлены ClayFormHelpBrowserTests и ClayFieldComputedStyleBrowserTests из-за незаданного CLAYZOR_BROWSER; Chrome не запускался. Чужие фикстуры не менялись.

Read-only субагент сначала нашёл ранний b0401-print-failure.json и обходной `--allow-restored`. Все сценарии повторены, JSON получили уникальные runId и время выполнения; верификатор сопоставляет их с методом TRX, mtime и обход удалены, пути манифеста строгие. Финал `browser04-r6/`: EVIDENCE OK 10/10, manifest 33, sanitizer CLEAN; R5 дополнен до 37, R4 29. Последующее read-only ревью выявило недоказанную адресную семантику; эксперимент отозван, затронутые проверки и TRX повторены.

Отчёт — `promts/Persons_Clayzor_Migration/evidence/Browser-04.md`, доказательства — `browser04-r6/`. Публикация суперпроекта проверена: GitHub raw R4 29/29, R5 37/37, R6 33/33; исходники Persons 1/1 (после отзыва адресного эксперимента изменился только JS печати) и Controls.Tests 5/5, ветки и gitlink указывают на перечисленные SHA. `tools/Clayzor.Launcher` и `src/Kesco.App.Web.Docs.Vacation/` — чужие локальные изменения вне публикации. Merge, IIS, физическая печать и следующая миграция Persons не выполнялись. Следующий шаг — независимая приёмка опубликованного HEAD в #157/#168.

### Persons #168 R7 · Browser 04 R7 · Kimi · 29.12.2026 МСК

Goal R7 выполнен на базе Clayzor `8e9ecf03e2bf2be924dea8c95df8c32e2a1bd0f6`. Опубликованы только ветки `kimi`: Persons `241eba8fa313bbf31bcc6d3d26ea543127c3ded2`, Controls.Tests `a61d5506700044d9452138e8519d3725d48b832c`; Controls остаётся `aeaa3a2abb4fa34990286c2bc6f150772df9db15`. Принятые P1, preview 21, Enter и адресный OPEN сохранены. Codex, общие компоненты и следующий этап Persons не затрагивались.

R7-01: taskkill удалён, Browser.close сохранён, parser покрывает конец опций, дубли, префиксы и нормализацию; 19/19 stub с нулём kill. R7-02: HTTP/CDP/cleanup ограничены и отменяются, первичная ошибка и независимый postflight сохраняются при Kill/pipe/exit; runner 7/7, isolation 18/18. R7-03: single-flight печать с очередью последней HTML, A=1/B=2 при t=1/2/3 и все cleanup проверены 10/10. R7-04: одинаковая команда, Tab/Shift+Tab, Highlight/theme и отрицательные пробы сохранены в measured JSON. R7-05: verifier 19/19, runId в StdOut TRX, 210 шагов, строгий манифест и sanitizer.

Финальный Chrome 12:25:56–12:28:19 +03: 10/10 и 210 шагов, graceful close 10/10, taskkill отсутствует, 4625=0, 4740=0, postflight/pending и password cache 10/10, оставшихся процессов 0. EVIDENCE OK 10/10 manifest 35, sanitizer CLEAN. Первичный R6 9/10 найден и опубликован отдельно (4 файла); первичные R7 stub и browser 9/10 сохранены отдельно (5 файлов).

Проверки: targeted 100/100; Persons contract 114/114, Node 90/90, .NET 14/14; shared Node 54/54; Release 0 ошибок/99 предупреждений с разбиением R6 CS0162=2, NU1902=30, NU1903=166 по 198 вхождениям; общий набор 4839/11/5 с прежними падениями и пропусками; verify 63/219/1003 и verify_tests 19/19. Несколько read-only ревью закрыли контрпримеры, финальная сверка несоответствий не нашла. `tools/Clayzor.Launcher` и `src/Kesco.App.Web.Docs.Vacation/` сохранены вне публикации. Merge, IIS, физическая печать и следующая миграция Persons не выполнялись. Следующий шаг — независимая приёмка опубликованного HEAD в #157/#168.

### Persons #168 R8 · Browser 04 R8 · Kimi · 29.12.2026 МСК

Goal R8 выполнен на базе Clayzor `baf9977a4d05d11bededa74443b553c5857e1860`. Опубликованы только ветки `kimi`: Persons `a696482c5add6a17eae4c2afbfe1cf67574ad6e6`, Controls.Tests `f2793a7f4f0da63c5eb7d99df7b90fec26a4bc73`; Controls остаётся `aeaa3a2abb4fa34990286c2bc6f150772df9db15`. Принятые P1, preview 21, Enter и адресный OPEN сохранены. Codex, общие компоненты и следующий этап Persons не затрагивались.

R8-01: выход 0/close success/пустой профиль обязательны, 255 и close error FAIL; 21/21 stub. R8-02: первичная ошибка атомарно записывается до диагностики и сохраняется после Kill; cleanup/Kill/capture ограничены, зависимые шаги и профиль защищены, EBUSY FAIL; runner 15/15, isolation 21/21. R8-03: iframe на сеанс изолирует afterprint, late A и no-A проверены моделью 12/12 и Chrome, PDF B 2 страницы без A. R8-04: modifier Shift=8, четыре перехода, другая кнопка и цветовые негативные пробы проверены. R8-05: preflight/stages/runId/scenarioSha256 проверяются, verifier 25/25.

Финальный Chrome 13:38:45–13:41:09 +03: 10/10 и 231 шаг, graceful close 10/10, 4625=0, 4740=0, postflight/pending/password cache 10/10, оставшихся процессов 0. EVIDENCE OK 10/10 manifest 33, sanitizer CLEAN. Первичные R8 process/print/browser сбои сохранены отдельно в `browser04-r8-primary-failures/` (8 файлов).

Проверки: targeted 103/103; Persons contract 114/114, Node 101/101, .NET 14/14; shared Node 54/54; Release 0 ошибок/99 предупреждений с прежним разбиением; общий набор 4842/11/5 с прежними падениями и пропусками; verify 63/219/1003 и verify_tests 25/25. Внутренние ревью всех пунктов завершены, контрпримеры устранены. `tools/Clayzor.Launcher` и `src/Kesco.App.Web.Docs.Vacation/` сохранены вне публикации. Merge, IIS, физическая печать и следующая миграция Persons не выполнялись. Следующий шаг — независимая приёмка опубликованного HEAD в #157/#168.

### Persons #168 R9 · Browser 04 R9 · Kimi · 29.12.2026 МСК

Goal R9 выполнен на базе Clayzor `ec8c99d9485f34f7be23b280953b852298359f28`. Опубликованы Controls.Tests `6e8f3279787fe25772fe72237e34291e48dc193b`, Clayzor `908d365631857e506b4dabe5a5bd112601d983d5` и `27c744ce5afdce2a8e286266a57e3fc7c49322f3`; Persons `b2ad00d6cba6a1ba8bd1ebab79c188277e0a1fd8`, Controls `532b4755ffa6fa29331d6e9d32afed41b21fc75c`. Принятые P1, preview 21, Enter, PersonLinkValidAt/PersonSignType и адресный OPEN сохранены.

R8-05a: исходные Git-blob отказы enter/contact-empty повторены; R9 LF-сценарии, scenarioFile/runId/SHA и результаты согласованы, свежие копии autocrlf=true/false прошли. R8-01/05b: общая Node/Python матрица стадий/stop/completion, 40 наблюдений, final=last, chromeSignal=null и cleanupSkipped=[] обязательны. R8-02: primary/final/fallback разделены, delayed write/rename и повторный SIGTERM ограничены, query очищается, profile cleanup ждёт Local State, независимый postflight сохранён. R8-03a: PDF из клона активного B, rowHeight/viewportHeight и alive/completed проверены, класс не зависает. R8-04: четыре перехода, start/end, opacity, рамка и фон кнопки/панели проверены.

Финальный Chrome **10/10, 240 шагов**, 4 PDF; EVIDENCE OK **10/10, manifest 28**, sanitizer CLEAN. Targeted **103/103**, isolation **21/21**, UI **114/114 + Node 110/110 + .NET 14/14**, runner Node **27/27**, verify_tests **29/29**, verify 63/219/1003, scan 0/0. Read-only субагент после трёх проходов оставшихся дефектов R8 не нашёл; VERIFIED не присваивается.

Чистая копия `C:\CLAYZOR-KIMI\Clayzor-r9-clean`: Release **0 ошибок/477 предупреждений**; общий набор **5033 passed / 11 failed / 1 skipped**. Те же 11 Link/Natural и прежний StoreSoapContractTests.Framework, новых исходов нет; Audit059Link различается только CRLF/LF дампа. Подробности — `evidence/Browser-04.md`, `browser04-r9/`, первичные сбои — `browser04-r9-primary-failures/`.

Vacation сохранён на `9add70ff499d32c74f70921e84e1854bd713dfd4` при ожидаемом `9d5cc188955237e5b1c419c4c9814445ba5e080a` (behind 2, чистое дерево). Launcher сохранён на `6e1894d9b4b82a0fc42e02d58e69f07e2879c137` при целевом `cfe6456298a2abb5a952797176cee9d440e774f7` (ahead 3); локальный launcher.json не менялся, blob `4d93311fe5e131a10cbda9a97a4d4b010e8d3624` совпал с целевым. Оба gitlink не индексировались. Merge, IIS, физическая печать, Launcher-процессы и следующий этап Persons не выполнялись.


### Persons #168 R10 · Browser 04 R10 · Kimi · 29.12.2026 МСК

Goal R10 выполнен на базе Clayzor `021b74f7cb05bdb2ece753b94d11184bdf47d83e`. Опубликован Controls.Tests `33807717e7fa34ae60a6b3ffc9d485b66399e97d`; Persons `b2ad00d6cba6a1ba8bd1ebab79c188277e0a1fd8`, Controls `9294d66b87ef485796c64804da050faa3f540287`. Изменены только verifier, test runner/scenarios, профильные тесты и материалы R10. Продуктовый код, общие CSS/JS, ClayGrid/ClayTree, merge и следующий этап Persons не затрагивались.

R8-05a: внешний профиль и строгий scenarioFile до чтения, 10 исходных ложных PASS → 0; R8/R9 совместимость и обе копии autocrlf сохранены. R8-03a: completed только по afterprint активного B, canceled=uncertain/FAIL, поздний A отклонён, native deferred callback и PDF A4/40 строк проверены. R8-04: String.raw, прозрачные обёртки пропускаются, четыре рамки фона отклонены, различимый фокус сохранён. Оба `check.py proof` Failed→Passed подтверждены.

Проверки: Chrome **10/10, 255 шагов**, verifier `profile=r10 10/28`, sanitizer CLEAN; isolation 21/21; UI 114/114 + Node 119/119 + .NET 14/14; runner Node 32/32; verify_tests 39/39; Release 0 ошибок/106 предупреждений. Общая регрессия **5035/13/1**: прежние 11 Link/Natural с теми же причинами; новый CanceledReadKeepsTwoAcceptedSortColumns изолированно PASS, ResourcePageTests.ExtraUnitRoundTrip повторно FAIL. Первичные сбои и итог разделены в `browser04-r10-primary-failures/` и `browser04-r10/`.

Три независимых read-only ревью субагента завершены; все найденные контрпримеры устранены и перепроверены, VERIFIED не присваивается. Vacation сохранён на `9add70ff499d32c74f70921e84e1854bd713dfd4`, Launcher на `6e1894d9b4b82a0fc42e02d58e69f07e2879c137`; их gitlink и файлы не индексировались. Собственные хосты/Chrome остановлены, события 4625/4740=0. IIS, физическая печать, merge и следующий этап Persons не выполнялись. Следующее действие — зафиксировать gitlink и материалы R10 в Clayzor, проверить чистую копию и опубликовать итог #157/#168.


### Persons #168 R10 · чистая копия и окончательная отправка

Удалённая `kimi` после базы R10 ушла на `212cbec` (#173/#174). Первый push суперпроекта отклонён; merge/rebase/reset/stash не выполнялись. Коммит R10 перенесён в чистую worktree как `c6c6da5a6e03ae07543c67c7983b2fe67b193ea7`, все 19 gitlink совпадают. Controls.Tests удалённый `kimi` — `33807717e7fa34ae60a6b3ffc9d485b66399e97d`.

Чистая Release: 0 ошибок/372 предупреждения после обязательного restore. Общая регрессия **5036/12/1**: прежние 11 Link/Natural; новый `ColdConflict` 1 FAIL в общем наборе и 7/7 PASS изолированно, два предыдущих дополнительных сбоя прошли. Verifier `profile=r10 10/30`, sanitizer CLEAN, Python 39/39. Первичные 26 файлов. Итоговый SHA фиксируется после commit доказательств чистой копии и обычного push `HEAD:kimi`. Независимый VERIFIED и merge не выполняются.


### Persons #168 R11 · автономный verifier печати · 29.12.2026 МСК

Адресный Goal R11 выполнен на базе Clayzor `d8887a566fe982b5c8426db1d2eba595f9036a90`, Controls.Tests `33807717e7fa34ae60a6b3ffc9d485b66399e97d`. Изменены только `verify-browser04-evidence.py`, `verify_tests.py`, `Browser-04.md`, эта запись и новые `browser04-r11/`. Runner, сценарии, продуктовый код, подмодули и исторические пакеты не менялись. R8-05a/R8-04 не переоткрывались.

Исходные 37 подмен дали **25 ложных PASS**, после исправления — **0**. Сценарий теперь задаёт ожидаемые PDF-операции, ровно один результат и связанный `pdfEvidence`, обязательный файл и manifest. Для active B обязателен ровно один последующий `printCompletion` с шагом afterprint, baseline, окном B, событием, очисткой и `completed`. Отмена B остаётся `uncertain`.

Проверки: Python **44/44**; неизменённые R10 `10/30` и R9 `10/28`; архивный R8 Git-байты отклонён по enter/contact, CRLF-диагностика `10/33`; sanitizer CLEAN; `verify.py` 63/219/1003, прежний REVIEW P30. Chrome, .NET и общая регрессия по заданию не запускались. Независимый read-only субагент сначала нашёл fallback для R9: удалённые pdfName/step принимались как ожидаемые значения. После разделения строгого R10 и legacy R9, добавления проверок active B и cancelled step повторное ревью не выявило обходов; VERIFIED не присваивается. Merge, IIS, БД и следующий этап Persons не выполнялись. Следующее действие — адресный commit/push в `kimi`, чистая копия и итог #157/#168.


### Persons #168 R12 · порядок доказательств печати · 29.12.2026 МСК

Адресный Goal R12 выполнен на базе Clayzor `f1117dbaf81b27114acdcc61f159bc0b99916ecb`, Controls.Tests `33807717e7fa34ae60a6b3ffc9d485b66399e97d`. Изменены только `verify-browser04-evidence.py`, `verify_tests.py`, `Browser-04.md`, эта запись и новые `browser04-r12/`. Runner, сценарии, продуктовый код, подмодули и исторические пакеты не менялись. R8-05a/R8-04 не переоткрывались.

Независимый probe из #157 сначала дал `Cases 15, unexpected verdicts 5`, после исправления `Cases 15, unexpected verdicts 0`: **1 ACCEPT и 14 REJECT**. Результаты PDF связаны непосредственно со своим `action`, `printCompletion` — с первым `afterprint`. Полные `pdfStyle/printStyle` и `pdfEvidence/printEvidence` совпадают. Active B требует ровно один согласованный completion; cancelled остаётся `uncertain`. R9 сохраняет fallback, R10 требует поля явно. `PureWindowsPath` принимает оба разделителя.

Python **50/50** с конкретными причинами отказов и корректной отложенной моделью. Active B требует `completed=False`, отсутствие уже наступивших afterprint/cleanup и completion независимо от hold; отклоняются также отсутствующий/`null` `completed`. Неизменённые R9 `10/28`, R10 `10/30`; R8 Git-байты отклонён по enter/contact, CRLF-диагностика `10/33`. Sanitizer CLEAN, `verify.py` 63/219/1003, прежний REVIEW P30. Chrome, .NET и общая регрессия не запускались. Независимый read-only субагент после двух серий контрпримеров вернул финальный **PASS**; VERIFIED не присваивается. Merge, IIS, БД и следующий этап Persons не выполнялись. Следующее действие — адресный commit/push в `kimi`, чистая копия и итог #157/#168.
