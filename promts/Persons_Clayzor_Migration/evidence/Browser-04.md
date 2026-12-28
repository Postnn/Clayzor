# Persons · Browser 04 · #166

Дата: 28.12.2026. База Clayzor `df1e9620ff111a1594cf35ad32fe68963c7d4405`; Persons `0d2951af983e9efc722dfb2da26a64a4f22e9842`; тестовый модуль `5dc292dfa8d71cc7dbcb435698bdbd4e2549d806`. Продуктовый код и тесты в этом проходе не изменялись.

Собственные Development-экземпляры: Persons `http://localhost:15240`, Users `http://localhost:15241`. Chrome 159, CDP, масштаб 100%, DPR 1, основной viewport 1920×1080. Сценарии — `browser04-*.json`, исполнитель — `browser04-cdp.mjs`. Пользовательские процессы 5022/5024/5026 не использовались.

Рабочие JSON, PNG и PDF содержат данные доступного стенда и не публикуются. Локальный каталог: `%TEMP%/clayzor-persons-browser04`. В отчёте сохранены только обезличенные результаты и контрольные суммы.

## Браузер: реальные страницы и чтение

| Сценарий и вход | Ожидание | Факт | Способ и доказательство | Итог |
|---|---|---|---|---|
| Поиск: первый вход, пустой запрос и несуществующее значение | Первый фокус в поиске; явный пустой запрос даёт строки; отсутствующее значение — пустую выдачу | Фокус, 30 строк и пустая выдача корректны | `browser04-search.json`; `search-full.json` | PASS |
| Поиск: `А Б`, `D'Arcy`, `A&B` | Текст сохраняется, нет ошибки разбора | Все три ввода прошли | `browser04-search-special.json`; `search-special.json` | PASS |
| Сортировка и страницы | Nickname ASC→DESC, переход на страницу 2 | Получено 30 строк, страница 2 из 78; текущее чтение — 2338 записей | `search-full.json` | PASS |
| Поиск на 1366 и 360 | Нет перекрытий и потери содержимого | На 1366 порядок сохранён. На 360 результаты начинаются с `top=558.5`, а фильтры продолжаются до `bottom=693.25`; видно наложение | `browser04-search-mobile.json`; `search-mobile.json`, PNG | **FAIL B04-04** |
| Обычный вход из строки поиска | Открывается досье выбранного ID | Новая вкладка `Dossier.aspx?id=4981&clid=0` | `browser04-browse.json`; `browse.json` | PASS |
| Вход по сотруднику | `employeeid=4` открывает связанное лицо | Заголовок соответствует лицу `id=5`, разделы загружены | `browser04-employee.json`; `employee-entry.json` | PASS |
| Вызов из Users | Открывается связанное лицо | Users `user?id=4` создал вкладку Persons `Dossier.aspx?id=5` | `browser04-users.json`; `users-to-persons.json` | PASS |
| Одиночный выбор `returnFormat=items` | После свежей проверки возвращается один выбранный ID/label, досье не открывается | Ровно один возврат с заданным `requestId`, ноль `open` | Реальная страница, локальный JS-перехватчик: `browser04-picker.json`; `picker.json` | PASS |
| Отмена выбора | Один `close`, ноль значений | Получено 1/0 | Локальный JS-перехватчик: `browser04-picker-cancel.json`; `picker-cancel.json` | PASS |
| Досье 7 и 5, разделы | Видны доступные непустые разделы, работают меню | Досье и три доступных раздела загружены; состав «Вид» и «Добавить к лицу» получен | `browser04-dossier-sections.json`; `dossier-sections.json` | PASS с B04-02 |
| Меню «Лицо»: мышь после стабилизации | Клик открывает меню | После паузы 2 с физический клик открыл панель; `printVisible=true` | `browser04-menu-click-controlled.json`; `menu-click-pass.json` | PASS |
| Меню «Лицо»: Enter после стабилизации | Enter на сфокусированном корне открывает меню | После паузы 2 с, Enter и ожидания 2 с панели нет | `browser04-menu-enter-controlled.json`; `menu-enter-final.json` | **FAIL B04-02** |
| Меню «Лицо»: ArrowDown | Меню открывается с клавиатуры | Панель и «Печать» видимы | `browser04-menu-arrow-controlled.json`; `menu-arrow-final.json` | PASS |
| Команда «Печать» | Одна команда вызывает один `window.print` | Ровно один вызов, повторной команды через 1 с нет | Локальный счётчик `window.print`: `browser04-print-command.json`; `print-command-stable.json` | PASS |
| Печать досье, A4 PDF | В PDF попадают заголовки и тела видимых разделов | В print media `.clay-entity-form-layout` имеет `display:none`, высота 0; PDF — одна пустая страница, 1117 байт | `browser04-dossier-pdf.json`; `dossier-print-final.json`, PDF | **FAIL B04-01** |
| Досье на 1920/1366/1155/360 | Нет горизонтального переполнения | `documentWidth == innerWidth` на всех четырёх ширинах | `browser04-dossier-layout.json`; `dossier-layout.json` | PASS |
| «Реквизиты» без бизнес-проекта | Пункт отсутствует | В меню лица 7 есть «Печать», нет «Реквизиты» | `menu-arrow-controlled.json` | PASS |
| Открытие исторических реквизитов | Карандаш версии открывает выбранную версию | Создана вкладка `Requisites.aspx?id=281&personID=7&type=1...` | `browser04-requisites-open.json`; `requisites-open.json` | PASS |
| Исторические реквизиты на 1920/1155/360 | Версия читается, поля доступны, нет переполнения | 12 полей, выбран период до 22.06.2005; 1155/360 без переполнения | `browser04-requisites.json`; `requisites-final.json` | PASS |
| Создание ЮЛ | Первый фокус; OK до ввода недоступен; Refresh и Escape сохраняют ввод; Reset восстанавливает | Все состояния получены; 360 без переполнения | `browser04-juridical.json`; `juridical-scenario.json` | PASS |
| Создание ФЛ, неверная дата | Ввод сохраняется, `31.02.2026` отклоняется, Escape закрывает Cancel без потери ввода | Ошибка показана; контрольный один Escape при фокусе на кнопке диалога закрыл его через 2 с, ввод сохранён | `browser04-natural.json`, `browser04-natural-escape.json`; `natural-escape-controlled.json` | PASS |
| Подсказка неверной даты после закрытия диалога | После завершения анимации и клика в фамилию видимой подсказки даты нет | Через 1 с после закрытия фокус переведён в фамилию; через 1,5 и 15 с видимых tooltip нет; на 360 `documentWidth=360` | `browser04-natural-tooltip.json`; `natural-tooltip-settled.json` | PASS |
| Выбор ОПФ ИП | Список содержит ИП, выбор показывает регистрационные поля | «Индивидуальный предприниматель» выбран, ОКВЭД и связанные поля появились; фамилия сохранена | `browser04-ip-selected.json`; `ip-options.json` | PASS |
| Период новой карточки: 02.02 → 01.02 | Ошибка до чтения/возврата, даты сохраняются | Сообщение о неверном периоде, обе даты на месте, ноль возвратов | `browser04-card-period.json`; `card-period.json` | PASS |
| Контакт `idClient=7`, тип 20 или 54 | Тип выбирается либо показывается понятная причина | Выбранное значение пусто, вариантов нет, остаются адресные поля типа 0 | `browser04-contact.json`; `contact-final.json` | **FAIL B04-03** |
| Контакт без фильтра типов | Справочник доступен | Список также пуст; молчаливый откат сохраняется. Причина пустого ответа источника не установлена | `contact-unfiltered.json` | **FAIL B04-03** |
| Users: рабочее место | Переход из карточки открывает форму | `Location.aspx?id=4`, поле рабочего места доступно | `browser04-users-forms.json`; `users-forms.json` | PASS |
| Users: замещения | Открываются история и новая карточка | `replacements.aspx?id=4`, затем `userFilling.aspx?uid=4`; обе формы видимы | `users-forms.json` | PASS |

## Имитация и компонентные проверки

Эти результаты отделены от браузерной интеграции. Они подтверждают сложные состояния без записи и внешних вызовов.

| Область | Проверка | Результат |
|---|---|---|
| P30 / PE-072 | `Audit059|PersonContactActualTests`: отмена, исчезнувший последний контакт, одно обновление и предупреждение, отзыв доступа, задержка, смена лица/сотрудника, ошибка Refresh, однократность | 28/28 PASS, имитация |
| P30 / P37 / P45 | Контакты, рабочие места и замещения: смена владельца, старый ответ, потеря ACK, повторная доставка без повторной записи, отмена после Apply | 61/61 PASS, имитация |
| Профиль Persons | Все профильные не-Browser тесты | 1099/1099 PASS |
| Общая регрессия | `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName!~Browser'` | 4695 passed, 0 failed, 1 прежний skip `StoreSoapContractTests.Framework` |
| UI Persons | Структурные проверки, Node, .NET | 114; Node PASS; 14/14 |
| Темы и плотность | `ClayFieldComputedStyleBrowserTests|ClayFormHelpBrowserTests`, ChromeFixture | 2/2 PASS на компонентном уровне, включая вычисляемые стили двух тем |

Постоянные настройки в реальном интерфейсе не переключались: это вызывает сохранение. При проверке сворачивания досье до чтения обработчика были инициированы два штатных сохранения настройки разделов; второй клик восстановил исходный набор. Последующие такие действия выполнялись только на имитации.

## Новые дефекты следующего прохода

Это новый список #166; прежние реестры и принятые ID задним числом не изменялись.

- **B04-01, высокий, P18-A:** пустая печать досье. В общем `Controls/wwwroot/css/clay.css` правило `@media print .mud-main-content > *:not(.clay-grid-printing)` скрывает корень формы и выигрывает каскад у `Dossier.razor`. Дополнительно общий селектор `button` в печати досье скрывает заголовки секций. Затрагивает общий компонент/CSS; перед исправлением нужно согласование владельца и проверка других потребителей.
- **B04-02, высокий, P13:** корневое меню досье не открывается Enter на сфокусированной кнопке после стабилизации, но открывается физическим кликом и ArrowDown. Код общего `ClayNavigationMenu`; исправление только через владельца общего компонента. Ранние клики до стабилизации не засчитаны как дефект.
- **B04-03, высокий, P30/P34:** Contact не сообщает о пустом справочнике типов и молча показывает состояние типа 0 с адресными полями. Без фильтра список также пуст. Не утверждается причина нуля строк в источнике.
- **B04-04, средний, P07/P08:** на ширине 360 результаты поиска перекрывают фильтры. Численные границы приведены выше. Причина по независимому чтению — ограниченная строка сетки `ClayTreePanel` и выход содержимого за её пределы; общий CSS передаётся координатору.

## Ограничения и точный остаток

- Живой legacy-интерфейс не найден. Эталонные исходники `Kesco.App.Web.Mvc.Persons` `20eb6b4fe7a410a3ae3350967151f177886db2a7` разобраны независимым субагентом; прямое визуальное сравнение остаётся **BLOCKED**. По одним исходникам визуальный PASS не выставлялся.
- Многостраничная печать и проверка каждого листа **BLOCKED** после B04-01; подходящего длинного досье с 30–50 строками также нет. Локальный PDF получен на реальном коротком досье, без физической печати.
- Множественный выбор с реальным вызывающим окном, фактическая доставка и возврат фокуса, две разные Windows-личности и изоляция двух пользователей **BLOCKED** по доступному окружению. JS-перехватчик подтверждает только аргументы и число вызовов из реального обработчика, а не доставку в `opener`. Соответствующие контракты и отложенные ответы остаются на уровне имитации.
- Запись бизнес-данных, неопределённые исходы, реальный ключ WhatDo=1, P28-B, P39, внешние маршруты звонка/письма, ASMX/P41-B и Q02 не запускались. P41-B и Q02 остаются **BLOCKED** по прежним внешним зависимостям.
- После серии сеансов собственный Persons зафиксировал таймаут пула SQL при чтении реквизитов. Процесс был перезапущен; повторный прогон прошёл. Это наблюдение среды, отдельный дефект продукта по нему не установлен. Ранние клики меню до стабилизации, один незакрывшийся Escape без контрольного фокуса, транзитный tooltip и однократный баннер отмены в исходном поиске не включены в дефекты: контрольные повторы дали PASS либо не воспроизвели симптом.
- Q01 получил браузерные доказательства фокуса, клавиатуры, окон, печати и визуальных режимов, но полный PASS не присвоен из-за перечисленных дефектов и внешних критериев. VERIFIED остаётся за #149/#153.

## Контрольные суммы локальных доказательств SHA-256

| Файл в `%TEMP%/clayzor-persons-browser04` | SHA-256 |
|---|---|
| `dossier-print-final-5-a4.pdf` | `019f281e32a4adf6375a0ea07741f5443c8fa6d1caeaad21348caca27081c6c7` |
| `dossier-print-final.json` | `27e331b855439195d952e5d2229e24a2e97aff762094c1134c919bec074faa06` |
| `menu-click-pass.json` | `c93effe403b2650676fbf8f42586bd7abf7d1edab7648fb831a40e78805c0b28` |
| `menu-enter-final.json` | `b3a0ecd180ab3bed1d2c5a204db669918be3deaaebd55f2fb966b29d8da7e5fe` |
| `menu-arrow-final.json` | `9b42b4e474ea36c9f4c2845bd760ca8b9e5357539a30691665975445cbcc3787` |
| `print-command-stable.json` | `cbc230c5d01a50425a0b96cdecc46ebeda62137602d57f34ac3831d7aafd9195` |
| `search-mobile.json` | `0ad681f0eb24226b039c9eb6dddedb2a3a2c1ff3f1ab1d3e952e2b59e5ffc6e0` |
| `contact-final.json` | `e01fe9359d444a68da2981ffa189a01b473d64b4dbd1f9b94d05397690060552` |
| `contact-unfiltered.json` | `bdbcb2cdc0df46cfbe1c0d47934ed3ff6d60acd286b27b4d4da96e0931d881c0` |
| `natural-overflow.json` | `b653b998dcce91f180fa4ed0818f1d35062ce81a0e62850e44624cac90c9fe95` |
| `natural-final.json` | `29e8a57088271702508ce321bac710760b8b145a636e4b0a8b37c550b34cafe7` |
| `natural-tooltip-settled.json` | `93ce671f073543702b916acfae77edb667f27105fd3bc584eb4ac1c7d6a0a3eb` |
| `natural-escape-controlled.json` | `14dc12d91e182483dd91e9fb14a5431f3de02af7ef1f94a3eb1a7a66ef5a6a9d` |
| `picker-final.json` | `3cfecff2fa7e2bb51ccd940838822391d65301319a2d4ac97fa9569325300400` |
| `picker-cancel.json` | `473889af2805e56903ad46ba3d74e9f09294ac316229b864d07b1291fcbc7c77` |
| `browse-final.json` | `a1527194ffef216bdb71125c80357d8ff6d510f141dbae82f0453c481534df13` |
| `users-to-persons.json` | `57a4679ba895f3aea08e81fef21f699b8bb1b66d359e69eb10c8e1d52b59fcda` |
| `users-forms.json` | `81f00386a37917993dd9b62441cc797423164c17f7b0bcc043c009dbff4b9c7e` |
| `requisites-final.json` | `d6b9a0f9de27ff29d1b25b8dfa57f36230f01d531d7fcbd82c5b3cb65b0471e8` |
| `ip-options.json` | `f8c046b855358b92afd941c45dd6e223861a77b16b24b27a79faec6862fb6460` |


# Browser 04 R2 · исправление B04-01–B04-04 · #168

Дата: 28.12.2026. База после пятого merge: Clayzor `9ab5f810050cd1ec149812e253fca7edce0e2e31`. Опубликованные исходники: Persons `7907813428390eae88dc93c4f650fb287f49bc24`; Controls.Tests `77b5452e500436de8595319f0a1c77ca47ecd75b`. Controls остаётся на общей ревизии `56c8f4f2761cc90b064fc6725ac47945cb7878b2` и не изменялся.

Все шесть браузерных сценариев выполняются на настоящих страницах Persons в Chrome через CDP, но на обезличенном `ScriptedConnection`. Для каждого экземпляра создана собственная фикстура; реальные SQL-подключения, получатели, журналы и сохранение темы/плотности отключены. Настройки темы и плотности хранятся только в памяти. Preflight и postflight после остановки Chrome требуют `realSqlConnections=0`, `realRecipientCalls=0`, `serverSettings=in-memory`, `unknownCommands=[]`. Отдельный тест `PersonsBrowser04IsolationTests` проводит запись настройки и вызов независимого `DbManager` строго через фиктивный транспорт.

| ID | Подтверждённая исходная проблема | Исправление и регрессия | Браузерный результат R2 |
|---|---|---|---|
| B04-01 | Печать скрывала форму и давала пустой PDF. Дополнительные ревью выявили сырые служебные значения и печать во время обновления секции. | Persons формирует печатный HTML из всех доступных строк, включая свёрнутые секции; использует экранные `DisplayText`, `LocalizedInfoCaption`, `CardDate`, `ContactText`; запрещает печать при `Loading`. Production JS создаёт print root, один раз вызывает нативную печать и очищает root по `afterprint`. Регрессии: `PersonDossierP12Tests.Print*`, `P18DocumentMenu`, три ChromeFixture. | Длинное досье: 2 непустые страницы A4, все `ROW-001..040`; короткое: 1 страница A4; тёмная тема и свёрнутая секция: 2 страницы, тёмный текст на белом. Нативная печать вызвана один раз без HTML-аргумента, root и класс удалены после `afterprint`. PASS |
| B04-02 | Прежняя эмуляция не воспроизводила полноценный нативный Enter; продуктовый дефект после корректной эмуляции не подтверждён. | Исправлен тестовый runner: CDP `Input.dispatchKeyEvent` с `keyDown`, `text`, `keyUp`; проверяются `keydown`, `keypress`, `click`, `keyup`, `defaultPrevented` и одно открытие. Продуктовый Enter и общий `ClayNavigationMenu` не изменялись. | Нативная кнопка и меню «Лицо» получили полную цепочку событий; меню открылось ровно один раз; повтор и Tab работают. PASS |
| B04-03 | Пустой/недоступный справочник приводил к типу 0 и адресным полям; первый выбор типа мог потерять `personcontacttext`. | Тип ограничен фактическим справочником 1..54; ошибки и пустой справочник блокируют запись/preview; тип 0 не показывает адрес; первый выбор сохраняет прежние реквизиты. Независимый `DbManager` изолирован DI-фабрикой, production fallback прежний. Регрессии `ContactFormR2Tests.B0403*`. | Пустой справочник показывает причину, не создаёт адрес и не разрешает сохранение. Сохранность `personcontacttext`, прежних реквизитов и поздних ответов проверена компонентными тестами. PASS |
| B04-04 | На 360 px фильтры перекрывались результатами. | Локальная `.persons-search-filters-scroll` в Persons получает собственную прокрутку; общие CSS/ClayTree/ClayGrid не изменялись. | На 360 px проверены границы, отсутствие перекрытия, реальный `scrollTop`, `elementFromPoint`, CDP-клик по нижнему фильтру, Tab, resize, 45/0 строк, темы и плотность. PASS |

## Проверки R2

- Адресный Release-набор: **29/29 PASS**, включая шесть Chrome/CDP-сценариев, B04-03, изоляцию, P18 и совместимость `window.print(string)` со Stores160. TRX: `browser04-r2/browser04-r2-final.trx`.
- `dotnet build Clayzor.sln -c Release --no-restore -m:1`: **0 ошибок**, 63 существующих/NuGet-предупреждения. Первый параллельный запуск прервался рабочим узлом MSBuild; последовательный повтор успешен.
- Persons UI: contract **114/114**, Node **54/54**, .NET **14/14**. Скан семи изменённых UI-файлов: `errors=0`, `review=12` (`UI12/UI26/UI24/UI04/UI15`); это статические сигналы, браузерные и профильные проверки перечислены отдельно.
- `verify.py`: 63 задания, 219 критериев, 1003 ссылки; `verify_tests.py`: **6/6 PASS**. `check.py audit`: один прежний REVIEW P30 `КонтактыАктуальность`, статусы не менялись.
- Два независимых read-only ревью субагентов подтвердили закрытие всех найденных блокеров после последних исправлений. Merge, R6, IIS и развёртывание не выполнялись.

## Обезличенные свидетельства R2 · SHA-256

Файлы находятся в `evidence/browser04-r2/`; JSON содержат только синтетические данные и манифесты изоляции.

| Файл | SHA-256 |
|---|---|
| `b0401-print-10-long-print-before-pdf.png` | `e0b51b89688774a8569a8f8c75750b3aa534d42863fd351e474d0e74e130e423` |
| `b0401-print-11-long-a4.pdf` | `07bbf076efe3393d0102e35b35217a62ddaea97476eca619458a027bfd0a5686` |
| `b0401-print-collapsed-12-collapsed-dark-print.png` | `2ba13c5be22c39d1ad517972cdbbd7b8b574e8c98a1fd62bc201ffb18f1bd8a0` |
| `b0401-print-collapsed-13-collapsed-dark-a4.pdf` | `121919b15ff0619486b6f75a1b64da29f545a7732424898ddaf3301144270d6f` |
| `b0401-print-collapsed.json` | `0288f4cbc64aae3c6251eebf1fb62a67dff5800672af8601c200971a35feaf59` |
| `b0401-print-short-10-short-a4.pdf` | `8b17678de8b60daaa27a4cbd5b6b66392829bc72ef08a12591b4d1ad4ceac53e` |
| `b0401-print-short-15-short-screen.png` | `3d5f92c7fc47a32cb7fc086f6a6587a61b4d55cfb7613ee44d09b049b69e824f` |
| `b0401-print-short.json` | `6bb3d700a5a47952b5232f98d600f9a9df14c963e2c5dcb3d89cd802bbdc4a11` |
| `b0401-print.json` | `10ffe3ef717fe56af2a15e51c53afa82051ca0c5872d3acac166d9a707a06db0` |
| `b0402-enter-35-enter-final.png` | `0e15a8d02c8d04fdfcc7c7a72225317b327918b3ae92d24304d87a912e51876c` |
| `b0402-enter.json` | `402b6485f4433ced7efc690266b2a496df26c1ddf4e05a668dd6b0e3390e0466` |
| `b0403-contact-empty-10-contact-empty.png` | `e7fe5e092b0f210dba9f957e43d123a9610e4a968a336fe85d9befb8cd314430` |
| `b0403-contact-empty.json` | `4533df7277f8f8884b02eb825cba2f0cad13fc80d3a02fe52e425b83826e6bb7` |
| `b0404-search-mobile-25-mobile-dark-compact.png` | `c4afc3cd5755c1eba62f7ae2370da40526f5b73a02b63a2a2bee896793ee37b7` |
| `b0404-search-mobile-43-mobile-empty-dark-compact.png` | `5d811d4c86984002460c8c40d0375c5761c657e63e861f741705ee5cea586f9b` |
| `b0404-search-mobile.json` | `85c4c310c96007931d047b3cc57e54047016c62431cf03eb35cfd890d50d9926` |
| `browser04-r2-final.trx` | `7e119e86af2d67decc92d832c9d1c00fcd5c9608a26b6aa844086021159cf801` |


## Общий небраузерный набор на опубликованном коде

`dotnet test ... -c Release --no-build --filter 'FullyQualifiedName!~PersonsBrowser04Tests'`: **4716 passed, 11 failed, 5 skipped**. Обе новые печатные регрессии входят в passed. Все 11 падений относятся к прежним `PersonLinkFormTests`, `PersonLinkedSectionsTests.Pe003LinkDelivery` и `NaturalPersonFormTests`: после обновления общей базы `ClayChanged` запрашивает авторов через `EmployeeSearchData`, а старые очереди `ScriptedConnection` не содержат этих ответов. Тот же результат был воспроизведён до финальных исправлений печати; новых групп сбоев нет. Посторонние фикстуры и общие компоненты в рамках #168 не изменялись. TRX: `%TEMP%/clayzor-browser04-r2-published/nonbrowser-published.trx`.


# Browser 04 R3 · исправление независимой приёмки · #168

Дата: 28.12.2026. База R2: Clayzor `4e48baa6a383eeccc2d7edfbaeeba810ae988632`, Persons `7907813428390eae88dc93c4f650fb287f49bc24`, Controls.Tests `77b5452e500436de8595319f0a1c77ca47ecd75b`. Итоговые опубликованные модули: Persons `a400dc5c8e768dd4538dee079d5eb70194a9a705`, Controls.Tests `da9af589f0e0ea675589c784e12315a965331f87`. Материалы R2 сохранены без изменения.

## Результаты по обязательным замечаниям

- **B04-01 · FIXED.** `BuildPrintHtml` пропускает недоступные, ошибочные, загружаемые, неизвестные и пустые разделы; `DefaultSectionView` сохранён. Скрытый `LinkText` при `Link<=0` и подпись `Дата@` исключены, доступные видимые и свёрнутые строки остаются. Пустое досье не вызывает печать. Production JS хранит одну активную сессию, очищает root/class/listener при повторе, `afterprint` и исключении; старый callback не очищает новую сессию. Печать ClayGrid через отдельный iframe не перехватывается. Проверки: `UnknownViewNameIsSafeText`, `PrintOmitsHiddenLinksAndUnavailableSection`, `PrintSkipsEmptyDossier`, `PrintUsesDisplayFormattingForContactsDatesAndHtml`, шесть Node-тестов и шесть Chrome-сценариев печати. В HTML/PDF отсутствуют `secret-unknown`, `secret-denied`, `hidden-zero`, `Дата@`, `PRINT-UNKNOWN-SECTION`, `PRINT-DENIED-SECTION`; присутствуют доступные `ROW-001..040`, `visible-link`, `row-positive`, `01.01.2024`.
- **B04-03 · FIXED.** Тип 0 отделён от адресов 1–19. При 1→41/54 поле очищено, UPDATE до явного ввода отсутствует; после ввода проверены параметры UPDATE. Первый выбор 0→20/54 сохраняет `personcontacttext`; возврат между группами не переносит чужой черновик. «Обновить» при типе 0 сохраняет комментарий и не требует страну. `TypeIdsXml`/`CategoryIdsXml` проверены в параметрах SQL без расширения фильтров. Проверки `ContactFormR2Tests.B0403*`: 14/14.
- **B04-04 · PASS после усиления проверки.** Продуктовых изменений R3 не потребовалось. На 360, 650, 651, 1155, 1366 и 1920 px проверены clipping, видимые границы, `scrollTop`, CDP-клики по последнему фильтру и первой строке, пустая/заполненная выдача, прямой вход и resize в обе стороны. Получено 44 состояния четырёх оформлений: светлая/тёмная тема × comfortable/compact. Искусственное перекрытие отдельно распознаётся тестом.
- **B04-02 · регрессия сохранена.** Настоящий CDP Enter по-прежнему даёт `keydown → keypress → click → keyup` и одно открытие меню. Общий компонент меню не изменялся.

## Изоляция и postflight

Каждая именованная фабрика обязана создать `Browser04GuardedConnection` до запуска; `ConfirmRequiredTransports` проверяет именно эти обёртки, а не литералы. Missing/null и чужой `SqlConnection` отклоняются до `Open`. Настройки хранятся в `Browser04PreferenceStore`, логирование ограничено `ConsoleLoggerProvider`, получатели — loopback. Команды записи и чтения идут только через `ScriptedConnection`.

После остановки Chrome runner вызывает `/drain`, фиксирует `openConnectionsAtSeal`, ждёт 2 секунды, закрывает остаток через `/postflight` с измеренным `forcedConnectionCloses`, затем ещё 3 секунды читает `/isolation`. В JSON сохраняется последний снимок примерно на 5-й секунде, включая все поздние `blockedTransports`. Во всех девяти манифестах `isolated=true`, `postflightCompleted=true`, `openConnections=0`, `unknownCommands=[]`, `blockedTransports=[]`, `transportTypes=['Browser04GuardedConnection']`, 10 guarded-транспортов. Отрицательные тесты подтверждают отказы до первого действия и отклонение поздних команд.

## Проверки

- Адресные .NET: **49/49 PASS**. Chrome и изоляция: **13/13 по итоговым сценариям** — 12/13 общим запуском плюс отдельный PASS B04-04. Первый общий запуск получил только `CDP timeout: Page.captureScreenshot` в B04-04; отдельный повтор этого же сценария прошёл, оба исхода сохранены.
- Failed → Passed подтверждены через `check.py proof`: `UnknownViewNameIsSafeText`, `PrintSkipsEmptyDossier`, `PrintUsesDisplayFormattingForContactsDatesAndHtml`, `B0403RefreshWithoutTypeSkipsHiddenAddressValidation`, обе ветки `B0403AddressChangeDoesNotWritePreviousTypeValue`. TRX до/после опубликованы.
- Node production JS и ClayGrid: **6/6 PASS**. UI Persons: contract **114/114**, Node **54/54**, .NET **14/14**; scan семи файлов `errors=0`, `review=12` статических сигналов.
- Release `Clayzor.sln`: **0 ошибок**, 62 существующих/NuGet-предупреждения. Отдельные запуски потребовали `DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER=1` из-за ресурсных ошибок MSBuild; повтор с обычной Release-сборкой завершился успешно.
- Полный небраузерный набор: **4724 passed / 13 failed / 5 skipped**. К прежним 11 Link/Natural добавились `ClayDynamicGridPrintNtfTests.PrintAll_ReadFailureDoesNotInvokeBrowserPrint` и `NetFormTests.ExpiredReturnDateDoesNotBlockNormalSave`; изолированный повтор этих двух сценариев дал **3/3 PASS** (один theory имеет два варианта). Новых стабильных групп сбоев нет; посторонние фикстуры не менялись.
- `verify.py`: 63 задания, 219 критериев, 1003 ссылки; `verify_tests.py`: 6/6. Audit: прежний REVIEW P30 `КонтактыАктуальность`. Два независимых read-only ревью проверили весь R3; повторное ревью закрыло все три замечания к drain/transport.

## Расхождение SHA-256 R2

Для `browser04-r2-final.trx` в отчёте R2 был указан `7e119e86af2d67decc92d832c9d1c00fcd5c9608a26b6aa844086021159cf801`, вычисленный по рабочему файлу со смешанными окончаниями строк: 196 CRLF и 1899 дополнительных LF. Git сохранил канонический текст с 2095 LF и без CRLF, поэтому байты в GitHub имеют `a0d1ffa805c413749678a4007a97b691d67180b4578e6ec79a895943f39f7823`. XML и результат 29/29 совпадают; причина расхождения — нормализация окончаний строк при добавлении в Git.

Для R3 файл `browser04-r3/SHA256SUMS` содержит 40 сумм, вычисленных по staged canonical bytes перед коммитом. Его собственный SHA-256: `e9d40afb11195c527119fcbd37555d96c167e6a4a68be0c29012817ca1cfb9f4`. После push эти же байты проверяются через `git show HEAD:<path>` и GitHub, а не по изменённым рабочим копиям. Публикуются только синтетические JSON/PNG/PDF/TRX.

Merge, R6, IIS и развёртывание не выполнялись. VERIFIED остаётся за независимой приёмкой.
