# Persons · исправления независимого аудита #164

27.12.2026 МСК, Windows, .NET 10. [Задание](https://github.com/Postnn/Clayzor/issues/164), [исходные сценарии](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8119207226), [ответ исполнителя](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8120884120). [Сравнение с базой 2bfd789e2ab5f83edd6fa807b6e7b3321a400b71](https://github.com/Postnn/Clayzor/compare/2bfd789e2ab5f83edd6fa807b6e7b3321a400b71...f0075af47a7398c8f3542a6cd7a4eecee62e7e14). Исходники и тесты закреплены f0075af47a7398c8f3542a6cd7a4eecee62e7e14. Следом меняются только реестры и свидетельства.

Сохранены отдельно предшествующие локальные правки UI в Entities, Controls, Menu.Queries, Persons и Controls.Tests. Для сдачи из индексов проверенных kimi и закреплённых модулей получена изолированная раскладка под корнем этой копии. По 28 изменённым файлам модулей сверены blob, состав повторно сопоставлен с отправленной ревизией. В Controls, Menu.Queries, Users, DBSelect, Stores и INSERT_EmployeeReplacement изменений по #164 нет. Ранее запущенные процессы не перезапускались. Legacy Persons 20eb6b4fe7a410a3ae3350967151f177886db2a7 и Styles fddc5a2157cf906402c50731e84cfa537abd7dba.

| Пакет | Clayzor | Entities | Persons | Controls.Tests |
|---|---|---|---|---|
| PE-059/063 | 7ab4290d2e617f606fea12441cf003eda4e9d7c0 | 12d3d7ec1d00528d50c48f432a6e6e92ba621921 | b4bce52bd4c4cd3f9d35691661327aa1e3214ade | bddfd225929f493bd27e1418aa49f4f8dda0be89 |
| PE-064–066 и защита после Apply | 6547d5a289911f51e5192f0ba79fb36d36789632 | 1fde9fb482b24535706e1ef12361795d74757c68 | 4da830c841aee63ca9a7d5bb6e26c8720a24aa93 | 5f205e092c611398063d4c22b27363162790f286 |
| PE-067–069 | 27e36bb3cc7a3f8082ccd4a97ee04bd62a9798cf | 1fde9fb482b24535706e1ef12361795d74757c68 | 4f59278e2ffa3e9ee9939a70a5f6e5ae681f5317 | 2939b489cb43ce845c2f345cb194dd8dc96b8bee |
| PE-070–071 | f0075af47a7398c8f3542a6cd7a4eecee62e7e14 | 5cbc4a62ea845e92993d43071fff27fd119c14e4 | 51cdc89409cfa52a3f1b5e6479763865bdbde7bf | 037b5cc80dcec6fd3ca306c284ec564dbd306813 |

## Доказательства по ID

### PE-059 · FIXED локально, BLOCKED по ключу новой версии · P06-B E38 P28-B

Сброс через «Отмена» и таймаут −2 теряли ввод либо dirty во всех пяти формах. Сначала получить снимок для текущего владельца. При временной ошибке сохранить правку и возможность повторить. При отказе скрыть поля. Не повторять передачу и DML во время восстановления Apply.

[Изменения](https://github.com/Postnn/Kesco.App.Web.Persons/blob/51cdc89409cfa52a3f1b5e6479763865bdbde7bf/Components/Pages/Requisites.razor) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/JuridicalFormR2Tests.cs). Audit059Requisites, Juridical, Natural, Link, Contact, Revoked, AppliedOnce. 7/7. Отдельно проверены переходы редакторов и K9.

### PE-063 · FIXED · P21-B P21-C E47

ФЛ и ЮЛ без ролей передавали [] или [9] вместо [4], либо [4,9]. Запускался InsUpd. Выбор и снятие доступны с ролями 11/12. Перед транзакцией проверяется свежая личность. Без роли допускается только исходный сотрудник, недопустимый состав отклонён до DS_person. Массовое изменение и «Личное» сохранены.

[Изменения](https://github.com/Postnn/Clayzor.Lib.Entities/blob/5cbc4a62ea845e92993d43071fff27fd119c14e4/Persons/PersonCompositeSaveData.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonCompositeSaveTests.cs). Audit063Responsible, RoleRevoked, Natural, Juridical. 17/17, включая каждую роль отдельно.

### PE-064 · FIXED · P30-A P34-B

Чужая строка и порог 3 при снижении доступа до 2 допускали редактирование. Прямой вход подставлял true. SELECT, UPDATE и DELETE учитывают вид и проверенность владельца и однозначную секцию Contacts. Исключение фактического автора с уровнем чтения действует только на изменение. После отзыва и таймаута предпросмотра старые команды скрыты.

[Изменения](https://github.com/Postnn/Clayzor.Lib.Entities/blob/5cbc4a62ea845e92993d43071fff27fd119c14e4/SQLQueries.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/Issue159R2ContactRemainingTests.cs). Audit064Direct, Threshold, RevokedBeforePreview. 12/12. TSql100Parser и модель параметров. Фактический SQL отдельно.

### PE-065 · FIXED · P34-B E52

Контакт 13 связи 5 без idclient получал 42 вместо родителя 7. При очистке без контекста и с явным 7 передаются PersonId=ContextPersonId=7, тип 1. Для явного 42 оба ключа 42, тип 2. PersonLinkId пуст. Посторонний 99 отклонён. Условия SELECT исключают неоднозначную связь. При входе из досье сохраняется idclient.

[Изменения](https://github.com/Postnn/Clayzor.Lib.Entities/blob/5cbc4a62ea845e92993d43071fff27fd119c14e4/SQLQueries.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/ContactFormR2Tests.cs). Audit065Detach, ForeignContext. 4/4. Проверены событие ValueChanged и параметры UPDATE, обе стороны PE-022.

### PE-066 · FIXED · P26-B P26-C P28-A

После параллельной правки редактор Б отправлял старое пустое банковское поле при правке примечания, включая повтор после предупреждения. В той же транзакции сравниваются БИК, SWIFT, КорСчет и БИКРКЦ с независимым исходным снимком. При конфликте InsUpd не вызывается повторно, ввод сохранён. Подтверждённая и отменённая очистка различаются.

[Изменения](https://github.com/Postnn/Clayzor.Lib.Entities/blob/5cbc4a62ea845e92993d43071fff27fd119c14e4/Persons/PersonCardSaveData.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/JuridicalFormR2Tests.cs). Audit066BankConflict, Clear. 7/7. Аргументы всех четырёх полей и число вызовов. Реальный триггер не проверялся.

### PE-067 · FIXED · P15-A P15-B

У шаблонов с id или ID, устаревшим return и MVC клиент Stores отвергал адрес. В ссылке внешнего редактора один ключ строки, одна секция и новый канал items. Сохранены personId, idclient, clid, кириллица и амперсанд. Маршрут печати отдельно.

[Изменения](https://github.com/Postnn/Kesco.App.Web.Persons/blob/51cdc89409cfa52a3f1b5e6479763865bdbde7bf/Services/PersonDossierLink.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonDossierP15Tests.cs). Audit067Keys 3/3 на двух строках 101 и 201. StoreCardEntry.Parse и StoreEditor.

### PE-068 · FIXED · P15-B

Принимались чужой ID, чужая секция, дубли полей и массив. Занятое чтение оставляло прежние данные. Проверены владелец, операция, тип и адрес редактора, строка и секция при наличии. Подтверждение доставки отделено от обновления. При занятости делается новое чтение, при SQL-ошибке доступен повтор без второго DML.

[Изменения](https://github.com/Postnn/Kesco.App.Web.Persons/blob/51cdc89409cfa52a3f1b5e6479763865bdbde7bf/Components/PersonDossierSections.razor) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonDossierP15Tests.cs). Audit068Invalid, Busy, StoreEditorAndReadRetry, OwnerAndRevocation, ReplacedSection. 9/9. Реальный компонент StoreEditor в bUnit с моделью JS, один вызов записи, повтор ACK и отзыв прав.

### PE-069 · FIXED · P32-B

После удаления 55 в Browse оставался Link.aspx?id=55. После одного WhatDo=2 ввод убран, переход с заменой URL к Dossier.aspx?id=8 по исходному потомку. Остальные режимы доставки сохранены.

[Изменения](https://github.com/Postnn/Kesco.App.Web.Persons/blob/51cdc89409cfa52a3f1b5e6479763865bdbde7bf/Components/Pages/Link.razor) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonLinkFormTests.cs). Audit069Exit 1/1, смежный R28DeleteRetriesOnlyDelivery.

### PE-070 · FIXED · P41-A P41-B S01-A S02-A S03-A S14-A

Синтетический успех клиента скрывал soap:Client для header=А & Б. До отказа выполнялись чтения DS_user. Реальный wsdirect через потоки и HandleAsync, ответ разбирает тот же клиент. Четыре допустимых входа приняты. Четыре неоднозначных отклонены до SQL, HTTP 500, soap:Client, ошибка клиента 23. Разделитель параметров не трактуется как часть заголовка.

[Изменения](https://github.com/Postnn/Kesco.App.Web.Persons/blob/51cdc89409cfa52a3f1b5e6479763865bdbde7bf/Services/PersonSoapAdapter.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonSoapTests.cs). Audit070Client 8/8. Search, SearchBIK, SearchSWIFT, RW_Search. Отдельная модель сигнатур 16/16.

### PE-071 · FIXED · S09-A S09-B S16-A S16-B S16-C

Старые проверки пропускали смещение даты 28.02 и возврат адреса без форматирования. Различимые строки ФЛ и ЮЛ 28 и 29 февраля 2024, семь полей, RU/Lat, отсутствие версии, отсутствие лица, пересечение. Contact и веб-предпросмотр имеют разные ответы и параметры. Две тестовые подмены пойманы пятью падениями, затем удалены.

[Изменения](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonSoapTests.cs) · [Тесты](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/037b5cc80dcec6fd3ca306c284ec564dbd306813/PersonSoapTests.cs). Audit071InfoBoundary 8/8 и Address 3/3. Реальные JOIN и функции БД остаются BLOCKED.

## Исходники и последствия

* PE-059. Правило P06-B и текущий контракт ClayEditorToolbar имеют приоритет для сброса. Отказ чтения того же объекта при −2 повторён через «Отмена» и «Отменить мои изменения и загрузить из БД» на отрендерованных контролах. В Natural и Link сохранён dirty, на остальных сохранены поля. При ошибке после Apply запрещена повторная доставка до чтения. Отзыв и смена объекта исключают прежний ввод. Для новой исторической версии P28-B остаётся IMPLEMENTED. Нужен контракт возврата номера версии, затем на изолированной среде проверить чтение правильной версии и отсутствие второй записи.
* PE-063. Views/Natural/Index.cshtml 393,422 и Juridical/Index.cshtml 243,265 ограничивают выбор ролями 11/12. Для создаваемого лица пока нет персональной области. При переданном составе без роли разрешён ровно один текущий сотрудник из Employee. При отсутствии команды назначения сохранён прежний контракт. Проверки открытой и отозванной роли разделены.
* PE-064/065. Views/Dossier/Contacts.cshtml 79, Models/Dossier/DossierViewModel.cs 142–147, Models/Contact/ViewModel.cs 174–188. Порог получен из ПунктыМенюЛиц по виду фактического владельца, при отсутствии однозначной секции пороговая ветка закрыта. В условии UPDATE используются текущие поля БД. Проверены шаблон SQL, грамматика 2008 R2 и параметры, а не работа движка. На отдельном стенде воспроизвести 3→2 при неизменном ChangedAt, смену Verified и попытку удаления автором. Сверить сторону связи 1 при обоих входах, нулевой, посторонней и недоступной стороне.
* PE-066. Controllers/JuridicalController.cs 213–219 и параметры InsUpd. Снимок внутренних полей сохраняется при копировании и не добавляется в параметры процедуры. В тесте второе окно моделируется изменением результата заблокированного SELECT. Нужны две настоящие транзакции для проверки условий блокировки.
* PE-067–069. Models/Dossier/DossierSectionExtensions.cs 45, Views/Link/Index.cshtml 58–72, StoreParameters и StoreDelivery. Подтверждение относится к одному принятому результату. Сбой чтения не отменяет состоявшуюся запись. StoreEditor работает на модели с подменой JS и контекста окна. Подтвердить разрешённый origin и адрес для каждого внешнего клиента, отдельно CertificateNP и реальную навигацию при удалении.
* PE-070. Styles/script.js 4878–5028, srv.asmx.cs 123,319,396,871. Амперсанд разделяет параметры. XML-экранирование не превращает его в литерал внутри значения. Для поиска использованы header=А Б&footer=Ещё, для банков personcheck=1&persontype=1. Литерал проверен в searchText и в повторно разобранной строке XML. Запрос от wsdirect проходит в HandleAsync. В ответный DOM попадают статус, имена с префиксом и текст из фактической XML-оболочки. Маршрут не публиковался.
* PE-071. srv.asmx.cs 637–677 и 1049–1063. Модель отбирает данные по переданному дню на полуоткрытом интервале. Отдельно проверены оба LEFT JOIN, CASE по типу и значения параметров. На стенде нужно сверить реальный JOIN и значения fn_Контакт и fn_Лица_ФормированиеКонтакта с теми же данными, включая 001234 и пустые части.

## Команды и результаты

Запуск из корня проверенного состава. Для клиентской проверки нужен Node и дерево legacy, путь по умолчанию C:/CLAYZOR_LEGACY. Для xUnit путь можно задать переменной CLAYZOR_LEGACY.

```powershell
dotnet build Clayzor.sln -c Release --no-restore -v:q
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName~Audit0|FullyQualifiedName~PersonSoapTests.Address'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter '(FullyQualifiedName~Person|FullyQualifiedName~Juridical|FullyQualifiedName~Contact|FullyQualifiedName~Natural|FullyQualifiedName~Requisites|FullyQualifiedName~Issue159|FullyQualifiedName~Issue147|FullyQualifiedName~EmployeeDetails|FullyQualifiedName~Workplace|FullyQualifiedName~UserFilling|FullyQualifiedName~UsersDialog|FullyQualifiedName~UsersAccess|FullyQualifiedName~EmployeeReplacement|FullyQualifiedName~ClayEditorToolbar|FullyQualifiedName~Store150)&FullyQualifiedName!~Browser'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter '(FullyQualifiedName~Store|FullyQualifiedName~User|FullyQualifiedName~DBSelect|FullyQualifiedName~Employee|FullyQualifiedName~Workplace)&FullyQualifiedName!~Browser'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName!~Browser'
python -X utf8 tests/Clayzor.Lib.Web.Controls.Tests/PersonSoapP41.py C:/CLAYZOR_LEGACY
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName~PersonSoapTests'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName~TelAsyncStateTests.InternalNavigation_ConfirmedDraftAndPendingNavigates'
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile persons --dotnet
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile users --dotnet
node promts/Persons_Clayzor_Migration/evidence/replay.cjs C:/CLAYZOR_LEGACY/Kesco.App.Web.Mvc.Persons
python -X utf8 -B promts/Persons_Clayzor_Migration/rollback.py
python -X utf8 -B promts/Persons_Clayzor_Migration/verify.py
python -X utf8 -B promts/Persons_Clayzor_Migration/verify_tests.py
python -X utf8 -B .agents/skills/clayzor-acceptance/scripts/check.py audit promts/Persons_Clayzor_Migration
```

* База. Сборка с восстановлением и -p:NuGetAudit=false, 256 предупреждений, 0 ошибок. Без Browser 4493 успешно и один пропуск. Финальная сборка без повторного восстановления 7 предупреждений и 0 ошибок. Числа предупреждений относятся к разным объёмам сборки. Изолированный профиль 1050/1050, потребители 816 успешно и один пропуск. Адресно 79/79. Все эти наборы пересекаются.
* Первый общий запуск на исправленном составе дал код 1. Прошли 4568, один пропуск, TelAsyncStateTests.InternalNavigation_ConfirmedDraftAndPendingNavigates на строке 591 ожидал /next, остался URL Tel. Отдельно 1/1 и повтор на тех же DLL 4569 успешно, 0 падений, один пропуск StoreSoapContractTests.Framework, нет внешней сборки и STORES160_CLIENT. Сбой Tel остаётся наблюдением вне задания. Локальная копия с предшествующим UI дополнительно собрана без ошибок, профиль 1068/1068. Этот состав не публиковался.
* UI 1.2 Persons 114 проверок структуры и 14 тестов, Users 20 и 9, Node 54/54. Команда scan по явным путям изменений распознала 26 файлов, 0 ошибок и две ручные проверки UI04. Реальный фокус после ответа в Juridical и Requisites остаётся на браузерный стенд. Replay воспроизвёл старые JS01–10. Модель rollback прошла 63 маршрута и три сценария.
* SOAP 111/111. Отдельно Python с Node сверил 16/16 синтетических контрактов. Действительный двусторонний проход через адаптер выполнен для четырёх методов, по два исхода на метод. Внешние SQL, функции, триггеры, транспорт, WSDL и роли Windows не подтверждены. Q01/Q02 остаются BLOCKED.

## История отказов и повторов

Прогоны до исправления и промежуточные регрессии с падениями возвращали 1. Успешные повторы вернули 0. Необработанных результатов сборки и тестов нет.

* Audit059 сначала 5 падений из 5. Исправлена промежуточная ошибка компиляции Requisites. Затем 108/108. После расширения защиты один отказ R26ResetAndStayClearsSavedResult из 110. Разделены сброс после потери подтверждения и перечитывание Apply, затем 110/110.
* Audit063 сначала 8 отказов, включая некорректную фикстуру ЮЛ без периода. После задания периода 10 из 16 ожидаемо упали, 6 разрешённых прошли. Девять старых сценариев Natural после серверного ограничения получали запись справочника страны вместо повторного Employee. Убраны лишние ответы, добавлены роли для разрешённого выбора, сохранены проверки DML. Затем 174/174.
* PE-064/065 до изменения 9 отказов из 14. После 275/275. PE-066 до изменения 5 отказов и две успешные проверки очистки. Далее 325/325. Независимая сверка выявила старые права при таймауте предпросмотра, один отказ из четырёх. После исправления 327/327.
* PE-067–069 воспроизведены девять отказов, затем 144/144. Дополнительно подтверждён ложный Accepted после смены вида секции, затем 145/145.
* PE-070 до исправления четыре корректных входа прошли и четыре ошибочных выполнили лишние чтения DS_user. PE-071 проверен временной подменой дня 20240228 на следующий и заменой ответа Contact на входной адрес. Прежние проверки на этой версии дали 103/103, новые выявили пять ошибок при 106 успешных. Подмены удалены, адаптер сверён с сохранённым оригиналом, после восстановления два прогона 111/111.

Три субагента только читали legacy, код и тесты и перепроверили адресные изменения. Выводы по правам, доставке и SOAP сверены основным исполнителем. Независимая приёмка остаётся за #149. Интеграционные расхождения с main не разрешались.

## Реестры и внешние ограничения

Проверка verify.py завершилась с кодом 0, 63 задания, 219 строк, 1003 внутренние ссылки. verify_tests.py 6/6. Формальный audit вернул 1 из-за единственного REVIEW по P30 в Interfaces.csv. Метаданные КонтактыАктуальность недоступны, подтверждение автора и повторной записи остаётся BLOCKED. Это отдельный вопрос от доступа к изменению контактов. P06-B переведён из исторического PASS в IMPLEMENTED по границе изолированных проверок. В Checks.csv теперь 127 IMPLEMENTED, 63 PASS, 29 BLOCKED, включая отдельные E-сценарии. Внешняя приёмка и переключение не проводились.
