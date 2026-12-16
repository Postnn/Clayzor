# P05 · Окна, маршруты и результат выбора

Дата: 16.12.2026. Изменения только в Persons и его тестах. Общие ClayDialogRegistry, ClayDialogResult и ClayFormWindowService не изменялись.

## Маршруты и параметры

| Вход | Решение |
|---|---|
| `/`, `/Search`, `/Search.aspx` | Оболочка поиска; параметры разбирает `PersonDialogEntry` |
| `/DialogResult.ashx` | Штатный авторизованный ClayDialogResult с owner, сроком и одноразовой доставкой |
| `/Default.aspx/Start` | GET/POST clientContext; разрешены только локальные Search/Search.aspx |
| `Dossier.aspx`, Natural, Juridical, Contact и остальные формы | Создаются в профильных P-заданиях; преждевременных alias нет |

`PersonDialogEntry` преобразует `clid`, `control`, `return`, `mvc`, `title`, `sectionId`, callback и выбранные ID. Различает Browse, Clay, Mvc и Legacy, отклоняет конфликты, повторы ID, неверный раздел и неподтверждённый returnOrigin. Start не исполняет URL/JavaScript и возвращает 400 для внешнего или неподдерживаемого адреса.

## Результаты

- `PersonDialogResult.SelectionJson` — массив value/label; `LegacyText` — ID + U+001F + label.
- `ParseSelection` принимает строковые и числовые ID, сохраняет пустую подпись, отклоняет нечисловые/неположительные и повторные ID. Пустой массив не вызывает действие.
- `PersonDialogCoordinator.Select` использует уникальный callbackKey для каждой вкладки, даже при одинаковом control. Повторный и закрытый ответ игнорируется.
- `Section` привязан к owner, personId и sectionId. Подтверждение другого лица отклоняется. Обновление выполняется один раз, второго callback выбора нет.
- `Cancel` освобождает регистрацию без записи и перехода. Таймаут остаётся в общем ClayDialogRegistry.

## Проверки

`PersonDialogTests`:
1. Круговой JSON: кириллица, кавычки, амперсанд и пустая подпись; legacy-строка.
2. Две вкладки с одинаковым control получают разные ID; поздний и закрытый ответ не применяется.
3. Пустой массив не вызывает действие; секция обновляется один раз, другой personId отклонён.
4. Browse/Mvc/Legacy и типизированные параметры; внешний Start callback и неподдерживаемый маршрут отклонены.
5. Endpoint Start: локальный redirect и 400 для внешнего callback.

Результат: 5 passed. Release build решения — 0 ошибок. Общий набор — 2788 passed, 0 failed, 0 skipped. P05-A/B/C — PASS по автоматическим критериям; браузерная демонстрация двух реальных окон ожидает формы P08/P11. P05 — IMPLEMENTED.

Для последующего досье действует отдельное решение владельца: один SQL-вызов процедуры, асинхронная отрисовка вкладок без запросов по строкам (`evidence/Architecture.md`).

## Выпуск

- Controls.Tests main `4ee31196b5165238a984aee48d13f89145525cc1`, суперпроект main `a9d901a58c189c0805ef584e46a9f0db37d8c540`.
- Release 0 ошибок, общий набор 2788 passed.
- Установлен `Persons-20261216-183050-649.zip`, SHA-256 `F833676C7CE574816E243DEFB448406B9DCE9F49E9867348EC5A8B7A9E046A5A`.
- `Test-ClayIis` проверил 60 ресурсов и SignalR пяти приложений. Start с Windows-аутентификацией вернул 302 на `/Search.aspx?return=1`; anonymous 401, Chrome — один h1 и ноль MudAlert.
- Прежний пакет Persons удалён, текущий сохранён для отката.
