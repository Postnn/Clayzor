# Transactions #175 — corrective R2, опубликованы модули, проверяется чистая копия

## Цель и границы

Один GOAL по независимому Review Codex `8283722599`: устранить TX175-R01–R22 и дополнительные замечания по архитектуре, legacy и правилам Clayzor. Рабочая копия `C:\CLAYZOR-KIMI\Clayzor`, ветка `kimi`. Изменения схемы/триггеров/рабочих данных, общих ClayGrid/ClayTree, IIS, merge и push в `main` не выполнялись. D09/D10 остаются безопасно заблокированными без самостоятельного финансового решения.

Сохранены чужие Vacation, Payments, SZ, BudgetLines, артефакты и остальные изменения Launcher. Полный Review, исходное #175, пакет `promts/Transactions`, TX01–TX14, правила и обязательные навыки прочитаны.

## Исходная и опубликованная версии

| Модуль | База | HEAD origin/kimi |
|---|---|---|
| Clayzor | `2c65929cb6eeac4e68ed1fc190e7125f765d3bd4` | gitlinks готовятся |
| Transactions | `687caf88df42ebe854e48285a029b9c068963176` | `9fa62505fbee1be082fce87950e4641ba3e87ed0` |
| Entities | `fbfe048e0e4aeff05c530528b787b1707df6239a` | `96b566b84520be4332c523048a116bcbb0d18a46` |
| DBSelect | `b40d2508e73676891042ebbd95dd0d22e4a59205` | `d8f61aeeebe4705d08b57fa8c8e187ccc87a4495` |
| Tests | `ddfd9e1c61adcc3770a4bcd55cfeb3a45c399665` | `9335a63b38235216bddc696c6bd515df58b50e17` |
| BProjects | `bfb884e5740b4c58f671a77cc46c20ea2e8f019c` | `1d13955741d050963634f488aa10b88cd2c59462` |
| Launcher | `5c5a9019449ba310ba57e85fa56e1860eba33b4f` | `9ce13c0b9ae3c1f81892cd17d7404f117a837b09` |

R01 воспроизведён в чистой базовой копии: Release после restore дала 22 ошибки из-за отсутствующего `DBSelect/BProjects/ProjectSelectDataSource.cs`. Файл теперь включён в опубликованный DBSelect.

## Исправления

- Entities: раздельная глобальная/локальная область роли для исходной и новой версии; свежий Employee перед DML; реальный Actor; Dapper-порядок шапки; сохранение документных AmountRub/Resource/Quantity; whitelist системных складов и УЕ; точное согласие на состав дублей внутри Serializable; полный обход графа корректировок; проверка состава замены до DELETE; `TransactionUpdateSet` без DELETE существующего основного ID; исправление Contract/Annex; предметный SQL в SQLQueries.
- Search: свежие права перед любым экспортом; корневые URL-ограничения legacy вне пользовательского дерева; пустые группы отбрасываются; один двухграничный Date-лист; сброс синхронизирован с периодом; полный каталог колонок отделён от видимости; ошибка чтения очищает строки/итоги; последняя пустая страница перечитывается один раз; Excel decimal и отдельная валюта; CPMode caption соответствует формуле.
- FinOp: источники после чтения модели; неудачный/Deferred/несогласованный Fill блокирует запись; меню и dirty-навигация; точный переключатель 3/6; скрытие проектов; #ID и присутствие; внешние выборы и fail-closed документы. Непринятый ввод проверяется в момент перехода; возврат к исходному значению чист; чистый уход снимает draft registration; ошибка cleanup блокирует уход; недоставленный результат требует явного выбора; pending ACK сохраняется при отмене второго диалога, ошибке cleanup и ошибке JS-закрытия; повторного DML нет.
- Extraction: независимые ключи компаний/проектов; свежие права; единый SQL error path.
- Launcher: порт 5033 сохранён, добавлены только URI bindings Persons/Stores/BProjects. BProjects принимает origin 5033. Чужой staged blob Launcher `fc6ae0eb7ba44a3907a2e80f61663e006b936764` восстановлен после адресного коммита; рабочий JSON с 16 приложениями не изменён.

## Проверки рабочего дерева

- Release: 0 ошибок; последний полный журнал `build/goal-175/r2-release-final-working.log`.
- Полный профиль Transactions до последнего добавленного Close-теста: **225/225 PASS**, `transactions-r2-final-working.trx`; дополнительный `FinOpClose_PageCloseFailureKeepsDeliveryRetry`: **1/1 PASS**, `transactions-r2-close-delivery.trx`; все BeforeNavigation: **7/7 PASS**, `transactions-r2-before-navigation-03.trx`.
- Node TransactionsEditor: **2/2 PASS**, `r2-navigation-node.log`.
- UI scan изменённых модулей: **48 files, 0 errors, 0 review**, static-only, `r2-ui-scan-final.log`; общие UI + .NET: **8/8 PASS**, `r2-ui-shared-final.log`.
- Общая Release без Browser/SqlIntegration до последнего Close-теста: **5299 PASS, 11 FAIL, 1 SKIP из 5311**, `transactions-r2-general-final-02.trx`. Все 11 совпадают с baseline `consumer-regression.md`: PersonLinkFormTests 8, NaturalPersonFormTests 2, PersonLinkedSectionsTests 1. Новых падений нет; эти чужие сбои не исправлялись.
- Launcher validate: 16 приложений, warnings=[], `r2-launcher-validate-final.json`.
- Несколько отдельных read-only проходов `agent-7` нашли контрпримеры в UpdateSet, навигации, draft cleanup и ACK; они исправлены и повторены. Последний проход подтвердил отсутствие преждевременной очистки pending ACK.

## Процессы и открытые ограничения

Собственный Transactions PID 23504 на порту 5033 запущен в Release, но требует перезапуска после последней Close-правки. Текущая Windows-роль показывает «Только просмотр»: реальные DML, роль записи, два окна, внешние отчёты, SQL Server 2008 R2 и настоящие триггерные записи не подтверждены. D09/D10 остаются закрытыми. `URI_doc_form`, `URI_doc_search`, `Transactions:DocumentCreateReturn` и `URI_wiki_help` не заданы в поставляемой конфигурации, соответствующие внешние функции fail-closed/не подтверждены.

## Следующее действие

Закоммитировать шесть gitlinks суперпроекта в `kimi`, создать новую чистую копию из GitHub с `git submodule update --init --recursive`, сверить SHA и повторить Release, профиль 226, общую регрессию, Node/UI и применимый браузерный сценарий. Затем обновить `evidence/review-r2.md` и `evidence/review.csv`, опубликовать один итоговый комментарий в #175 без VERIFIED, issue оставить открытой для Codex.
