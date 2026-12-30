# Новый сабмодуль, порт и формы

## EI02 · до первого запуска

1. Сверь актуальные `AGENTS.md`, `docs/agents/launcher.md` и README Launcher. Работай с исходниками в `C:\CLAYZOR-KIMI\Clayzor`. Проверь текущий аккаунт, доступ к Postnn, статус, origin, ветки и gitlinks. Ответ 404 сам по себе не доказывает отсутствия приватного репозитория. При существующем целевом проекте проверь его назначение и продолжи без пересоздания.
2. Создай собираемый хост `Kesco.App.Web.ExpenseItems` по действующему шаблону BProjects с собственными именами, DI, общими ресурсами и `AGENTS.md` со ссылкой на правила форм. Подключи в `Clayzor.sln`, `.gitmodules` и `src/` как отдельный репозиторий (режим 160000). Используй разрешённый origin. При отсутствии прав на создание origin продолжай локальную реализацию и проверки. Не публикуй недоступный gitlink.
3. Реестр изменяй только в `C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json`. CLI проверяет наличие настоящего проекта. Рабочая копия Kimi уже основная. Второй checkout проекта не нужен. Сохрани локальные записи, в том числе BudgetLines, если он уже зарегистрирован. Сравни исходный и новый JSON, включи в коммит только изменения ExpenseItems. Не переключай ветку другого агента и не создавай второй реестр.
4. Из корня основной копии проверь версию и контрольную сумму CLI, затем выполняй команды по одной. Проверь код завершения и вывод каждой.

```powershell
$launcher = '.\tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$project = 'src/Kesco.App.Web.ExpenseItems/Kesco.App.Web.ExpenseItems.csproj'
& $launcher status --json
& $launcher config validate --json
& $launcher config scan --json
& $launcher config next-port --json
# Только если записи ExpenseItems ещё нет и проект проверен
& $launcher config register --id ExpenseItems --title 'Справочник статей затрат' --project $project --profile Development --auto-port --json
& $launcher config validate --json
& $launcher status --json
```

В срезе Launcher cfe64562 зарегистрированы 5020–5029 и 5040. Перед стартом проверь изменения после #173 и других задач, номер порта заранее не фиксируй. Команда next-port ничего не резервирует. Исключи server.port, reserved, все приложения даже в состоянии stopped и активные IPv4/IPv6. Перед записью сверяй параллельные изменения. Возьми фактический результат register. На повторном проходе сохрани действующую корректную регистрацию. Согласуй Development в `Properties/launchSettings.json`, URL, bindings потребителей и документацию.

## При первом реальном открытии каждой формы

Собери и открой именно копию Kimi с выданным портом. Сопоставь DLL, PID, directory, source, port и owned. Чужие процессы не трогай. Проверь интерактивность, авторизацию, CSS, JS и действия. Сразу внеси подтверждённый маршрут, параметры и сценарии в основной реестр. По мере готовности дополняй формы. Пример структуры смотри в BProjects.

| Поле | Поиск | Карточка |
|---|---|---|
| id | `expenseitems.home` | `expenseitems.card` |
| path | `/search.aspx` | `/itemForm.aspx` |
| aliases | `/`, `/Search` | `/ItemForm` при наличии |
| параметры | return, returnFormat, selectedid, mvc, поддержанные параметры навигации | id, title, поддержанные параметры создания |
| presets | просмотр, одиночный выбор, 2 и 3, предвыбор на разрешённых ID | новая статья, существующая по ID, дочерняя через владельца |

Для приложения укажи `home=expenseitems.home`, `readyPath=/search.aspx`. Для дерева `selector=both`. Добавь только реально работающие aliases и presets. Опиши buh1s и 1s в инструкции по контракту. Не создавай preset с побочным эффектом. Сохрани UTF-8 JSON, чужие записи, стабильные идентификаторы. Обновляй только подтверждённые uriBindings.

```powershell
& $launcher config validate --json
& $launcher config scan --json
& $launcher status --json
& $launcher open expenseitems.home --param return=2 --param returnFormat=items --url-only
& $launcher open expenseitems.card --url-only
```

Проверь URL и фактический запуск из панели. При нескольких экземплярах выбери назначенный порт явно. Проверь эмулятор выбора и реальное поле родителя. Останови только свои временные экземпляры. В отчёте укажи порт, URL, ID форм, сборку, результаты validate/scan/status, изменения реестра и остаток процессов.
