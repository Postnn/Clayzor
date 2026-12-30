# Публичный репозиторий, подключение к Clayzor, порт и маршруты

До первого запуска проверь `AGENTS.md`, [порядок регистрации](../../docs/agents/launcher.md), [публикацию](../../docs/agents/git.md), README и CLI конкретного Launcher. На срезе подготовки в обоих суперпроектах отсутствовал gitlink Transactions. Доступность приложения в рабочей копии и удалённого репозитория проверь заново. Отказ доступа сам по себе не означает, что проекта нет.

1. Из `C:\CLAYZOR-KIMI\Clayzor` сверь статус, ветку, origin, адреса и индексы суперпроекта и модулей. Проверь `gh repo view Postnn/Kesco.App.Web.Transactions --json nameWithOwner,visibility,defaultBranchRef,url`. Сохрани существующие изменения. После проверки владельца и отсутствия целевого репозитория создай **публичный** репозиторий командой `gh repo create Postnn/Kesco.App.Web.Transactions --public`. Первую проверенную версию публикуй в `kimi`. Если уже есть одноимённый репозиторий, проверь, что это тот же публичный проект. При конфликте назначения или видимости зафиксируй блокер, не меняй чужую видимость и не создавай дубль. При отсутствии прав продолжай локальную реализацию и тесты. Не публикуй недоступный gitlink.
2. Создай или дополни настоящий хост `src/Kesco.App.Web.Transactions/Kesco.App.Web.Transactions.csproj`, добавь его в Clayzor.sln и подключи через .gitmodules и gitlink режима 160000. Соблюдай структуру соседнего модуля BudgetLines. В новом модуле работай в ветке `kimi` с отдельным origin. Не добавляй файлы приложения напрямую в Git суперпроекта. Приведи в порядок маршруты, ссылки на общие модули, профиль Development. До запуска проверь сборку.
3. Используй .NET 10 Interactive Server, совместимые MudBlazor 9.x и Extensions, Windows Negotiate с fallback policy, общие ассеты, MudDialogProvider, ClayThemeHost, ClayErrorBar, reconnect, presence и штатный черновик. Сверь ClayCorporateCulture, AddClayDeployment и CLAYZOR_CONFIG, PathBase, DapperColumnMapper, ClaySqlWindowsIdentity, нужные подключения, тему и локализацию. Работа с карточками и окнами через ClayFormWindowService по правилам Controls. Не передавай секреты в код, URL и отчёты.
4. Единственный реестр — `C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json`. Проверь локальные, ещё не опубликованные записи и чужие процессы. Сверь версию EXE и доступные команды. Выполняй команды по одной и проверяй результат каждой.

```powershell
Set-Location -LiteralPath 'C:\CLAYZOR-KIMI\Clayzor'
$launcher = '.\tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$project = 'src/Kesco.App.Web.Transactions/Kesco.App.Web.Transactions.csproj'
& $launcher status --json
& $launcher config validate --json
& $launcher config scan --json
& $launcher config next-port --json
```

Если нет записи ни по ID, ни по пути, до первого запуска выполни один раз на проверенном проекте

```powershell
& $launcher config register --id Transactions --title 'Финансовые операции' --project $project --profile Development --auto-port --json
```

У `next-port` нет бронирования. Получи фактически назначенный порт из реестра, проверь IPv4/IPv6, server.port, reserved, все записи включая остановленные. При повторном запуске используй прежнюю корректную регистрацию. Согласуй профиль и ссылки, не занимай чужой порт. На изменение JSON распространяются короткая синхронизация писателей, проверка версии и атомарная замена. Не удерживай файл открытым и не заменяй реестр версией из Git.

## Проверка подключения к суперпроекту

Запись в `.gitmodules` суперпроекта `Postnn/Clayzor` должна быть единственной для этого пути.

```ini
[submodule "src/Kesco.App.Web.Transactions"]
    path = src/Kesco.App.Web.Transactions
    url = https://github.com/Postnn/Kesco.App.Web.Transactions.git
    branch = kimi
```

Создавай первый коммит только из проверенных файлов нового проекта, исключи локальную конфигурацию, реквизиты, сборки и данные среды. После push в `kimi` модуля проверь его публичность и удалённый SHA. В суперпроекте зафиксируй `.gitmodules`, gitlink на этот SHA и `Clayzor.sln` с единственным включением проекта и корректными конфигурациями сборки. Публикуй суперпроект только после модуля. При следующей правке повтори проверку на итоговых версиях.

```powershell
gh repo view Postnn/Kesco.App.Web.Transactions --json nameWithOwner,visibility,url
git ls-remote https://github.com/Postnn/Kesco.App.Web.Transactions.git refs/heads/kimi
git ls-tree HEAD -- src/Kesco.App.Web.Transactions
dotnet sln Clayzor.sln list
```

В TX14 проверь из отдельной чистой копии Clayzor на SHA сдачи. Из её корня выполни команды ниже. Сопоставь GitHub `PUBLIC`, опубликованный SHA модуля на момент сдачи, запись `160000 commit` и HEAD после инициализации. Убедись, что проект присутствует в решении и собирается с остальными зависимостями. При отсутствии зависимостей укажи, какая проверка осталась открытой.

```powershell
git submodule update --init -- src/Kesco.App.Web.Transactions
git -C src/Kesco.App.Web.Transactions rev-parse HEAD
git ls-tree HEAD -- src/Kesco.App.Web.Transactions
dotnet sln Clayzor.sln list
```

## Сразу после первого рабочего открытия

Выполни штатный запуск нужного экземпляра, сопоставь DLL, путь, source, PID, port и owned. Чужие процессы не трогай. Зарегистрируй проверенный вход сразу по факту его появления и дополняй по мере готовности.

| Предлагаемый ID | Адрес и режим | Проверить |
|---|---|---|
| transactions.search | /search.aspx, home и readyPath приложения по правилам Launcher, алиасы / и /Search при наличии | Пустой вход, CLID, объявленные ограничения, варианты с фиксированным значением и без него, меню, переход по коду |
| transactions.finop | /finop.aspx | Создание, id существующей тестовой записи, docID и sourceDocID раздельно, контекст docview=yes, ограничения toolBar. Для запуска с последствиями только явно подтверждаемое действие из владельца |
| transactions.extraction | /extraction.aspx либо вызов параметров через владельца, если это диалог | Разрешённый тип, три режима, порядок в выписке, отрицательная роль. Не создавать ссылку, исполняющую отчёт при открытии |
| Совместимые обработчики | transaction.ashx и подтверждённые внешние ссылки | Описать совместимый маршрут и тест в контексте получателя. Внутренние диалоги фильтра, выбора и подтверждения не создавать как независимые приложения |

Один ID на фактическую форму. Не дублируй алиасы. Указывай только подтверждённые поля, пресеты без побочного действия и безопасные тестовые значения. Не сохраняй служебные ID возврата, реквизиты или параметры реальных операций. Не регистрируй поиск селектором без реального протокола. Подтверди URI для Persons, Stores, Users, Resources, BProjects и документов в текущей конфигурации. Не меняй реальные адреса клиентов.

```powershell
& $launcher config validate --json
& $launcher config scan --json
& $launcher status --json
& $launcher open transactions.search --url-only
& $launcher open transactions.finop --url-only
```

Адаптируй имена к фактическому реестру. Проверь интерактивное открытие из дерева, выбор конкретной копии и обратное действие. Итоговый diff Launcher содержит только нужные изменения. В сдаче перечисли форму, URL, порт, сборку, результаты validate/scan/status и временные процессы. Останови только свои ненужные экземпляры.
