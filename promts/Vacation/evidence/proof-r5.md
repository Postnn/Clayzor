# Vacation R5 · повторное открытие и завершение подписи

29 декабря 2026 года · [Поручение и независимое ревью](https://github.com/Postnn/Clayzor/issues/171#issuecomment-8184398504) · [Реестр](review.csv) · [Показания, gitlink, хеши TRX и браузерных журналов](r5-results.json)

## Состав и область применимости

| Репозиторий | До | После |
|---|---|---|
| Clayzor, код | 9e36d772e4 | [24e1d4b](https://github.com/Postnn/Clayzor/compare/9e36d772e455fb66bdefa347883ce3fb7830c708...24e1d4b449c7ee5e16991bff637f3260b7033fd2) |
| Controls | a6fde7a1af | [c627f57](https://github.com/Postnn/Clayzor.Lib.Web.Controls/compare/a6fde7a1aff432dd4c5378fd4c945f428b5e466f...c627f5716eb41c3b108ed79ed1b1175528908e93) |
| DBSelect | 892c355602 | [fdcb48d](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/compare/892c355602eee3f864fef08e0d998e49278b1c81...fdcb48dade6dfb1293755b8ad228bc6682d825c7) |
| Controls.Tests | be72c088ba | [5719e91](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/be72c088ba2138d5928e844f8b926805e34058ad...5719e91059a82cead53f86d2b3ecb54e51c13c95) |

Исходные 19 ссылок совпали, изменены три. Entities a139994df6 и Vacation 9d5cc18895 сохранены. В штатном Program.cs подключены AddDocumentEditors и VacationEditors. Holiday.razor передаёт LoadAsync редактору без внешней области. Обычная загрузка с нуля не возобновляет RAM чужой формы. Только временная оболочка TestRecovery оставляет родителя с именованным ClayDocumentDraftOwner и пересоздаёт представление. Маршрутов тестирования в штатном приложении нет.

Windows, SDK 11.0.101, net10.0 Release, Node 26.15.1, playwright-core 1.66.1, Firefox 162.0.1, Python 3.14.11. Firefox исполнял фактические JS и Blazor Server на loopback с тестовыми данными, задержками и заменой хранилища. Числа записей ниже относятся к этому транспорту. Рабочие БД, Windows-роли и IIS не проверялись. На 5029 слушателя не было, штатные процессы не перезапускались. Субагенты проверяли исходники, геометрию и контрпримеры после правок только чтением. Прогоны и решения выполнял основной агент.

## R4-01 · область редактора

[OpenAsync и RetryAsync](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/c627f5716eb41c3b108ed79ed1b1175528908e93/Components/Documents/ClayDocumentEditor.razor.cs#L244-L294) выбирали переданную область только при поколении 1. Первая временная ошибка до Bind оставляла редактор без модели. Настоящая кнопка «Обновить» запускала новое поколение со случайным владельцем. Теперь повтор для прежнего адреса оставляет область, а поколение по-прежнему отсекает устаревшие ответы. При навигации и после DeniedAsync область меняется. Регистрация учитывает форму, цель, сотрудника и экземпляр. Проверки доступа, версии и происхождения в DocumentPage остаются обязательными.

[RetryBeforeBind](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/5719e91059a82cead53f86d2b3ecb54e51c13c95/Vacation/DocumentInterruptionTests.cs#L19-L58) в bUnit с подменой JS. На базе два отказа на сравнении области регистрации, после исправления 2/2. До успешного LoadAsync нет регистрации. У получателя виден сохранённый номер, прямой вызов Sign отклонён. В Firefox owner-retry1 и owner-retry2 до правки дали [1,2], после [1,1]. Это порядковые номера разных GUID внутри опыта. Одна попытка и одно принятие подписи, очисток при неизвестном исходе нет.

[Испытания доставки](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/5719e91059a82cead53f86d2b3ecb54e51c13c95/Vacation/Web/scenarios.cjs#L1067-L1305) сначала защищают отправку. Вторая выдача обрывается до сохранения (before) или после приёма до возврата ответа (after). Затем снимается представление, одна или две загрузки завершаются ошибкой, оператор повторяет чтение кнопкой. На базе все шесть случаев отклонены на сравнении области. На R5 пройдены все шесть с повторным отсоединением. Каждый сбой сработал один раз, приняты соответственно одна и две выдачи, успешных очисток main ноль. Проверены текст сверки и блокировка OK, применения и подписи. Прямые команды дополнительно проверены на моделях LostAutosaveAfterProtection и PendingServiceOnChangedVersion.

| Путь | Ревизии выдачи в адресном опыте | Принятый эффект в каждом режиме |
|---|---|---|
| Чистая подпись 31 | 2 → 3 | Один запрос и одна подпись, записей документа нет |
| Создание | 8 → 9 | Один запрос, одна запись и одна выдача номера |
| WorkOrder | 3 → 4 | Один services.Update, один commit, services/7 10 → 11, assignments/7 и services/8 остались 10 |

Изоляцию проверяют StaleBeforeProtectionAndIndependentTabs, RejectOtherOrigin, PendingReadRequiresAccess, pending-navigate, pending-revoke и actor-command. Для выключенных черновиков есть отдельные draft-off и work-no-draft. Механизм сохраняет запрет внутри живой области. После полной потери RAM гарантию однократной записи между независимыми открытиями он не предоставляет.

## R4-02 · определённый исход подписи

[Адаптер](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/blob/fdcb48dade6dfb1293755b8ad228bc6682d825c7/Documents/DocumentPage.cs#L20-L47) раньше забывал защиту при завершении SendAsync. Получение текста подписи и очистка main в представлении происходили позднее. При отсоединении оставался уже недействительный PendingWrite. Теперь [владелец](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/c627f5716eb41c3b108ed79ed1b1175528908e93/Components/Documents/ClayDocumentView.cs#L85-L178) сопоставляет точный выданный текст и ожидаемую ревизию JS. Ожидаемая ревизия фиксируется перед вызовом JS на случай потери ответа. Для разрешения самой отправки по-прежнему нужны доставка и проверка состояния. При неизвестном результате ReleaseProtection не вызывается. При переходе к следующей ревизии или Forget признак завершения удаляется.

- owner-early и owner-late. Сначала принята подпись, ожидание текста подтверждено счётчиком waitingText=1, затем отсоединение при нуле очисток. Задержка снимается до подключения либо уже после готовности новой формы. До правки оба случая застряли на «Повторить восстановление». После правки на форме одна подпись, одна успешная условная очистка при восстановлении, доступно «Обновить». После отдельного обновления две очистки суммарно, новых отправок нет. В позднем случае waitingText оставался равен 1 до подключения.
- owner-refusal возвращает подтверждённый отказ, запросов 1, приёмов 0. Повтор доступен. owner-revoked после одной подписи скрывает карточку. owner-lost-first прерывает первый ответ уже после приёма JS при снятом представлении. На базе восстановление не завершается, теперь форма доступна, запросов и принятых подписей 0.
- SignatureStorageRevision при ожидаемой 7 отвергает 6, для 8 вызывает applyRaw без очистки. Позднее завершение старой операции сохраняет новую защиту. Для отдельной проверки DOM в копии owner-lost-first после ожидания accepted.length===1 и до detach выполнено `await field(p,'description').fill('Новый текст')`, после готовности вместо проверки доступности подписи выполнено `await val(p,'description','Новый текст')`. В изолированном rawconfirm текст сохранился, ноль очисток, ноль отправок, один потерянный ответ. Это проверка редактируемого документа до отправки. После успешной подписи поля могут стать недоступными по правилам документа.

## R4-03 · фактическая геометрия

[Сценарии прокрутки](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/5719e91059a82cead53f86d2b3ecb54e51c13c95/Vacation/Web/scenarios.cjs#L1366-L1451), SHA-256 исходных байтов 95bdeb7e2094546ef30850cfd779b767aa2205e9055005b97d409801e09adc04. Продуктовый CSS не менялся. На базе и R5 с тем же новым тестом прокрутка доступна. Старое условие сравнивало один нижний край. Теперь поле description должно быть последним доступным текстовым полем пустой формы. До клика проверены обе границы относительно контейнера и закреплённой шапки, размер, видимость и elementFromPoint в двух точках. Отдельно поле целиком смещено выше контейнера и наполовину под шапку. Оба смещения измерены и отклонены на каждой ширине.

| Окно | scrollTop до → после колеса, px | Верх шапки | Верх панели |
|---|---|---|---|
| 508×540 | 0 → 366,9 | 113 | 1 |
| 704×496 | 0 → 341,1 | 57 | 1 |
| 390×610 | 0 → 407,9 | 113 | 1 |
| 1100×450 | 0 → 292,1 | 57 | 1 |

Внешнее переполнение 0. Ошибки обязательных полей остаются на одной форме при изменении размеров. Shift+Tab уводит фокус в ReturnDay, Tab возвращает в description. После этого «Обновить» вызывает новое чтение. Отдельная история из 20 подписей прокручена до нижнего края последней записи, заголовок сохраняет координату. Проверены две точки по вертикали, сплошное отсутствие перекрытия каждого пикселя не утверждается.

## Воспроизведение и регрессия

Собрать из корня с закреплёнными модулями. Для исходного сравнения использован git archive 9e36d77 с распаковкой каждого из 19 gitlink по SHA. Для bUnit на базе добавить RetryBeforeBind из профиля R5 с его using, для Firefox — MemoryDocuments.cs и VacationWebStand.cs с тестовыми задержками, TestWorkOrder.razor.in с отказом открытия и сценарии R5. В опыте oldsix достаточно заменить шаблон и сценарии. Эти тестовые изменения не входят в базовый общий прогон.

```powershell
$tests='tests/Clayzor.Lib.Web.Controls.Tests'
dotnet build Clayzor.sln -c Release --no-incremental -m:2 -nr:false
dotnet test $tests -c Release --no-build --filter '(FullyQualifiedName~Vacation|FullyQualifiedName~WorkOrder|FullyQualifiedName~DocumentSectionsTests|FullyQualifiedName~DocumentRecoveryTests|FullyQualifiedName~PersonSearch|FullyQualifiedName~UsersSearchTests|FullyQualifiedName~ClaySelect|FullyQualifiedName~UserFillingR2Tests|FullyQualifiedName~ClayNumber|FullyQualifiedName~ClayEditorToolbar|FullyQualifiedName~EmployeeReplacementHistoryTests|FullyQualifiedName~DocumentSelect|FullyQualifiedName~EmployeeSelect|FullyQualifiedName~PersonSelect|FullyQualifiedName~ClayDraft|FullyQualifiedName~ClayEditorFocusScopeTests|FullyQualifiedName~DocumentContractTests|FullyQualifiedName~DocumentSignatureSqlTests|FullyQualifiedName~DocumentFinancialContractTests|FullyQualifiedName~DocumentInterruptionTests|FullyQualifiedName~DocumentSql|FullyQualifiedName~DocumentPrint|FullyQualifiedName~DocumentTest)&FullyQualifiedName!~Browser'
dotnet test $tests -c Release --no-build --filter 'FullyQualifiedName~RetryBeforeBind'
dotnet test $tests -c Release --no-build --filter 'FullyQualifiedName~SignatureStorageRevision'
dotnet test Clayzor.sln -c Release --no-build -m:2 -nr:false --filter 'FullyQualifiedName!~Browser'
python -X utf8 "$tests/Documents/verify_example.py"
$nodeFiles=Get-ChildItem $tests -Filter '*.test.mjs' -Recurse -File | Where-Object { $_.FullName -notmatch '\\(bin|obj|node_modules)\\' } | ForEach-Object { $_.FullName }
node --test --test-concurrency=2 @nodeFiles
node --check "$tests/Vacation/Web/scenarios.cjs"
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile persons
python -X utf8 -I scripts/agents/ClayzorUiCheck.py scan --changed src/Clayzor.Lib.Web.Controls src/Clayzor.Lib.Web.DBSelect $tests
python -X utf8 promts/Vacation/checks/check.py
python -X utf8 promts/Vacation/checks/check.py --review promts/Vacation/evidence/review.csv
```

Для TRX добавить `--logger 'trx;LogFileName=profile.trx' --results-directory <отдельный каталог>` либо all.trx для общего прогона. Для исходной общей регрессии dotnet test также собирал решение. Браузерный запуск описан в [протоколе R3](proof-r3.md). Использовать свободный локальный порт, `python -X utf8 "$tests/Vacation/Web/prepare.py" --port <порт>`, собрать возвращённый project в Release, запустить exe из dir в Development. В отдельной консоли с playwright-core и Firefox задать VACATION_TEST_PORT этого стенда. Из каталога результатов выполнить node с абсолютным путём к Vacation/Web/scenarios.cjs. Полный набор без аргументов. Для отдельного хоста с --no-drafts передать `draft-off work-no-draft actor-command-0 actor-command-31 refused-after-commit verify-late-input scroll-document scroll-history`. Один набор на процесс, так как reset разделяется всеми клиентами стенда.

| Проверка | Результат |
|---|---|
| Release, код 0 | Первая 406 предупреждений, итоговая 400, ошибок 0. Сохраняются предупреждения NuGet, включая NU1903 |
| Профиль, код 0 | 541/541 в обоих запусках. Включает четыре новых случая bUnit |
| DV18, код 0 | На 3f0e4a8 без примера 183, с ним 230, из них 47 WorkOrder. Хеш 2 008 файлов вне примера совпал, c722f301a5378b0d8c5e36d724e9bd67081e3885ffa308660039124f2674221f. Дальше изменялся только браузерный сценарий |
| JS, UI, код 0 | Node 103/103, профиль Persons 102/102 с пересечением, синтаксис без ошибок. Сканирование шести поддерживаемых файлов без сигналов. Шаблон Razor проверен в сборке хоста, геометрия в Firefox |
| Общая регрессия, код 1 | База 5 032 из 5 045, R5 оба раза 5 036 из 5 049. В каждом запуске 12 отказов и один пропуск. Новые четыре теста прошли, выпадения прежних имён нет |
| Firefox | Итоговый clean 97/97, offstable 8/8, ошибок браузера 0, коды 0. [Снимки обоих сценариев](screens-r5) |
| Комплект 0, --review 2 из-за 32 открытых позиций | 20 этапов, 155 DV. EX-001–050 без изменений, добавлены EX-051–057. PASS 173 → 180, PARTIAL 27, BLOCKED 5, FAIL и NOT_RUN 0 |

## Первые сбои и ограничения

Для исходной проверки RetryBeforeBind сохранился вывод тестового запуска с отказом Assert.True на сравнении области. Отдельного исходного TRX для proof нет. Хеши изменённых исходников сверены с отправляемыми коммитами.

В трёх TRX совпали 11 отказов Persons по имени и SHA-256 сообщения, а также пропуск StoreSoapContractTests.Framework. Различалась двенадцатая ошибка. На базе ExcelUsesActiveThemeAndPreservesRowSelection с ExcelCurrentPageInternal и dynamicGrid=true превысил время ожидания. В первом R5 NetFormTests.ExpiredReturnDateDoesNotBlockNormalSave не нашёл «просрочено» на строке 307. При трёх независимых запусках на базе прошло 3/3, на R5 1/3. Группа NetFormTests и ExcelUsesActiveThemeAndPreservesRowSelection прошла 79/79 на обеих версиях. Во втором R5 ContactFormR2Tests.Pe055FullCode получил пустую коллекцию на строке 1070. По одному этот тест прошёл 3/3 на каждой версии. Использованы фильтры FullyQualifiedName~ с указанными именами. Причина нестабильности не установлена. Правок в этих профилях нет.

В Firefox ранний fullweb получил 93/96. Два отказа вызвал старый шаблон WorkOrder без новой кнопки, третий — немедленная проверка Shift+Tab. В finalweb прошли 95/96, delayed-worker оставил работника после очистки. В отдельной проверке на исходной и новой версиях он прошёл. В complete на d56dd92 прошли 97/97. На промежуточных прогонах без черновиков наблюдались сохранение фокуса в description при быстром Shift+Tab и ошибки отключённого диспетчера при переходах после resize. Итоговый тест дожидается установившегося фокуса, проверяет конкретное поле назначения, меняет размеры живой страницы и подтверждает следующее чтение.

Прогон published непригоден для общего вывода. Я запустил дополнительную пробу ввода на том же хосте во время набора. Общий reset мог повлиять на independent-description. Также зарегистрированы таймаут списка в period-owner и ошибка соединения lost-reconnect-hidden. Все три случая и delayed-worker прошли отдельно на другом хосте. Сохранены результаты обоих исходов, проба ввода повторена отдельно. Для clean подготовлен новый хост без параллельных обращений.

## Остаток общей приёмки

Все [32 старые позиции](proof-r4.md#реестр-и-условия-среды) сохранены. Из них 30 требуют подходящих данных и полномочий, DV16-04 и DV20-01 зависят от справки и Windows-сессии. Пять BLOCKED — DV05-01, DV08-03, DV08-05, DV08-07, DV08-09. Остальные 27 PARTIAL. Условия исходных доказательств не переносились на текущий порт.

В пределах R4-01–03 общее ядро пригодно для начала следующего типа при соблюдении [правил подключения и ревизий](next-document.md). Сценарии за пределами живой области, реальные роли и запись конкретного типа требуют собственной проверки. Статус VERIFIED остаётся за независимой приёмкой.
