# TX13-08 — регрессия потребителей

Команда полного Debug-прогона:

`dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Debug --no-restore --logger "trx;LogFileName=all-consumers-debug.trx"`

Результат: **5246 PASS, 11 FAIL, 15 SKIP, всего 5272**. TRX `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/all-consumers-debug.trx`, журнал `build/goal-175/all-consumers-debug.log`.

Повтор только трёх затронутых классов: **62 PASS, 11 FAIL, всего 73**. TRX `consumers-failures-repeat.trx`, журнал `build/goal-175/consumers-failures-repeat.log`.

Повторяющиеся открытые сбои:

- `PersonLinkedSectionsTests.Pe003LinkDelivery`
- `PersonLinkFormTests.Audit059Link`
- `PersonLinkFormTests.R28EditRetriesOnlyDeliveryAndRealConflictDoesNotWrite`
- `PersonLinkFormTests.R28CommitRollbackFailureBlocksLinkRetry(delete: True)`
- `PersonLinkFormTests.Pe059CreateAndEditLink`
- `PersonLinkFormTests.R28DeleteRetriesOnlyDelivery`
- `PersonLinkFormTests.Pe033DeleteCannotFollowNavigation`
- `PersonLinkFormTests.Audit069Exit`
- `PersonLinkFormTests.Pe059Link`
- `NaturalPersonFormTests.Audit059Natural`
- `NaturalPersonFormTests.EditPersonDoesNotRewriteAssignments`

Основные признаки: исчерпание `ScriptedConnection` в фикстурах, bUnit timeout и ошибка сохранения NaturalPerson. Изменённые #175 файлы Entities аддитивны: новый role-read метод, регистрация новых Dapper maps, новые SQL/enum. Общие Controls/ClayGrid/ClayTree и исходники Persons не менялись. Эти сбои не исправлялись как посторонние для #175; причинная независимость подтверждена по области diff, но отдельный clean baseline не запускался.

Финальный повтор после исправлений #175:

`dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Debug --no-build --no-restore --logger "trx;LogFileName=all-consumers-final.trx"`

Промежуточный финальный повтор дал 5262 PASS при 5288 тестах. После последних исправлений выполнен ещё один полный прогон: **5267 PASS, 11 FAIL, 15 SKIP, всего 5293**. TRX `all-consumers-final.trx`, журнал `build/goal-175/all-consumers-final.log`. Список из 11 сбоев совпал с предыдущими; дополнительные тесты текущего рабочего дерева прошли.

TX13-08 = PARTIAL: полный прогон выполнен, большинство потребителей прошло, но 11 повторяющихся сбоев остаются открытыми. Процессы Inventory/Resources и чужие ошибки Launcher не останавливались и не изменялись.
