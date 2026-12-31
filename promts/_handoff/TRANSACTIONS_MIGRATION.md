# Transactions #175 — итоговый handoff

## Цель и границы

Один GOAL TX01–TX14: перенос только `search.aspx`, `finop.aspx`, `extraction.aspx` и достижимых из них сценариев. Рабочая копия `C:\CLAYZOR-KIMI\Clayzor`, ветка `kimi`. `/Search.aspx` и `/search.aspx` — один маршрут. Запрещённые merge, push в `main`, изменения общих ClayGrid/ClayTree, схемы и триггеров БД, рабочих данных, внешних отправок и IIS не выполнялись. Чужие Vacation, Payments, SZ, BudgetLines и несвязанные Launcher-изменения сохраняются.

## Реализованный объём

Search использует `ClaySearchPage`, один статический `ClayGrid`, штатный настраиваемый фильтр, серверную сортировку, пагинацию, группы, итоги, печать и Excel. Ограничения URL, CLID и прав применяются вне редактируемого дерева. Дополнительный редактор содержит только живую иерархию проектов, разные проекты и CPMode; обоснования и фактическое распределение — `promts/Transactions/evidence/filter-map.md`. Именованные дубли банковских колонок удалены. Динамические label/CLID lookup для лиц, складов и сотрудника остаются открытым R13: текущий штатный `ClayFilterValueEditor` не предоставляет нужного async lookup API, отдельные дубли критериев не создавались.

FinOp содержит 20 полей, профильные источники, общий `ClayEditorToolbar`, Save/Delete, RAM DR-01, Dirty/Reset/Cancel. `TransactionWriteCoordinator` повторно определяет Employee/права, разделяет роли 74/72/76 по группам 1/2/3, использует Serializable, полный snapshot, частичный UPDATE, readback и различает Conflict/NotFound/ReadFailed/Unknown. CreateSet/ReplaceSet выполняются атомарно; тесты доказывают rollback на управляемых сбоях.

Заполнение по документу использует ЭФ/`ПоляДокументов`/`vwДокументыДанные`/`DocumentValues`: СЗ1, договор/приложение, PP/SWIFT/MOrder, акт/ТТН, 2297/2338/2237/2176. Несколько СЗ — Deferred. `AktSliva` 2349 и MultiPrc не перенесены, потому что `CreateConcrete` их не регистрирует. D10: повторы, исчезнувшие/новые позиции и zero-delta блокируются до решения владельца.

Extraction разделяет финансовые и отчётные роли, не выполняет внешние команды при ошибке проверки прав. `NavigationLock` подтверждает потерю выбранных компаний/проектов: реальный `NotifyLocationChangingAsync` возвращает false для «Остаться» и true для «Перейти». Восстановление legacy-профиля 67 не реализовано: контракт `ConfigBasedEntity` и полное хранилище состояния не найдены; DS_user не принимает новые ключи, `ClayGridUserParams` отсутствует с SQL 208. Схема и метаданные не изменялись.

## Навыки и независимое ревью

`ClayzorStart.py check`: OK, AGENTS live, 12 skills, 40 pinned files. `ClayzorAuto.py status`: `Runtime: missing or different`; рабочий профиль не изменялся. Применены goal, architecture, legacy-audit, delegation, acceptance, implementation, UI migration/layout/editor conventions, document-forms с references, ui-validation и review. Read-only субагенты использовались для аудита и проверок; итоговый проход R01–R14 сохранён в `promts/Transactions/evidence/review-final.md`.

Исправлены project rights/fresh Employee, fail-closed subtree, Store ResourceId/иерархия, money/quantity scale 4, GroupId 1/2/3, календарные операторы дат и ru-RU, сохранение query/column profile, выбор PaymentType, parent refresh/result, read-only тип, ссылки и раздельные валюты, Launcher docview=yes и навигация Extraction. Остаются ограничения реальных ролей/DML/окон, профиль 67 и lookup R13.

## Проверки

- Полный профиль Transactions после последних исправлений: **150/150 PASS**, `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/transactions-delivery.trx`, `build/goal-175/transactions-delivery.log`.
- `node --test tests/Clayzor.Lib.Web.Controls.Tests/TransactionsEditor.test.mjs`: **2/2 PASS**, `build/goal-175/transactions-editor-final.log`.
- Release решения после исправлений: **0 ошибок, 361 warning при финальном инкрементальном прогоне; полный предыдущий — 405 warnings**, `build/goal-175/release-final.log`.
- Явный UI-scan изменённых модулей: **files=72, errors=0, review=0**, `build/goal-175/ui-scan-final.log`; это static-only.
- Финальный общий Debug: **5293 = 5267 PASS, 11 FAIL, 15 SKIP**. Список 11 FAIL совпал с предыдущими прогонами. Причины и классы — `promts/Transactions/evidence/consumer-regression.md`; clean baseline не запускался.
- `python promts/Transactions/checks/check.py --review promts/Transactions/evidence/review.csv --actual promts/Transactions/evidence/filter-actual.json --final`: исходные 114 ID и 46 векторов согласованы; фактические ID/count/sums совпадают. Код 2 означает открытые критерии, а не расхождение векторов.

Реестр `promts/Transactions/evidence/review.csv` сохраняет фактические статусы. Реальные успешные INSERT/UPDATE/DELETE, commit ACK, роль финансиста и внешние действия не подтверждены; попытки записи отклонены SQL 50000 о недостаточных правах, `ExistingTests=0`. Доступных строк выдачи и полных документов для DB-приёмки нет. Такие критерии остаются PARTIAL/IMPLEMENTED/BLOCKED.

## Launcher, процессы и URL

Transactions зарегистрирован до первого запуска через `config register --auto-port`, порт **5033**. Самостоятельные формы: search, finop, extraction; алиасы и параметры зарегистрированы. `docview` — enum `[yes]`. Launcher validate ранее дал 16 приложений без warnings; scan не содержит findings Transactions.

URL: `http://localhost:5033/search.aspx`, `http://localhost:5033/finop.aspx`, `http://localhost:5033/extraction.aspx`. Перед пересборкой останавливать только собственный Transactions через Launcher. Чужие процессы не останавливать. Изолированный Chrome CDP 9333 и помощники находятся в `build/goal-175/`.

## Версии и поставка

- Исходный суперпроект и `origin/kimi`: `57633ecb8e622e95801672e0b01f1ce326ebd3e7`.
- PUBLIC `https://github.com/Postnn/Kesco.App.Web.Transactions`; базовый опубликованный `kimi`: `b60b1104336b4a2f647dcabc2f7239cc0240feb0`.
- База Entities: `a4a0ffd5f6dfae114d25383d78fd6662978cfaaf`; DBSelect: `ffc1767dd5c5abb621b1358ad46fd4554078fe9e`; Tests: `afd62766706086f71d063e8edbc2caf7ac6173bf`; Launcher: `e0fc36e940b752047db1511a9f226719fea671b3`.
- Опубликованные `kimi`: Transactions `687caf88df42ebe854e48285a029b9c068963176`; Entities `fbfe048e0e4aeff05c530528b787b1707df6239a`; DBSelect `b40d2508e73676891042ebbd95dd0d22e4a59205`; Tests `ddfd9e1c61adcc3770a4bcd55cfeb3a45c399665`; Launcher `5c5a9019449ba310ba57e85fa56e1860eba33b4f`.
- Gitlinks пяти модулей обновляются на эти опубликованные SHA. В суперпроект входят только `.gitmodules`, один блок `Clayzor.sln`, gitlinks и материалы #175.
- Адресные коммиты: только Transactions, `Entities/Transactions`, связанные Employee/SQLQueries/enum/mapper, `DBSelect/Transactions`, профильные тесты и только блок Transactions в Launcher. Не включать TestResults, build, чужие Launcher-записи и другие модули.

## Следующие действия

1. Получить повторное read-only заключение по R01–R14 и устранить новые подтверждённые контрпримеры.
2. Завершить общий Debug, обновить `review.csv`, `review-final.md` и этот handoff фактическими числами.
3. Адресно закоммитить и обычным push опубликовать только `kimi` изменённых модулей; сверить remote SHA.
4. Обновить gitlinks и материалы суперпроекта, опубликовать `kimi`, создать чистую копию и выполнить `git submodule update --init --recursive`; доказать равенство HEAD модуля и gitlink.
5. Опубликовать один итоговый комментарий в #175 с public URL, base/head/compare всех модулей, портом, URL, проверками, доказательствами и всеми открытыми ID. Issue оставить открытой для независимой приёмки.
