# Persons · GOAL 02 · итог разработки 27.12.2026

Ветка kimi. [База и проверенный состав](https://github.com/Postnn/Clayzor/compare/7fd0a480e9e0480ccab76a996930c783cfcc921b...9f78c1c38b12fc09adf6dad40a5e1c1496cfe71b). H3 принят на 670af0537e61d5a7abc39564f7a457a4f69df67a. Проверка после Q02 охватила весь Persons на 6b3fc507f13ff7cb300cb8868b03b79aafce31b4. [Список #157](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8104103382), [39 адресных результатов](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8105323739), [заключительные четыре](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8106466233). В этих записях даны сценарии до и после, команды, ссылки на исходники и тесты. 42 FIXED в указанном объёме. PE-059 частично BLOCKED. Независимая приёмка #149 впереди.

## Охват

[Progress](../Progress.csv) содержит 61 IMPLEMENTED и два BLOCKED. В очереди #162 реализованы P17, P38–P41, S01–S16, P16, P18 и P44. Q01 и Q02 подготовлены в доступной части. [Checks](../Checks.csv) разделяет 163 адресных критерия (63 PASS, 94 IMPLEMENTED, 6 BLOCKED) и 56 сквозных сценариев (1 PASS, 32 IMPLEMENTED, 23 BLOCKED). В составе 163 уже учтены 59 из #162 (6 PASS, 47 IMPLEMENTED, 6 BLOCKED). PASS ограничен условиями строки и исходного свидетельства. Наличие успешно выполненного метода в строке E подтверждает только указанную часть. Для E40 и E41 применены отдельные модели. Исторические результаты оставлены на исходных версиях в [Q01](Q01_Coverage.md). [Interfaces](../Interfaces.csv) содержит 51 запись, 19 BLOCKED. [План](Q02_Rollback.md) и [маршруты](../Rollback.csv) не разрешают переключение.

## Итоговые команды из корня

```powershell
dotnet build Clayzor.sln -c Release --no-restore -v:q
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName!~Browser'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter '(FullyQualifiedName~Person|FullyQualifiedName~Juridical|FullyQualifiedName~Contact|FullyQualifiedName~Natural|FullyQualifiedName~Requisites|FullyQualifiedName~Issue159|FullyQualifiedName~Issue147|FullyQualifiedName~EmployeeDetails|FullyQualifiedName~Workplace|FullyQualifiedName~UserFilling|FullyQualifiedName~UsersDialog|FullyQualifiedName~UsersAccess|FullyQualifiedName~EmployeeReplacement|FullyQualifiedName~ClayEditorToolbar|FullyQualifiedName~Store150)&FullyQualifiedName!~Browser'
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile persons --dotnet
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile users --dotnet
node promts/Persons_Clayzor_Migration/evidence/replay.cjs C:/CLAYZOR_LEGACY/Kesco.App.Web.Mvc.Persons
python -X utf8 tests/Clayzor.Lib.Web.Controls.Tests/PersonSoapP41.py C:/CLAYZOR_LEGACY
python -X utf8 -B promts/Persons_Clayzor_Migration/rollback.py
```

Команды завершились с кодом 0. Release .NET 10 дал 0 ошибок, 253 предупреждения, в том числе о пакетах OpenMcdf, ImageSharp, Pkcs и YamlDotNet. Общий прогон 4493 успешно, 0 падений, 1 пропуск StoreSoapContractTests.Framework (Stores160/StoreSoapContractTests.cs, нужен внешний STORES160_CLIENT). Профиль 974/974 входит в общий. UI 1.2 Persons 114 проверок и 14 тестов, Users 20 и 9, общий набор Node 54/54. Числа пересекаются. JS01–10 воспроизведены на старом клиенте. Для JS06 добавлен Pe062LateHistoryThenExpand, для JS07 Pe047WaitForInsert. Для JS01–02 открыта полнота повторного ввода через UI. SOAP 16/16 на исходном синхронном клиенте с моделями HTTP и XML. Откат проверен по 63 строкам и трём изолированным сценариям.

Два сбоя H2 (R22NewCardPeriodOverridesCancelledChoice и Pe014RequisitesInflightDeleteDoesNotReturnOrBlockAnotherCard) не повторились в начале H3 при 4259 успешных и одном пропуске. В Q01 среди 4405 успешных был отказ PE-032 и тот же пропуск. Отдельно сценарий проходил. Исправлено ожидание диалога и канала, пять парных повторов PE-006/032 прошли. При переходе на общую панель сначала падали 5 новых сценариев, затем 30 старых проверок. Обновлены команды OK, возврат после потери подтверждения и подготовка изменённых форм, устранены ошибки сброса и обновления состояния. Адресно 169/169. В rev1full 4492 успешных, пропуск и одно падение DossierHandlesDeletion при перечислении изменяемой коллекции bUnit. Изолированно прошло. После проверки по конкретному идентификатору JS в rev2full и на опубликованном составе по 4493 успешных с одним пропуском. Сверены последние сохранённые при проверках Git blob для 72 путей.

## Наблюдения и границы

* [P39](P39_Delete.md) на синтетическом DS_user проверяет −1, [0] и [42], согласие, очистку и смену владельца. PE-060 добавил два раздельных просмотра без команд и повтор при актуальной ошибке. Проверены поздний отказ и следующий выбор. Исполнение удаления отключено при штатной регистрации. Для E36 нужен разрешённый стенд с контролем зависимостей и ссылок.
* [P40](P40_Entries.md), [P41](P41_Soap.md), [S01–05](S01-S05.md), [S06–16](S06-S16.md). Проверены отдельные пути версии, ответа и секции. Для PE-051 доказаны CLID 1/8 и параметры URL. Получателю Users нужно подтвердить действие UserOur и UserStaffMembers. PersonSoapAdapter проверен в памяти. Сохранён действующий srv.asmx. Нужны клиентские адреса, живые WSDL, роли, точные ответы и ошибки на одинаковом наборе, затем пробный возврат адреса у одного клиента.
* [P16 и P18](P16-P18.md), [P44](P44_Contacts.md). Владельцам DS_Buh и отчёта проверить видимость суммы и ссылки под двумя ролями. Реальные отчёты и 1С не открывались. Для архива, DocView, звонка и отправки подтверждены только доступные имитаторы и параметры. Не подключать исполнителя без подтверждения клиента и номера.
* [P36](P36_Employee.md), P37, P45. Проверены профили команд EmployeeDetails, повторная доставка места в досье и изменение замещения после создания. Владельцам Users и БД проверить на разрешённых изолированных данных тип места, триггер и возвращаемый ключ замещения, даты и историю. Метаданные КонтактыАктуальность не видны. Для P30 проверить автора, время и повтор.
* P28-B остаётся IMPLEMENTED. PE-059 затрагивает Apply после добавления исторической версии. RETURN при WhatDo=1 сообщает код лица. Для перехода к конкретной версии нужен её достоверный ключ от владельца контракта. Повтор записи исключён, показан путь через досье. Подставлять ID лица как ID версии нельзя. Нужна проверка на изолированном стенде с двумя версиями, перечитыванием созданной версии и контролем одной записи. Схема и процедуры не менялись.
* Статический scan по 94 изменённым файлам четырёх модулей дал 0 ошибок и 12 REVIEW. UI23 Card требует исключить дублирование действий при открытом периоде. UI12 Dossier касается локального оформления печати. UI26 и UI24 Home требуют проверить следующую команду во время поиска, доступность строк 5/8 и уменьшение выдачи. UI04 Home, Juridical, Requisites требует проверить приоритет фокуса после валидации. Пять UI07 в EmployeeDetails относятся к полям чтения. Необходимы две темы, ширины 320–480 и 1920, клавиатура и многостраничная печать. Для окон проверить доставку, закрытие, потерю ACK и reconnect с двумя владельцами. Фактическая геометрия открыта.
* Основной исполнитель сверял результаты трёх проверок только для чтения по legacy, потребителям и общим API, включая P39 и SOAP. Окна подменялись в bUnit и Node, подключения в тестах синтетические. Изменения Entities касаются SQLQueries, PersonAccessData, PersonTypeWriteData, PersonLookupSelectionData, ResponsibleEmployeeWriteData, сохранения карточек и контактов, EmployeeWorkplace и EmployeeReplacement. Прежние сигнатуры и глобальный HowSearch сохранены. Затронутые потребители Persons, Users, DBSelect и Stores проверены доступными наборами, развёрнутые бинарные клиенты не запускались. Controls, DBSelect, Stores и Grid/Tree не менялись.

## Gitlink проверенного кода 9f78c1c38b12fc09adf6dad40a5e1c1496cfe71b

```text
160000 commit a0673cc50d408bac0e8a426dce9c343d992ce737	src/Clayzor.App.Web.MedicalTests
160000 commit 786fed7a55d7fbf7d8515dac0b90c91a13ca1879	src/Clayzor.Lib.DALC
160000 commit 06890963f27d36732062a8fcdc9f1ffa1f35ed41	src/Clayzor.Lib.Entities
160000 commit 077eb45b2ad0f67e77e6b6bfbb518dee03528d22	src/Clayzor.Lib.Web.Controls
160000 commit abf8807c0798e9315cbae2bf20045d6e41e19db1	src/Clayzor.Lib.Web.DBSelect
160000 commit 618fc1ccd1dcc800accf7e4daf7180ae33dd7150	src/Clayzor.Lib.Web.Menu.Queries
160000 commit 80d8cd3c487654589560f85d86d91a570490414c	src/Clayzor.Lib.Web.Settings
160000 commit 7bbbd77c39ba8a7c2ae9fc1347e2a06c5ad751d8	src/Kesco.App.Web.Inventory
160000 commit 7687f56c077b3740c71eb331158906944c506789	src/Kesco.App.Web.Locations
160000 commit 4b2354dad2ae84a0bc601d7fbcb68661fe951710	src/Kesco.App.Web.Persons
160000 commit ca180bc780b3f881dd1f3d13b98fd14c6bbb6aa4	src/Kesco.App.Web.Resources
160000 commit ed498686ce01066f75fd436117682fd27fece0d7	src/Kesco.App.Web.Stores
160000 commit 302772de0e18076a2a82dd3582766089e77d1250	src/Kesco.App.Web.Themes
160000 commit 0651c5ffbcaf3938596211fa1206804b795b97f3	src/Kesco.App.Web.Users
160000 commit 1f2362b66148719f5b0e1525161fbfb9f1101ef3	tests/Clayzor.Lib.Web.Controls.Tests
160000 commit 6e1894d9b4b82a0fc42e02d58e69f07e2879c137	tools/Clayzor.Launcher
```

## Связность пакета

Из корня проверены скрипты пакета verify.py (63 задания, 219 строк, 1003 внутренние ссылки) и verify_tests.py (6/6), код 0. Из корня команда `python -X utf8 -B .agents/skills/clayzor-acceptance/scripts/check.py audit promts/Persons_Clayzor_Migration` вернула 1. Единственный REVIEW относится к BLOCKED P30 в Interfaces.csv. Невидимый объект КонтактыАктуальность не позволяет подтвердить автора и повтор записи. Блокировка сохранена.
