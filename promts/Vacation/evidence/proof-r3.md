# Электронные формы · протокол R3 по #171

29 декабря 2026 года. Самопроверка разработчика по [поручению владельца](https://github.com/Postnn/Clayzor/issues/171#issuecomment-8179010291). Независимая приёмка остаётся за проверяющим.

[Единый реестр](review.csv) · [Результаты измерений](r3-results.json) · [Как добавить следующий тип](next-document.md) · [Передача](../../_handoff/DOCS_VACATION.md)

## Состав и границы

Работа велась в Codex, ветка `main`. После fetch исходная `72928b34` уже совпала с origin/main. Проверены все 19 ссылок. Сохранены два ранее неотслеживаемых материала ET и запущенный для владельца Release. Прочитаны AGENTS, актуальная передача, комментарий целиком, навык электронных форм и все пять приложений. Субагенты выполняли статические проверки. Правки выполнены основным агентом. Изменений ClayTree, ClayGrid, общих CSS, JavaScript контролов, зависимостей проекта или конфигурации рабочего доступа нет.

| Репозиторий | Опубликованный SHA | Сравнение с R2 |
|---|---|---|
| Clayzor.Lib.Entities | [32fabed71482f51777863b04da505b6cc980d1b2](https://github.com/Postnn/Clayzor.Lib.Entities/commit/32fabed71482f51777863b04da505b6cc980d1b2) | [Различия](https://github.com/Postnn/Clayzor.Lib.Entities/compare/6de5e96f83d446d0e57420d3500b58ebd1518f55...32fabed71482f51777863b04da505b6cc980d1b2) |
| Clayzor.Lib.Web.Controls | [688791bf1c0ca591e37b4d5506b99d4d735d23b6](https://github.com/Postnn/Clayzor.Lib.Web.Controls/commit/688791bf1c0ca591e37b4d5506b99d4d735d23b6) | [Различия](https://github.com/Postnn/Clayzor.Lib.Web.Controls/compare/e3ab44fa3f99ad2653baef42188b1f910c629753...688791bf1c0ca591e37b4d5506b99d4d735d23b6) |
| Clayzor.Lib.Web.DBSelect | [648bc139612429c4649838923420dd0bef6112d7](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/commit/648bc139612429c4649838923420dd0bef6112d7) | [Различия](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/compare/8a3f49d39e4ec66eec1cfbd2b5f8caf19d78bfae...648bc139612429c4649838923420dd0bef6112d7) |
| Clayzor.Lib.Web.Controls.Tests | [1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/commit/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3) | [Различия](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/1b54d97627304ac794a889e7fc28de6906e689fe...1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3) |
| Clayzor | [742801a789ddb7f0aacc5dc313dcc1eee95cb5b3](https://github.com/Postnn/Clayzor/commit/742801a789ddb7f0aacc5dc313dcc1eee95cb5b3) | [Различия](https://github.com/Postnn/Clayzor/compare/72928b346dabf9d81605ee93bcea5a5c0d2d39a8...742801a789ddb7f0aacc5dc313dcc1eee95cb5b3) |

[Первое обновление ссылок](https://github.com/Postnn/Clayzor/commit/28f45ce71f64a6e1ca1d7509b85ea43a07367b8e) включило четыре модуля. Дополнительная проверка прямого адреса печати второго типа привела к [отдельной правке тестового стенда](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/commit/cc4496a2fa6e4857b3166bdac4492479c1cb3fa3). Приложение Vacation остаётся на `9d5cc188955237e5b1c419c4c9814445ba5e080a`. Исправления редактора получает через общие библиотеки. После [подключения печати](https://github.com/Postnn/Clayzor/commit/7bf2c5c4afd7053a3b4eb6cdac346428accfaa0d) повторная проверка снимков выявила два предупреждения для одного отказа. Их [объединение](https://github.com/Postnn/Clayzor.Lib.Web.Controls/commit/688791bf1c0ca591e37b4d5506b99d4d735d23b6) защищено отдельной [проверкой количества сообщений](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/commit/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3). В [окончательном составе](https://github.com/Postnn/Clayzor/commit/742801a789ddb7f0aacc5dc313dcc1eee95cb5b3) повторно получены все 19 gitlinks из origin. Последующее обновление материалов сдачи не меняет код.

В проверках различаются пять уровней. Модель и bUnit проверяют состояние, разметку и события. Управляемый DbConnection проводит настоящие вызовы Dapper через адаптеры, с синтетическими строками и ответами транзакции. Браузерный стенд использует настоящий Blazor Server, JavaScript регистрации и Firefox с тестовой аутентификацией. На доступных SQL Server разрешено чтение. Штатный Windows-хост сохраняет первоначальную версию процесса. Перенос результатов между этими уровнями ограничен соответствующим сценарием.

## Сопоставление с замечаниями

### R2-01. Блокировка до восстановления

**Ожидание.** При подтверждённой принадлежности ввода неизвестная отправка запрещает любые повторные действия до восстановления значений. Должны оставаться доступны только разрешённые данные для сверки. Ошибка зависимого запроса, другая версия секции, изменение основания и совпадение аудита сами по себе исход записи не доказывают.

**До.** В случае А при передаче защищённого и актуального снимков в новую модель с ID 0 получены IOException и OperationCanceledException из поиска, до установки блокировки. В случае Б при принятой услуге версии 11 восстановление версии 10 прерывалось DocumentConflictException. Ошибки воспроизведены вызовами контракта. Дублирование через штатную рабочую форму не установлено.

**После.** [DocumentPage](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/blob/648bc139612429c4649838923420dd0bef6112d7/Documents/DocumentPage.cs#L283) сначала проверяет штамп, закрепляет [фазу и цель](https://github.com/Postnn/Clayzor.Lib.Entities/blob/32fabed71482f51777863b04da505b6cc980d1b2/Documents/DocumentSession.Write.cs#L50), повторно сверяет допуск и публикует отдельную проекцию. События обычного изменения, загрузка предметных справочников и восстановление сырого DOM при неизвестной записи исключены. Обычный перенос по-прежнему проверяет исходный состав и версию. При временной недоступности допуска возможна только повторная проверка того же защищённого текста. После отзыва допуска сведения снимаются.

- **А.** [Четыре варианта](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentInterruptionTests.cs#L23) охватывают защиту до отправки и ввод после ошибки, исключение и отмену. В каждом случае две новые модели сохраняют Unknown, Blocked и фазу Document. Счётчики после Apply, OK и Sign остаются 1 создание, 1 номер и 0 подписей. Справочник при переносе больше не вызывается. Отдельно пройдены реальная отмена проверки допуска и тайм-аут, [повтор сверки](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentInterruptionTests.cs#L177) и [передача в браузере](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L920). [Снимок заявления](screens-r3/vacation-recovery-1.png) показывает сохранённый ввод отдельно от начальных значений.
- **Б.** В [PendingServiceOnChangedVersion](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderSqlTests.cs#L133) тестовый транспорт принимает транзакцию и теряет ответ. Два варианта выбора снимка, по два переноса. При неизменном аудите услуга 7 переходит с версии 10 на 11, роль 7 остаётся на 10. Единственный DML после исходного наполнения — `services.Update`. На [экране сверки](screens-r3/work-unknown-1.png) названы секция, строка, изменение и количество 3. Сырые JSON, скрытые поля, GUID и стоимость в список сверки не выводятся. Подтверждённая таблица показана отдельно.
- [Основания и исходный URL](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderPolicyTests.cs#L41), [очередь А, Б, В](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/VacationAcceptanceTests.cs#L117) и [снятие видимости](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L1412) проверяют дополнительные границы. У отправленной Б уже в защищённом снимке неопределённый результат, В ожидает. Проверен отзыв чтения независимой области до подключения и после показа. Успешный повтор после доказанного отката проверяет [TransactionBoundaries](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderSqlTests.cs#L37).

Покрытие — DV05-04, DV07-02–04, DV08-04, DV08-08, DV08-12, DV13-09–10, DV17-04, DV18-04, EX-001–003, EX-011, EX-013, EX-019–020, EX-023–026, EX-038–040.

### R2-02. Владелец и ревизия

**Ожидание.** Ввод может получить только новая модель той же живой области, с актуальной ревизией, тем же сотрудником, типом и целью. Две формы создания должны быть независимы.

**До.** Непривязанные страницы использовали совпадающую нулевую пару. Воспроизведён приём снимка с пустым владельцем и нулевой ревизией до потери ответа. В отдельном опыте защитный делегат без чтения Draft оставлял предыдущий снимок пригодным для передачи.

**После.** [Владелец](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/688791bf1c0ca591e37b4d5506b99d4d735d23b6/Components/Documents/ClayDocumentView.cs#L85) атомарно меняет ревизию. Устаревший ответ справочника не может вытеснить защиту другой модели. [Проверены](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentInterruptionTests.cs#L76) экспорт и импорт без области, старый формат, другая область, номер ревизии, фаза и независимое создание. Чтение при смене ревизии покрыто [отдельным испытанием](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentInterruptionTests.cs#L246). Включённый режим использует штатный [RegisterRamHandleAsync](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/688791bf1c0ca591e37b4d5506b99d4d735d23b6/Components/Documents/ClayDocumentEditor.razor.cs#L326). Две вкладки, reconnect и подтверждённый F5 проверены в Firefox. При отключении черновиков нет запроса ключа и нет переноса старого ввода, при создании с очередью данные переданы на постоянный ID. Один номер, одно ядро, одно замещение. DV08-08, DV17-01–04, EX-001–003, EX-027–028.

### R2-03. Номер при присоединении

**Ожидание.** При выборе карточки известны итоговый номер и судьба ручного ввода. Отмена сохраняет исходное состояние.

**До.** Заголовок кандидата мог содержать Т-32, но молчал о судьбе А-1. **После.** [Итоговый вопрос](https://github.com/Postnn/Clayzor.Lib.Entities/blob/32fabed71482f51777863b04da505b6cc980d1b2/Documents/DocumentSession.cs#L393) формируется по повторно прочитанной карточке 32. В [пяти вариантах](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderPolicyTests.cs#L319) проверены отличающийся и совпадающий номера, отмена, автогенерация и режим без номера. Отмена даёт ноль записей, согласие одну запись ядра, во всех случаях ноль выдач номера. Карточка сохраняет Т-32. Ручной вариант моделирует следующий тип. Фактическая выдача такого совпадения сервером для Vacation не заявляется. DV06-01, DV06-04, DV06-06–07, EX-006, EX-029.

### R2-04. Историческая кратность

**Ожидание.** Неоднозначные данные одиночного поля должны быть диагностированы до расчётов, допустимые наборы сохраняются.

**До.** Набор 17 и 18 для поля 6 доходил до SingleOrDefault и общего отказа открытия. **После.** [Проверка кратности](https://github.com/Postnn/Clayzor.Lib.Entities/blob/32fabed71482f51777863b04da505b6cc980d1b2/Documents/DocumentLinks.cs#L74) действует при привязке и перед подстановкой. [bUnit](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderPolicyTests.cs#L359) проверил сообщение с №6, отсутствие команд, ноль чтений RateSource и ноль изменений. Обе исходные связи остались. Ноль и одно значение необязательного поля и согласованный множественный набор проходили и до исправления. DV05-04, DV05-06, DV18-06, EX-008, EX-025, EX-030.

### R2-05. Объяснения по командам и событиям

**Ожидание.** Каждая недоступная операция имеет свою причину. Для снятия завершающей подписи требуется достоверная проверка последствий, включая повтор перед DELETE.

**До.** При OUTPUT 0 причина обычной подписи терялась, а у событий не было собственной причины снятия. При отсутствии поставщика подтверждения полноты интерфейс всё ещё предлагал снятие. **После.** Разделены [решения панели](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/688791bf1c0ca591e37b4d5506b99d4d735d23b6/Components/Documents/ClayDocumentSignatures.razor#L36) и [допуск хранилища](https://github.com/Postnn/Clayzor.Lib.Entities/blob/32fabed71482f51777863b04da505b6cc980d1b2/Documents/DocumentSession.cs#L92). [Проверены](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Documents/Example/WorkOrderPolicyTests.cs#L185) запрет обеих команд нового типа, ограничения пар при OUTPUT 0 и 1, независимость причин у двух событий и отсутствие служебных подсказок в печати. [Firefox](screens-r3/work-sign-reason.png) показывает сохранение обычной подписи при запрете завершения без ролей.

[FinancialDenialBeforeRemoval и UnprovedEffects](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentSignatureSqlTests.cs#L187) различают отсутствие контракта, пустой ответ без подтверждения, изменение состава транзакций, отказ, потерю роли и смену версии. Без контракта на форме ноль финансовых чтений, при прямом вызове контроль в транзакции выполняется и останавливает DELETE. При наличии контракта одно лишь отсутствие строк по-прежнему недостаточно. В отрицательных сценариях ноль удалений. При подтверждённом полном нуле для тестовой роли последовательно сняты две завершающие подписи, четыре чтения и четыре проверки полноты. Для рабочего контура снятие без доказательства полноты остаётся закрыто. DV09-02, DV09-04–09, DV14-07–09, DV18-03, EX-014–017, EX-031–032.

### R2-06. Смена сотрудника

**Ожидание.** Подтверждённая смена сотрудника снимает старое представление. Временная ошибка сохраняет ввод. Утрата только права править позволяет отменить изменения и перейти к чтению.

**До.** В Firefox на исходной сборке новая заполненная форма и изменённая ЭФ 31 после смены роли и Apply оставались на экране с общим отказом. Неправомерная запись не наблюдалась. Новая проверка дополнительно выявила повторное повышение ревизии при том же конфликте правки, мешавшее явному сбросу.

**После.** [Проверка](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/688791bf1c0ca591e37b4d5506b99d4d735d23b6/Components/Documents/ClayDocumentEditor.Commands.cs#L133) выполняется до диалогов и отправки с контролем владельца и ревизии после ожидания. Проверки на границе записи сохранены. [Браузерные случаи](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L1325) меняют 101 на 102 перед кликом без reconnect, для 0 и 31 в обоих режимах черновика. Старых заголовка, полей, истории, диалогов и индикатора присутствия в DOM нет, счётчики записей, номеров и подписей нулевые. При временной ошибке текст сохранён, повторная команда записывает его один раз. В [bUnit](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentRecoveryTests.cs#L94) ввод во время ожидания отменяет устаревшую отправку. В edit-right-reset первая отмена после конфликта возвращает подтверждённое значение только для чтения. После возврата роли обновление вновь открывает правку. DV17-02–04, EX-004–005, EX-033–034, EX-039.

### R2-07. Текст в отфильтрованной строке

**Ожидание.** Ошибочный ввод принадлежит конкретной ячейке независимо от фильтра, локального GUID и совпадающих числовых ключей. Сброс не пишет, исправление отправляет только одну строку.

**До.** Ручная передача в модели при отключённой регистрации оставляла пробел доказательства. Исходная проверка не доказывала потерю текста пользователем. **После.** [Реальная регистрация](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L870) с включённым хранением запрашивает ключ, отсоединяет и повторно создаёт представление с тем же родителем. У исходной строки новый GUID. В двух наборах есть PK 7. Адрес ошибки — `cell/31/services/pk/7/10/Quantity`. Услуга 8 с abc [исчезает из DOM](screens-r3/work-filter.png), остаётся соседняя ошибка xyz. После [возврата](screens-r3/work-restored.png) оба текста с ошибками на месте, у роли ошибки нет. [Сброс](screens-r3/work-reset.png) через общий диалог возвращает 1 и 2 без DML, эффект сохраняется при следующем подключении.

В work-late-reset во время ожидания ответа на сброс введено xyz. Старый ответ отклонён, текст остался у той же строки, следующая явная отмена сработала. В work-correct исправление на 3 даёт только services.Update, версии услуги 7, услуги 8 и роли 7 равны 11, 10 и 10. Указанные номера — первичные ключи. Коды самих услуг на экране — 8 и 9. Фильтр реализован в проекции примера с помощью штатного Tools. DV07-02–04, DV17-02, DV18-02, DV18-04, EX-010–011, EX-035–036.

### R2-08. Отказ после подтверждённого сохранения

**Ожидание.** Различать подтверждённый отказ и потерю ответа. Повторная явная подпись после восстановления допуска относится к сохранённой ЭФ без второй записи шапки.

**До.** [Проверка модели](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentRecoveryTests.cs#L187) прошла уже на R2. ID 31 и текст отказа были верны. В браузере «Обновить» пересчитывало уведомления, ссылка оставалась заблокированной. Оболочка принимала защитное повышение ревизии за новый ввод. **После.** В [том же сценарии](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L1375) к моменту [отказа](screens-r3/refused-after-commit.png) одна запись ядра, ноль подписей, Unknown ложен. Вместо двух предупреждений об одном событии пользователь видит «Документ №31 сохранён. Подпись не добавлена» и подсказку «Обновить» в одном сообщении. Проверка количества предупреждений зафиксировала 2 до изменения и 1 после. После восстановления полномочий, чтения и повторного выбора [подпись 101 за 202](screens-r3/retry-signature.png) относится к 31. Итог — одна шапка, одна подпись, ноль новых номеров. Проверено с RAM и без неё. В lost-signature при потере ответа результат обозначен неизвестным, повтор не предлагается. DV09-04–07, DV14-03, DV14-06–07, EX-012–013, EX-037.

## Границы проверки печати

Прямой запрос `/test/works?Id=31&prn=yes` на первом тестовом хосте вернул интерактивную страницу с 23 элементами script. Компонент проходил проверку рендера в bUnit, но это не доказывало подключение HTTP-маршрута. В тестовой композиции подключён общий UseDocumentPrint. [Work-print](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/Web/scenarios.cjs#L1008) меняет 1 на 3, сохраняет и открывает печать через меню. Отдельный HTTP-запрос читает подтверждённую версию через своё подключение. На [бумажной форме](screens-r3/work-print.png) присутствуют обе услуги, количества 3 и 2, сумма 350,15, роль и штрихкод 31. Вторая запись отсутствует. У Vacation проверены отдельный адрес стенда, обычная печать, [печать с сообщениями](screens-r3/paper-messages.png), пустая выдача и время событий. Отсутствие активных элементов и сценариев проверено в браузере. DV18-06, EX-018, EX-041.

## Регрессия и первая попытка

| Проверка | Успех | Отказ | Пропуск | Всего |
|---|---:|---:|---:|---:|
| R2, 72928b34, первая попытка | 4 972 | 11 | 1 | 4 984 |
| R3, 28f45ce7, первая попытка до уточнения печати стенда | 5 018 | 11 | 1 | 5 030 |
| R3, 7bf2c5c4, первая попытка | 5 017 | 12 | 1 | 5 030 |
| R3, 7bf2c5c4, повтор без параллельной нагрузки | 5 018 | 11 | 1 | 5 030 |
| R3, 742801a7, первая попытка на окончательной версии | 5 018 | 11 | 1 | 5 030 |
| Профиль Vacation, WorkOrder и прямых потребителей | 532 | 0 | 0 | 532 |
| Сопоставимые проверки на исходном коде R2 | 4 | 31 | 0 | 35 |
| Эти же проверки на опубликованном коде R3 | 35 | 0 | 0 | 35 |

Первые пять строк — полный запуск решения без Browser. Код возврата всех пяти запусков равен 1. При сравнении TRX учитывались имена с параметрами, число повторений, состояние и весь текст Message с одинаковыми переводами строк. Пути из StackTrace и время исполнения не сравнивались. Имена, первые строки и SHA-256 сообщений, количества, исходы отдельных переходов, версии, контрольные суммы файлов и браузерные счётчики находятся в [r3-results.json](r3-results.json). Обозначения before, published, final, final-isolated и release соответствуют строкам таблицы по порядку. Сырые TRX с путями машины оставлены локально.

- 11 прежних отказов воспроизводятся с теми же сообщениями. У NaturalPersonFormTests это Audit059Natural и EditPersonDoesNotRewriteAssignments, у PersonLinkedSectionsTests — Pe003LinkDelivery. У PersonLinkFormTests это Audit059Link, Audit069Exit, Pe033DeleteCannotFollowNavigation, Pe059CreateAndEditLink, Pe059Link, R28CommitRollbackFailureBlocksLinkRetry с delete=True, R28DeleteRetriesOnlyDelivery и R28EditRetriesOnlyDeliveryAndRealConflictDoesNotWrite.
- Во всех запусках StoreSoapContractTests.Framework пропущен из-за отсутствия локального клиента legacy и STORES160_CLIENT.
- На 7bf2c5c4 в первом прогоне дополнительно истекло ожидание выбранного узла в ClayTreeStateTests.DefaultFilter_DoesNotBlockSelectionRestore. Одновременно выполнялась проверка DV18. Причина тайм-аута не доказана. Без изменения кода теста и ClayTree выполнены по три прогона класса на 72928b34 и 7bf2c5c4. Все шесть раз прошли 18 из 18. При повторном полном запуске совпали все 11 исходных отказов и пропуск. 46 добавленных тестов прошли во всех прогонах R3. В первом полном прогоне 742801a подтверждены исходные 11 отказов и один пропуск с полным совпадением имён, текстов сообщений и количества. Дополнительного тайм-аута нет.
- Чистая сборка Release на итоговом составе прошла без ошибок, предупреждений 434. На исходной версии 425. Сравнение текстов показало дополнительные повторы NU1902 и NU1903 без новых уникальных сообщений. В обоих случаях 265 предупреждений вне NuGet. Зависимости не менялись.
- Перед реализацией восемь направленных проверок обоих P1 и владельца дали восемь отказов. После изменения все восемь прошли. Расширенное сравнение охватило 35 проверок. В отдельную копию R2 перенесены те же семь файлов проверок и их фикстуры, в синтетическую карту добавлен переключатель кратности для положительного примера. Продуктовый код оставлен на R2. Проверены 226 файлов Entities, 565 Controls, 46 DBSelect и 23 Vacation по git blob ID с учётом окончаний строк. Скрипт clayzor-acceptance подтвердил по именам все 31 переход Failed → Passed. Положительные наборы оснований, существующая обработка неопределённой полноты с поставщиком и модель подтверждённого отказа подписи — четыре исходно успешные проверки.
- DV18 на зафиксированных HEAD дважды собирает проект. На первом шаге 174 проверки заявления, на втором те же 174 плюс 47 WorkOrder. Добавлены только 16 файлов каталога Example. Вне него на обоих шагах 2 006 файлов с одинаковым SHA-256 `462326250f829f128d2730981a890410ae0e2459977ec933efb3a6195a7d15d1`. Разделение фабрик, модели, адаптеров и стенда описано в [руководстве](next-document.md).
- Статический анализ изменённых путей обработал 12 файлов Entities, 5 Controls, 1 DBSelect и 18 поддерживаемых файлов тестов. Замечаний и ошибок нет. Дополнительно проверены сгенерированные Razor-страницы сборкой стенда и фактическими открытиями. Правила Persons/Search — 114 сопоставлений, формы документа — 65, расхождений нет. Профиль Persons прошёл 54 проверки Node. Все 16 файлов test.mjs дали 61 успех. Эти наборы пересекаются.

## Браузер и фактические потребители

На окончательной публикации прошли 68 сценариев Firefox с включённым хранением и 5 отдельных запусков с выключенным, ошибок страницы и консоли по итогам нет. При отключении повторены в том числе смена сотрудника на 0 и 31 и отказ подписи после commit. Сценарии двух режимов пересекаются. В журнале отдельно отмечены ожидаемые разрывы тестового WebSocket с кодом 4000. На промежуточном полном прогоне из 61 сценария зарегистрировано сообщение об отправке до восстановления соединения. Проверка теперь дожидается подтверждения восстановления Blazor по индикатору reconnect. Четыре последовательных повтора по пять сценариев завершились без ошибок. При смене параметра владельца в промежуточном каталоге осталась старая разметка, из-за которой четыре открытия WorkOrder дали HTTP 500. После получения актуальных исходников пройдены и промежуточные проверки, и полный прогон из нового клона.

Обе формы работают через общие компоненты. Проверены сохранение, две вкладки, очистка при F5, reconnect, окно выбора «ЗА», клавиатура и фокус, отмена, поздние ответы, отдельное описание, печать, подтверждённый и неизвестный результат команд. В regression и advanced задействованы прежние потребители UserFilling, выбора сотрудника, лица, формы поиска и таблицы. В тесте WorkOrder наборы читаются через SqlDocumentStore и два адаптера. В JSON поле vacationCounters относится только к заявлению. Команды WorkOrder приведены в workOrderTransport в порядке наблюдения. Значения из рабочего архива не использовались.

Геометрия проверена при ширине 1 920, 1 155, 651, 650, 480, 390 и 320 px. При 1 920 панель и доступная рамка имеют ширину 1 904 px, заголовок 14 px, выбор сотрудника 800 px, поле номера 256 px. Ссылки справа совпадают с верхом заголовка. При 390 и 320 px поля периода перестраиваются в два и один столбец. Горизонтального переполнения формы нет. [Пример узкой формы](screens-r3/new-owner-narrow.png). Дополнительные кнопки переключения представления и имитации отказа в верхней части некоторых снимков существуют только на страницах проверки.

## SQL Server и штатная сессия

- Роль определена через DS_user. Двоичные SID разных серверов не совпадают. На каждом из четырёх подключений местный SID однозначно соответствует тому же коду сотрудника. Рабочее чтение типа 2353 показало восемь привязок, режим 2 и алгоритм 20, признаки защиты и автоматической даты, условие похожести 0. В процедуре записи 91 параметр, ключ int OUTPUT, в процедуре подписей есть smallint OUTPUT. В доступной выдаче нет карточек и тел 2353.
- Живое чтение новой формы прошло, в списке шесть видов отпуска. Для текущего сотрудника нет однозначной организации. Три вызова поиска похожих с разными параметрами не вернули строк. Реальная выборка 35 кандидатов совпала с Users по порядку и точечному разрешению всех 35 ID. Кандидата только с обратной связью нет. Календарь содержит 1 097 записей для девяти территорий. Для предка и потомка нет совпадающего праздника. В регионе 188 за 20–23 февраля 2027 получено три дня, выход 24 февраля.
- fn_Подчинённые для текущей роли пуст. Наличие прав на объекты и активного триггера замещений не подтверждает возможность изменить запись конкретного заявителя. Изменения рабочих данных, схемы, прав и настроек доступа исключены. На DS_doc [DocumentTransactionProbe](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1e73e5cb94b5c5b0ca20028881c75c9c1dceffe3/Vacation/DocumentTransactionProbe.cs) дал @@TRANCOUNT 1, SQL 245 на второй команде чтения, одно сообщение и 0 после отката. Этот опыт не доказывает откат реальной записи. DV08-05 остаётся заблокированным.
- Основной Launcher на 5099 подтвердил DocsVacation, пресеты, путь и порт. Фактическое открытие из дерева в отдельном браузере привело на `http://localhost:5029/Holiday.aspx?id=0`. Штатный Release Codex в bin/Release/net10.0, PID 17156 версии 1.0.0+9d5cc188955237e5b1c419c4c9814445ba5e080a, оставлен владельцу. Это версия R2. Без учётных данных ответ 401 Negotiate. Хеш основного реестра до и после открытия совпал. Принудительный вход и смена настроек не выполнялись.
- Временные процессы Users 5022 и Persons 5024 на закреплённых версиях также дали 401 Negotiate для карточки и поиска без учётных данных. В настройках Vacation нет URI_wiki_help. HEAD по пути Vacation/Holiday.aspx относительно адреса справки соседнего приложения дал 404. Временные экземпляры, включая браузерные стенды 15429 и 15430, остановлены после сверки принадлежности. Слияния, IIS и работы с DocView не выполнялись.

## Открытые проверки

В [review.csv](review.csv) у каждого ID отдельно приведены наблюдение и следующий шаг. Текущие условия не позволили перевести в PASS ни один из 32 прежних открытых случаев. В группе DB 30 позиций. Ещё две зависят от окружения приложения.

| Условие | ID | Что нужно для проверки |
|---|---|---|
| Другая роль и реальные состояния типа | DV02-02, DV02-03, DV02-04, DV02-05, DV02-07, DV02-08 | Подготовленные роли и выделенные документы для проверки отказов и эффектов процедуры |
| Чтение существующего документа | DV05-01, DV05-02, DV05-05 | Разрешённые и недоступные экземпляры 2353 с контролируемым содержимым |
| Номер и присоединение | DV06-02, DV06-03, DV06-05 | Разрешённая выдача номера и положительная выдача совпадений |
| Запись и конкурентность | DV08-01, DV08-02, DV08-03, DV08-05, DV08-06, DV08-07, DV08-09, DV08-13 | Отдельный контур SQL Server с разрешённым DML, независимым чтением после отката и одноразовыми карточками для удаления |
| Подписи | DV09-01, DV09-03, DV09-10 | ЭФ в разных состояниях с согласованным представительством |
| Реквизиты и выбор | DV11-01, DV11-05, DV11-10 | Различные ключи, должности и связи на границах, кандидат только с обратной связью |
| Календарь и замещения | DV12-02, DV13-05, DV13-06, DV13-07 | Праздник у предка и потомка, тестовая роль с подчинёнными и разрешённые записи замещения |
| Адресаты и Windows | DV16-04, DV20-01 | Доступные справка и досье, отдельное разрешение заменить сохранённый R2 и открыть R3 в штатной авторизованной сессии |

BLOCKED — DV05-01, DV08-03, DV08-05, DV08-07, DV08-09. Остальные 27 открытых позиций имеют статус PARTIAL. Эталон cases.csv и проверяющий сценарий сохранены. Для 155 DV и EX-001–022 проверено равенство исходных четырёх столбцов с R2. Добавлены EX-023–041. Получено 164 PASS, 27 PARTIAL, 5 BLOCKED, ноль FAIL и NOT_RUN. Штатный режим структуры вернул 0, режим review вернул 2 с перечислением открытых условий. Это не решение о независимой приёмке.

## Воспроизведение

В проверке использованы .NET SDK 11.0.101 с целевой платформой net10.0, Python 3.14.11, Node 26.15.1 и playwright-core 1.66.1 с Firefox. Нужен доступ к закрытым модулям. Работайте в отдельном клоне с закреплёнными gitlinks, чтобы не перезаписывать файлы действующего приложения. Временный каталог результатов создаётся вне копии.

```powershell
$env:DOTNET_PROCESSOR_COUNT='4'
$out=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
git submodule update --init --recursive
git submodule status --recursive
dotnet build Clayzor.sln -c Release --no-incremental -m:2 -nr:false
dotnet test Clayzor.sln -c Release --no-build -m:2 -nr:false --filter 'FullyQualifiedName!~Browser' --results-directory $out.FullName --logger 'trx;LogFileName=full.trx'
$tests='tests/Clayzor.Lib.Web.Controls.Tests'
$filter='(FullyQualifiedName~Vacation|FullyQualifiedName~WorkOrder|FullyQualifiedName~DocumentSectionsTests|FullyQualifiedName~DocumentRecoveryTests|FullyQualifiedName~PersonSearch|FullyQualifiedName~UsersSearchTests|FullyQualifiedName~ClaySelect|FullyQualifiedName~UserFillingR2Tests|FullyQualifiedName~ClayNumber|FullyQualifiedName~ClayEditorToolbar|FullyQualifiedName~EmployeeReplacementHistoryTests|FullyQualifiedName~DocumentSelect|FullyQualifiedName~EmployeeSelect|FullyQualifiedName~PersonSelect|FullyQualifiedName~ClayDraft|FullyQualifiedName~ClayEditorFocusScopeTests|FullyQualifiedName~DocumentContractTests|FullyQualifiedName~DocumentSignatureSqlTests|FullyQualifiedName~DocumentFinancialContractTests|FullyQualifiedName~DocumentInterruptionTests|FullyQualifiedName~DocumentSql|FullyQualifiedName~DocumentPrint|FullyQualifiedName~DocumentTest)&FullyQualifiedName!~Browser'
dotnet test $tests -c Release --no-build -m:2 -nr:false --filter $filter --results-directory $out.FullName --logger 'trx;LogFileName=profile.trx'
python -X utf8 "$tests/Documents/verify_example.py"
python -X utf8 -I scripts/agents/ClayzorUiCheck.py run --profile persons
$nodeFiles=Get-ChildItem $tests -Filter '*.test.mjs' -Recurse -File | Where-Object { $_.FullName -notmatch '\\(bin|obj|node_modules)\\' } | ForEach-Object { $_.FullName }
node --test --test-concurrency=2 @nodeFiles
python -X utf8 promts/Vacation/checks/check.py
python -X utf8 promts/Vacation/checks/check.py --review promts/Vacation/evidence/review.csv
```

Для 35 сопоставимых проверок замените фильтр профиля на следующий. Список тестов и контрольные суммы семи файлов в `transitionTestFilesSha256LF`. Для исходного опыта файлы берутся из R3, реализация из R2. У тестового определения WorkOrder.Create на R2 добавляется только необязательный аргумент `bool multiple=false`, который задаёт кратность поля Basis и одноимённого BasisRule. Подмена кода обработки документа в исходной копии не нужна.

```powershell
$filter='(FullyQualifiedName~PendingCreateWithoutDirectory|FullyQualifiedName~PendingServiceOnChangedVersion|FullyQualifiedName~NoImplicitDraftOwner|FullyQualifiedName~StaleBeforeProtectionAndIndependentTabs|FullyQualifiedName~NumberWhenJoining|FullyQualifiedName~AmbiguousHistoryBeforeProjection|FullyQualifiedName~ValidBasisHistory|FullyQualifiedName~DenialPerSignatureCommand|FullyQualifiedName~DenialBelongsToEvent|FullyQualifiedName~FinancialDenialBeforeRemoval|FullyQualifiedName~ActorBeforeCommand|FullyQualifiedName~AccessProbeDoesNotConsumeNewInput|FullyQualifiedName~ConfirmedSignRefusalAfterCommit|FullyQualifiedName~RetryProtectedReview|FullyQualifiedName~PendingQueueReview|FullyQualifiedName~SupersededDuringDirectoryRead|FullyQualifiedName~PendingCreateWithInitialBasis|FullyQualifiedName~DeniedNewFormShowsBothReasons|FullyQualifiedName~RevokeIndependentReadAfterReview|FullyQualifiedName~LegacyUnboundSnapshotBeforeSend)&FullyQualifiedName!~Browser'
```

Браузерный опыт. Используйте свободный порт, при проверке выбран 15429. Первая консоль запускает тестовый хост в отдельном процессе. Вторая консоль из корня запускает сценарии при доступных playwright-core и Firefox. На альтернативном порту тестовые страницы открываются напрямую. Штатный Launcher проверяется отдельно.

```powershell
$tests='tests/Clayzor.Lib.Web.Controls.Tests'
$f=python -X utf8 "$tests/Vacation/Web/prepare.py" --port 15429 | ConvertFrom-Json
dotnet build $f.project -c Release -m:2 -nr:false -p:BuildProjectReferences=false -p:NuGetAudit=false
$env:ASPNETCORE_ENVIRONMENT='Development'
Push-Location $f.dir
try { & $f.exe } finally { Pop-Location }
```

```powershell
$env:VACATION_TEST_PORT='15429'
$runner=Resolve-Path tests/Clayzor.Lib.Web.Controls.Tests/Vacation/Web/scenarios.cjs
$out=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Push-Location $out.FullName
try { node $runner } finally { Pop-Location }
```

Для второго запуска подготовьте отдельный стенд с `--port 15430 --no-drafts`, измените VACATION_TEST_PORT в процессе Node на 15430 и передайте сценарии `draft-off work-no-draft actor-command-0 actor-command-31 refused-after-commit`. Остановите только созданные стенды. Испытания не требуют изменения основного Launcher или рабочего web.config.
