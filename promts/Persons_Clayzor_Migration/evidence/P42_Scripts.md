# P42 · Общие скрипты Persons

Дата: 16.12.2026. Проверяемая legacy-ревизия: `20eb6b4fe7a410a3ae3350967151f177886db2a7`. Продуктовый код не изменялся.

## Фактические источники скриптов

- `PageHeadSection.cshtml:149–168` регистрирует общий составной набор: `kesco.common.js`, `kesco.srv4js.js`, `kesco.controls.js`, `kesco.select.js`, `kesco.decor.js`, `kesco.qtip.js`, `kesco.spinner.js`, `kesco.dialog.js`, `kesco.daterange.js`, `Kesco.SetActualContactWindow.js`. Пути формируются через `AppStyles.URI_Styles_Scripts`.
- Общий `Kesco.js` формируется отдельно через `URI_styles_js` в `WebViewPageT.cs:51–55`; это другой источник.
- `Shared/AppCommon.cshtml:24–27` регистрирует динамические `Script/AppEnv` и `Script/AppCommon`. `AppEnv.cshtml` заполняет URI и локализацию из серверной конфигурации. `AppCommon.cshtml` содержит команды окон, звонков, документов и настроек.
- Search, Dossier, Natural, Juridical и Contact наследуют общую инфраструктуру. Отдельных прямых подключений этих общих JS в пяти Razor-файлах не найдено. Это не подтверждает фактический ответ сервера и состав composite bundle.
- `kesco.controls.js` и `kesco.srv4js.js` хранятся в Windows-1251. Для анализа созданы временные UTF-8 копии, русские строки читаются корректно. Временные копии удалены после проверки. Кодировка HTTP-ответа не проверена.

Локальные идентификаторы, не относящиеся к развёрнутому сайту:

| Файл | Git object | SHA-256 |
|---|---|---|
| kesco.controls.js | `792cd7be20917188fb2dfb4c810b448e65726998` | `a9a43400fe0f234fa9aadf22f182e5d0cd8a5fd3e23890bad27d36f992481ac6` |
| kesco.srv4js.js | `983629205a13ac422644d0bddc29844e7d0b089d` | `9dd7dd2e7945b8507dd483e0ecf0e92439a4819966962a095abf3eae486aef7f` |
| Search/Index.cshtml | `a503efb166ce675840d168a935379b9c8bf5eb20` | — |
| Natural/Index.cshtml | `4402469369900c100ce7a768068ceb7b679ccb71` | — |

## Карта действий

| Действие | Подтверждено исходным кодом | Браузер и фактический клиент | Задание |
|---|---|---|---|
| Возврат результата | `closeDialogAndReturnValue` заполняет форму и отправляет её; POST Start выбирается по типу вызова. `dispatchModelCommand` отправляет command/control/Model. Поведение DialogResult зависит от получателя и sectionId | Legacy-окно не запущено. Проверить независимые окна, отмену и поздний ответ. В Clayzor пока есть только оболочка поиска | P05, P40, P43 |
| Настройки | `saveSettings` собирает все Params и выполняет асинхронный POST; `_Layout` вызывает её на `beforeunload` | Реальная запись пар и закрытие окна не проверены. Проверить два окна CLID, внешние ограничения и ошибку сохранения | P06 |
| Подсказки | `kesco.person` использует `URI_person_info`, `kesco.employee` — `URI_user_info`; восстановление по ID идёт отдельно через `GetItem` | Подсказки и закрытые записи в браузере не проверены. Нельзя выводить команду из одного наличия виджета | P09, P43 |
| Телефония | `Phone.cshtml` показывает ссылку по непустому `PhoneNumber`, но `makeCall` получает нормализованный `Model`; AppEnv содержит отдельные endpoint'ы звонка | Провайдер, итоговый номер и один вызов не подтверждены. Проверять только на имитаторе, без реального звонка | P44 |
| DocView | Меню вызывает `SEARCHDISCONNECTED` с `persons=ID`; `srv4js` использует WAIT и повторный опрос каждые 250 мс без общего таймаута | Silverlight/DocView и значения -1/0/WAIT не проверены. Новый Silverlight или мост не добавлять | P18 |
| Users | `showUser` и `showPerson` открывают разные адреса; исходники содержат UserProxy и операции рабочих мест | Два профиля, состав блоков и полномочия не подтверждены. Замещения не приравнивать к DELETE | P36, P37, P45 |
| Сохранение | Общий Dispatch переносит Model; Natural/Juridical имеют собственные ветки Save и проверки | HTTP и наличие Save не доказывают бизнес-результат. Операции записи Clayzor остаются отключены до подтверждения SQL и прав | P20, P24, P26, P28, P30, P32 |
| Поиск и даты | Архивные JS01–JS10 фиксируют маски, псевдонимы, S7, преждевременное обновление и сдвиг даты | Повторный запуск не выполнен: Node.js отсутствует. Это не проверка Clayzor | P07, P12, P24, P30 |

## Доступность стенда

- На IIS есть Default Web Site и Clayzor. В Default Web Site приложения не зарегистрированы.
- `http://localhost/Persons/Search.aspx` и `http://localhost:9081/Persons/Search.aspx` до публикации Clayzor возвращали 404; работающий legacy-вход не найден.
- Поэтому версии развёрнутых scripts, composite bundle, MIME/charset и поведение в legacy-браузере не подтверждены. Сохранённый `evidence/replay.txt` относится к архивному запуску, а не к текущей проверке.
- `node evidence/replay.cjs C:\CLAYZOR-KIMI\Kesco.App.Web.Mvc.Persons` остаётся обязательной локальной проверкой при появлении Node.js 18+.

## Решение для реализации

P42 — IMPLEMENTED, не PASS: статическая карта завершена, браузерные проверки legacy и повтор JS01–JS10 ограничены средой. Для P05, P06, P07, P09, P12, P18, P24, P28, P30, P36, P37, P40, P43, P44 и P45 не включать неподтверждённые команды. Копии legacy JS и слой исполнения серверных скриптов в Clayzor не переносить.
