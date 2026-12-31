# FinOp/Search — состояние, гонки и геометрия

Проверено в рабочем дереве после `b60b110`; итоговый SHA будет записан после фиксации. Порт приложения 5033, Chrome CDP 9333.

## Браузер

- В `finop.aspx` обнаружено отсутствие приложения scoped CSS. После подключения `Kesco.App.Web.Transactions.styles.css` бандл отвечает HTTP 200. `.finop-sides` имеет `display:grid`, две колонки по 530,57 px при 1920×1080, обе стороны начинаются с Y=314,74 px.
- `build/goal-175/finop-1920-fixed.png`: 1920×1080, document scroll 1920×1080, overflow-элементов нет. `build/goal-175/finop-400-fixed.png`: 400×900, document scroll 400×900, горизонтального переполнения нет; вертикальная прокрутка сохраняет доступ к полям.
- `finop-density-normal.png`, `finop-density-compact.png`, `finop-density-supercompact.png`: команды и поля доступны в трёх плотностях. После проверки восстановлена обычная плотность.
- В текущем режиме «Только просмотр» все видимые input/textarea имеют `readOnly=true`; требование фокуса на первое редактируемое поле здесь неприменимо. На поиске после загрузки фокус находится в INPUT быстрого поиска.
- После последних исправлений `/search.aspx` открылся без alert, «Найти» доступно; после команды появилось «Нет данных», alert отсутствует, кнопка снова доступна. `/finop.aspx` открылся без alert, scoped grid сохранён.
- Пограничные снимки `finop-701.png` и `finop-700.png`: при 701 px `.finop-sides` содержит две колонки по 318,857 px, при 700 px — одну 648,571 px. JSON рядом подтверждает viewport=scroll и пустой overflow.
- Реальные CDP key events: Tab перевёл фокус из быстрого поиска на «Группировать», Shift+Tab вернул в тот же INPUT. `Input.insertText` + Enter с текстом 175 до debounce дал один результат «Найдено: 0», поле сохранилось, Find снова доступен. Escape закрыл настраиваемый фильтр без смены результата; фокус остался в доступном быстром поиске. На чистой read-only FinOp фокус установлен на «Отмена», Enter вернул в `/search.aspx` без alert и без DML. Доказательства `keyboard-tab.json`, `keyboard-shift-tab.json`, `keyboard-enter.json`, `keyboard-filter-escape.json`, `keyboard-finop-cancel.json`.
- `/extraction.aspx` без соответствующих прав не показывает пустую панель параметров. «Выписка», «Сгруппированная по компаниям», «Без детализации по расходам» и «Порядок в выписке» имеют `disabled=true`; «Поиск» и «Создать» остаются доступны. Внешний сервер не вызывался. Снимок: `build/goal-175/extraction-fixed.png`.

## Управляемые гонки и DR-01

Тесты: `tests/Clayzor.Lib.Web.Controls.Tests/Transactions/TransactionPageStateTests.cs`.

- Источник старого поиска намеренно игнорирует отмену. Новый запрос Б вызван до освобождения А; проверены оба варианта — поздние данные и поздняя ошибка А. Итог Б: 3 операции, страница 2, корень группы типа 13, старое состояние и ошибка не опубликованы. Для этого исправлены suppression любой устаревшей ошибки и отмена чтения при `Search.DisposeAsync`.
- Многоуровневая группа «тип + автоматически добавленная валюта» ранее бросала `KeyNotFoundException` на синтетическом родителе. Теперь индекс содержит префиксы всех уровней, а `RawKeys` ограничены глубиной узла. Оба варианта гонки проходят через этот путь.
- Поздний `GetAsync` карточки, игнорирующий отмену, завершён после `DisposeAsync`: `_original`, `_model` и `_loaded` не публикуют позднее состояние.
- Прямой `Write` при `_draftConflict=true` завершился до PendingInput/JS/DML. Те же блокировки перепроверяются после асинхронных подтверждений перед записью.
- Управляемый отказ `closeRam`: форма осталась открытой, `_done=false`, финансовая команда и `transactionsEditor.close` не вызваны. Повтор использовал тот же handle и revision 7, затем один раз закрыл окно; DML отсутствует.
- `FinOpDraft_ReconnectWithSameInstanceRestoresOwnSnapshot`: typed snapshot восстановил собственный текст; повторная регистрация после технического unregister использовала тот же instance GUID, Employee 54 и entity `new`; конфликт отсутствует.
- Дополнительный JS-кейс в `ClayDraftRam.test.mjs`: две разные вкладки с одинаковыми entity ID 42 и Employee 27, но разными instance GUID, имеют независимые typed/raw значения. Закрытие левой вкладки не изменило правую; правый typed/raw восстановлен после reconnect.

Результаты:

- `dotnet test ... --filter FullyQualifiedName~TransactionPageStateTests`: 11/11 PASS после добавления fixed filter/preferences; `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/page-state.trx`, журнал `build/goal-175/page-state.log`.
- Полный C#-профиль Transactions после fixed filter: 119/119 PASS; `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/transactions-fixed-filter.trx`, журнал `build/goal-175/transactions-fixed-filter.log`. Предыдущий профиль 115/115 сохранён в `transactions-final-debug.trx`.
- `node --test tests/Clayzor.Lib.Web.Controls.Tests/ClayDraftRam.test.mjs`: 7/7 PASS.
- `python scripts/agents/ClayzorUiCheck.py scan --changed src/Kesco.App.Web.Transactions src/Clayzor.Lib.Entities src/Clayzor.Lib.Web.DBSelect tests/Clayzor.Lib.Web.Controls.Tests`: files=71, errors=0, review=0; журнал `build/goal-175/ui-scan-after-races.log`.

## Возврат и переподключение

- TX13-06 остаётся BLOCKED: возврат ведёт в `search.aspx`, но полное состояние фильтра не сохраняется в доступной DS_user (TX06-09), а реальные UPDATE/DELETE и строки для проверки позиции недоступны. Нельзя подтвердить остаток/уход записи, последнюю страницу и итоги текущими тестами.
- TX13-07 PARTIAL: тесты координатора сохраняют ID при CommitUnknown и запрещают повтор при ReadFailed; FinOp reconnect восстанавливает собственный snapshot; RAM не выполняет финансовую команду. Не проведён разрыв после реального commit ACK с последующей сверкой.

## Сохранение с поздним вводом

`FinOpWrite_LateInputAndRepeatAfterCommitKeepOneDmlAndOwnedBusyState` удерживает второй readback после UPDATE/commit с `IgnoreCancellation=true`. В этой точке повторный Write завершился по busy без нового SQL. `TrackInput` увеличил входную ревизию; после освобождения исходная запись получила новый ChangedAt, модель сохранила прежний сохраняемый текст, `_rawPending=true`, `_busy=false`, уведомление о более позднем вводе показано. Ровно один UPDATE и один commit. TRX `transactions-write-race.trx`; полный профиль **129/129 PASS**. Реальный браузер/DML под финансистом не подтверждён, TX13-05 = PARTIAL.

## Гонка справочника A→B→A

`TransactionLookupTests.DocumentSource_ABAAndCloseAcceptOnlyLatestSameId` использует транспорт с `IgnoreCancellation=true`. Для одного ID=77 контекст меняется A1→B→A2 до освобождения старых ответов. A1 и B завершились `OperationCanceledException`; A2 вернул `current A`. ParameterLog подтверждает типы 1,12,1. При повторном активном чтении `Dispose` источника отменил результат. Профиль lookup: 7/7 PASS (`build/goal-175/lookup-aba-test.log`); полный профиль Transactions: **128/128 PASS**, TRX `transactions-lookup-aba.trx`. Браузерная проверка под ролью записи остаётся открытой, TX13-04 = PARTIAL.

## Расширенный поиск лиц

- Оба поля лиц FinOp подключены к штатному `ClaySelectAdvancedSearchService.OpenItemAsync` с `clid=28`, `_PersonWhereSearch=1` и `returnFormat=items`. Persons сам выполняет создание допустимого типа в том же окне; отдельный неподтверждённый CreateItem не добавлен.
- Интеграционный тест `FinOpPersonSearch_TwoWindowsApplyOnlyOwnSideWithoutRepeatFill` открыл два независимых запроса с разными requestId. Неверный ID=0 получил Rejected без выбора; повтор с ID=101 принят в ДО, ID=202 — в ПОСЛЕ. Число начальных чтений DS_doc осталось равным 2, повторного Fill нет.
- Первый вариант родительского guard по общему `_edit` ошибочно отклонял второй открытый поиск после выбора в первом. Исправлено на проверку исходного ID только конкретной стороны + собственную ревизию ClaySelect. После исправления тест PASS.
- Полный профиль: **127/127 PASS**, TRX `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/transactions-person-search.trx`. UI-scan: files=71, errors=0, review=0 (`build/goal-175/ui-scan-after-person-search.log`).
- После запуска в Chrome FinOp открылся без alert, `claySelectAdvancedSearch.js` доставлен. Текущий пользователь read-only, поэтому реальные окна Persons, отмена и создание остаются для роли записи; TX09-04 = IMPLEMENTED.

## Выписка и навигация

- `TransactionSearchEntry` разбирает только объявленные `toolBar`/`docView` без учёта регистра. На Search скрываются только Create/Extraction; Find и настраиваемый фильтр остаются. На Extraction скрываются Search/Create; четыре команды отчётов управляются собственными правами.
- Финансовая роль для меню определяется через `TransactionAccess.HasFinancialRole`; она не подменяется наличием отчётной роли. bUnit проверяет оба режима и независимость пустого списка отчётных прав.
- SQL-ошибки начальной загрузки и повторной проверки выписки показываются пользователю. Внешний вызов получает CancellationToken и отменяется при Dispose. `OpenReport`/`OpenOrder` используют локальный проверенный тип без nullable warning.
- Chrome: обычный Search показывает Create/Extraction; `search.aspx?toolBar=0` оставляет Find/Filter и скрывает Create/Extraction; `extraction.aspx?docView=yes` скрывает Search/Create, все четыре отчётные команды disabled при отсутствии права. Внешний сервер не вызывался.
- Затронутый профиль `TransactionPageStateTests|TransactionEntryTests|ExtractionTests`: **41/41 PASS**, TRX `tests/Clayzor.Lib.Web.Controls.Tests/TestResults/extraction-state.trx`, журнал `build/goal-175/extraction-state.log`.

## Фиксированный тип и хранение профиля

- Фиксированный `TransactionType` удалён из редактируемого дерева и добавляется через внешнее `AND` в Read, Distinct и Export. Два теста проверяют тип 1 и группу −2 с пользовательским `OR`. В Chrome `/search.aspx?TransactionType=1` показывает неизменяемую подпись; общий диалог содержит только два условия даты и не содержит узлов типа. После Cancel и Find ограничение остаётся, alert отсутствует.
- Круговой browser probe текста не восстановил значение после reload. Read-only каталог `build/goal-175/preference-catalog.txt` показал существующие legacy-параметры; `preferences-readback.txt` вернул только `TransactionColumns`, `TransactionPageSize`, `TransactionType`. Новые JSON-ключи в `НастройкиПараметры` отсутствуют, а `ClayGridUserParams` в DS_user отсутствует с SQL 208 (`grid-preferences-read.txt`). Триггер требует регистрацию параметра (`settings-triggers-utf8.txt:11–12`). Неподдерживаемые ключи удалены из кода и записи; схема/метаданные не менялись. TX06-09 остаётся BLOCKED до согласованного существующего хранилища.

Управляемые тесты подтверждают обозначенные ветки, но не заменяют открытые браузерные сценарии с доступной записью, реальную роль финансиста, DML и разрыв после реального commit ACK.
