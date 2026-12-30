# Подключение проекта и регистрация в Launcher

Сверь [правила Clayzor](https://github.com/Postnn/Clayzor/blob/kimi/docs/agents/launcher.md), [Launcher](https://github.com/Postnn/Clayzor.Launcher) и рабочий реестр. На [срезе cfe64562](https://github.com/Postnn/Clayzor.Launcher/blob/cfe6456298a2abb5a952797176cee9d440e774f7/launcher.json) Residences занимает 5027, BProjects 5028, DocsVacation 5029. Задание [СЗ](https://github.com/Postnn/Clayzor/issues/172) могло уже занять следующий порт локально. Никакой номер в пакете не зарезервирован.

## До первого запуска

1. Проверь в `C:\CLAYZOR-KIMI\Clayzor` состояние приложения, правильность origin, `.gitmodules`, решение, индекс и процессы. Целевой origin `Postnn/Kesco.App.Web.BudgetLines`, исходный KescoDev оставь для чтения. Проверь через авторизованный `gh repo view Postnn/Kesco.App.Web.BudgetLines --json nameWithOwner,visibility,defaultBranchRef,url`. 404 может означать недостаточные права. Существующий модуль не пересоздавай. При наличии разрешений создай отсутствующий репозиторий с согласованной владельцем видимостью и первой рабочей веткой kimi. Если origin уже создан, сохрани его настройки и проверь ветку kimi перед работой. Подключи как сабмодуль, проверь режим 160000, удалённый SHA и доступ интеграторов.
2. Создай настоящий проект `src/Kesco.App.Web.BudgetLines/Kesco.App.Web.BudgetLines.csproj`, включи в Clayzor.sln и конфигурации сборки, проверь `dotnet sln Clayzor.sln list` и сборку без запуска. Launcher в решение не добавляй. До публикации проверь отсутствие секретов, локальных путей и артефактов сборки.
3. Основной реестр находится в `C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json`. Это та же рабочая копия, в которой выполняется миграция. Проверь существование настоящего csproj по указанному пути. Не создавай второй checkout для Launcher. Не затирай локальные изменения, не подставляй пустой проект, junction или второй реестр. Зафиксируй путь и версию проекта. При невозможности регистрации не запускай приложение в обход правила, продолжай независимую разработку.
4. В основной копии прочитай текущую версию EXE и проверь контрольную сумму по инструкции. Сохрани снимок JSON вне Git. Начни с команд ниже. Смотри код выхода, предупреждения, содержимое и фактическую рабочую копию после каждого шага. При ошибке не переходи к зависимой команде.

```powershell
Set-Location -LiteralPath 'C:\CLAYZOR-KIMI\Clayzor'
$launcher = '.\tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$project = 'src/Kesco.App.Web.BudgetLines/Kesco.App.Web.BudgetLines.csproj'
& $launcher status --json
& $launcher config validate --json
& $launcher config scan --json
& $launcher config next-port --json
```

Сверь по ID и пути отсутствие приложения. При ранее созданной записи сохрани проверенный порт. При конфликте ID и пути сначала установи причину. Только для новой регистрации выполни один раз до первого запуска приложения

```powershell
& $launcher config register --id BudgetLines --title 'Справочник статей бюджета' --project $project --profile Development --auto-port --json
```

`config next-port` ничего не резервирует. Перечитай реестр после register. Проверь минимальный свободный порт от ports.first с учётом ports.last, server.port, reserved, всех apps, в том числе остановленных, и занятых IPv4/IPv6. При гонке сверь эффект предыдущей попытки. Согласуй Development в Properties/launchSettings.json, адреса и ссылки. Чужие назначения не трогай.

## Первый запуск и маршруты

Запусти свою сборку Kimi по правилам проекта. Сверь исходники, DLL, профиль, порт, PID, owned, instances[].directory и source. `instanceDirs` нужен только при нестандартном размещении. При нескольких экземплярах выбери текущий экземпляр Kimi по PID, каталогу и порту. Не перезапускай чужие процессы.

После первого интерактивного открытия **каждой** формы сразу внеси её в основной JSON и проверь из панели. Сохраняй чужие изменения, сверяй актуальность снимка, используй короткую атомарную запись без долгой блокировки. Пропиши home=budgetlines.home и readyPath=/search.aspx. Параметры, значения и ссылки сверяй по рабочей реализации, не публикуй недействующие пресеты.

| Запись | Входы | Проверяемые сценарии |
|---|---|---|
| budgetlines.home · Справочник статей бюджета | /search.aspx, алиасы / и /Search, selector=both. return, returnFormat, selectedid (ids), blineroot (int), BLinesrchmode, при поддержке mvc и контекст настроек | Обычное открытие, одиночный выбор, иерархический и независимый множественные с items, те же legacy без returnFormat. Предвыбор и ограниченную ветвь проверь с реальными тестовыми кодами. |
| budgetlines.card · Статья бюджета | /budgetline.aspx, id (int), parentId (int) для нового ребёнка, copyID (int) для копии одной карточки при соответствующей реализации | Новая верхняя статья id=0, существующая, новая дочерняя, копия. Отдельно докажи возврат к открытому дереву. |

Пример проверок из основной копии

```powershell
& $launcher config validate --json
& $launcher config scan --json
& $launcher status --json
& $launcher open budgetlines.home --param return=2 --param returnFormat=items --url-only
& $launcher open budgetlines.card --param id=0 --url-only
```

Сверь доступный синтаксис по текущему CLI. Открой обе формы из UI Launcher на подтверждённом порту Kimi. Подтверди загрузку ресурсов, интерактивность, параметры и возврат в эмуляторе и настоящем получателе. При разрешённой публикации выдели только свою дельту JSON относительно актуальной ветки kimi сабмодуля Launcher. Сохрани сторонние изменения на диске и за пределами коммита. Не публикуй в main. Проверь структурный diff и сохранность остальных записей, удалённый SHA, затем gitlink в суперпроекте.
