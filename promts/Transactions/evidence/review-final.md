# TX14 — независимое ревью рабочего дерева

Отдельный read-only субагент восстановил ожидания из задания/legacy до чтения выводов разработчика. Проверен весь dirty diff модулей и тестов; Git/файлы ревьюером не изменялись. Первый Release `build/goal-175/release-before-review.log`: 0 ошибок, 405 предупреждений; итоговый `release-final.log` после всех исправлений даёт 0 ошибок и 361 предупреждение при инкрементальном прогоне (полный предыдущий — 405). Общие Controls/ClayGrid/ClayTree и схема БД не изменены. После исправлений профиль Transactions — 150/150 PASS, Node TransactionsEditor — 2/2 PASS.

| ID | Подтверждённое замечание | Состояние |
|---|---|---|
| R01 | Проектные фильтры использовали cached Employee и не проверяли `CanUseProjects` | Исправлено: FreshUser на Read/Distinct/Export + `TransactionProjectGuard`; UI скрывает проектные поля/редактор. Тесты guard + полный профиль 134/134 |
| R02 | Отрицание несуществующего/недоступного поддерева могло вернуть все непустые проекты | Исправлено: корни проверяются через `ProjectDirectory`; повторный проход нашёл пропущенный `OtherProject` в CrossProjects, теперь проверяются оба корня. Отдельный тест требует FormatException при недоступном втором корне |
| R03 | Store resource: неверное направление иерархии и Currency вместо ResourceId | Исправлено: ResourceId включая 0 во всех группах; store resource является предком/равен выбранному; SQL assertion и scope 2 кейса |
| R04 | Quantity допускает более 4 знаков при SQL money и точном SameBusiness | Исправлено без молчаливого округления: precision 4 и FormatException до DML для Amount/AmountRub/Quantity; тест доказывает ноль команд |
| R05 | GroupId lookup использует −1/−2/−3 вместо 1/2/3 | Исправлено: lookup values 1/2/3; компонентный тест проверяет фактические options |
| R06 | Equals/NotEquals/<= даты и ru-RU parsing | Исправлено: Equals=[day,next), NotEquals=<day OR >=next, <= заменяется <next; ru-RU до invariant; тест 01.02.2026 |
| R07 | `_gridKey++` рассинхронизирует filter/sort/group/pageSize | Исправлено: единый RecreateGrid копирует полный Snapshot, page size и search text; тест покрывает фильтр/сортировку/группы/страницу |
| R08 | `CaptureColumnOrder` теряет grouped columns и портит профиль | Исправлено: полный порядок + visible/grouped/hidden метаданные; настоящий ClayGrid сохраняет Дату при группировке; адресные 23/23 |
| R09 | `PaymentTypes` не подключён к начальному FinOp flow | Исправлено и повторно проверено: контекст использует Person1/Person2, а не By/Actual; дубликат подтверждается до выбора типа; диалог только при первом входе, не при ChangeDocument. bUnit docID=2066 выбирает тип 6 без DML/autosave, отказ дубликата не открывает выбор |
| R10 | Нет результата вызывающему окну и refresh Search после Save/Delete | Исправлено: callback ID через ClayDialogResult, Search registerRefresh + Open refreshRegistrationId, отдельные pending/retry без DML. Повторный проход нашёл потерю ключей при новом ID; теперь `_entry with` сохраняет контекст. Тест самого Write подтверждает finish+refresh после commit и один UPDATE в ветках Saved и ReadFailed; предупреждение ReadFailed после доставки сохраняется. Реальные окна/DML остаются открытыми |
| R11 | Read-only тип не показывает текущее значение вне writable групп | Исправлено: ApplyType оставляет текущий тип в списке, остальные ограничены writable группами; тест подтверждает Реализация=12 |
| R12 | Extraction не восстанавливает профиль 67 и теряет списки при навигации | Частично исправлено: реальный NavigationLock подтверждает «Остаться»=false и «Перейти»=true через NotifyLocationChangingAsync, список сохраняется; навигационный тест 2/2 PASS. Профиль 67 остаётся открытым: хранилище и контракт не найдены |
| R13 | Числовые фильтры лиц/складов/сотрудников без подписей; TransactionCell без ссылок; mixed-currency parent totals | Частично исправлено: 4 role links + unavailable omission, раздельные валюты и отсутствие хвостового разделителя покрыты тестами. Подписи/CLID в стандартных фильтрах остаются открытыми |
| R14 | Launcher docview bool=true не соответствует parser docview=yes | Исправлено: enum options=[yes]; CLI open --url-only выдал docview=yes; validate без warnings; scan не содержит findings Transactions |

После первого ревью из меню дополнительных условий удалены дубли банковских признаков: остались только штатные Boolean-колонки `BankBefore/BankAfter`. `filter-map.md` исправлен по фактическому коду: contextual selects и InDoc composer не реализованы; InDoc собирается вручную из штатных листов, открытый lookup относится к R13.

Третий независимый проход подтвердил CLOSED для сохранения callback/parent, обоих корней CrossProjects, Person1/Person2, порядка дубликат→тип только при первом входе и хвостового разделителя. Найденный при этом остаток ReadFailed (затирание предупреждения успешной доставкой) исправлен: очищаются только ошибки самой доставки; theory Saved/ReadFailed вызывает Write и подтверждает один UPDATE, finish, refresh и сохранение предупреждения. Последний read-only повтор вернул CLOSED и не нашёл нового воспроизводимого дефекта.

Дополнительные ограничения доказательств: 46 векторов покрывают legacy parser/in-memory, не все SQL/UI преобразования; 11 сбоев потребителей не имеют clean baseline; Git SHA и gitlinks ещё не финальные. Реальные роли/DML, профиль 67 и lookup не выдаются за PASS.

Проверка реестра до исправлений: PASS 12, PARTIAL 56, IMPLEMENTED 40, BLOCKED 4, NOT_RUN 2. Итоговые статусы и SHA обновляются после публикации.
