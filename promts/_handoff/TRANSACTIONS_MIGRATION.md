# Transactions #175 — corrective R2 опубликован, ожидается приёмка Codex

## Цель и границы

Один GOAL по независимому Review Codex `8283722599`: устранить TX175-R01–R22 и дополнительные замечания по архитектуре, legacy и правилам Clayzor. Рабочая копия `C:\CLAYZOR-KIMI\Clayzor`, ветка `kimi`. Изменения схемы/триггеров/рабочих данных, общих ClayGrid/ClayTree, IIS, merge и push в `main` не выполнялись. D09/D10 остаются безопасно заблокированными без самостоятельного финансового решения.

Сохранены чужие Vacation, Payments, SZ, BudgetLines, артефакты и остальные изменения Launcher. Полный Review, исходное #175, пакет `promts/Transactions`, TX01–TX14, правила и обязательные навыки прочитаны.

## Исходная и опубликованная версии

| Модуль | База | HEAD origin/kimi |
|---|---|---|
| Clayzor | `2c65929cb6eeac4e68ed1fc190e7125f765d3bd4` | код/gitlinks `45c9fa231813a2fc6739245d1bb21d906be7c171` |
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

## Проверки чистой опубликованной копии

Новая копия `build/goal-175/published-clayzor` получена из GitHub `kimi` на `45c9fa231813a2fc6739245d1bb21d906be7c171`; `git submodule update --init --recursive` выполнен, шесть gitlinks совпали с HEAD, исходный `git status` чистый.

- Restore и Release: **0 ошибок**, 414 предупреждений; `published-restore.log`, `published-release.log`.
- Профиль Transactions: **226/226 PASS, 0 skipped**, `published-transactions.trx`; BeforeNavigation **7/7**, Close delivery **1/1** также повторены в рабочем дереве.
- Общая Release без Browser/SqlIntegration: **5300 PASS, 11 FAIL, 1 SKIP из 5312**, `published-general.trx`. Все 11 совпадают с baseline `consumer-regression.md`: PersonLinkFormTests 8, NaturalPersonFormTests 2, PersonLinkedSectionsTests 1. Новых падений нет; чужие сбои не исправлялись.
- Node TransactionsEditor: **2/2 PASS**, `published-node.log`; UI scan: **28 files, 0 errors, 0 review**, static-only, `published-ui-scan.log`; рабочий общий UI + .NET **8/8 PASS**, `r2-ui-shared-final.log`.
- Launcher validate: рабочие 16 и опубликованные 14 приложений, warnings=[].
- Несколько отдельных read-only проходов `agent-7` нашли контрпримеры в UpdateSet, навигации, draft cleanup и ACK; они исправлены и повторены. Финальная сверка опубликованных SHA блокеров не нашла, VERIFIED не присваивался.
- Полная карта R01–R22 и остатки: `promts/Transactions/evidence/review-r2.md`.

## Процессы и открытые ограничения

Собственный Transactions PID 22376 на порту 5033 запущен в Release на опубликованном коде. Текущая Windows-роль показывает «Только просмотр»: реальные DML, роль записи, два окна, внешние отчёты, SQL Server 2008 R2 и настоящие триггерные записи не подтверждены. Браузерная попытка dirty-сценария не создала ввод из-за read-only и не засчитана. D09/D10 остаются закрытыми. `URI_doc_form`, `URI_doc_search`, `Transactions:DocumentCreateReturn` и `URI_wiki_help` не заданы в поставляемой конфигурации, соответствующие внешние функции fail-closed/не подтверждены. BProjects остановлен и принадлежит другому владельцу; для живого выбора нужен его штатный запуск на `1d139557`.

## Сдача и следующий владелец

Опубликован один итоговый отчёт: https://github.com/Postnn/Clayzor/issues/175#issuecomment-8288203196. Issue #175 остаётся `OPEN`; VERIFIED не присваивался. Следующий шаг принадлежит независимой приёмке Codex. Для продолжения интеграционной приёмки нужны разрешённая роль записи/изолированная SQL-фикстура и решения владельца D09/D10.
