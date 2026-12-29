# SZ02 · публичный хост, сабмодуль и Launcher

Эту часть продолжает Codex в том же GOAL. [Публичный хост уже опубликован](https://github.com/Postnn/Kesco.App.Web.Docs.SZ/commit/a2c8591adf8149de22147714bc71787e0fa47b74). Сверь [Git](../../docs/agents/git.md), [Launcher](../../docs/agents/launcher.md), текущий `.gitmodules`, решение, `docs/agents/deployment.md` и штатный запуск Vacation. Сохрани текущий origin и последующие изменения.

## Хост

1. Проверь `gh repo view Postnn/Kesco.App.Web.Docs.SZ --json nameWithOwner,visibility,defaultBranchRef,url`, локальные remotes и текущую историю. На момент уточнения опубликован `a2c8591adf` в публичном `main`. Ошибка доступа не означает, что требуется новый репозиторий. Сохрани существующие файлы и локальные коммиты. Не создавай второй репозиторий и не меняй видимость.
2. Из `C:\CLAYZOR-CODEX\Clayzor` проверь путь `src/Kesco.App.Web.Docs.SZ`, соответствие `.gitmodules`, индекса, HEAD и origin приложения, режим gitlink `160000` и включение `Kesco.App.Web.Docs.SZ.csproj` в Clayzor.sln. Если подключение ещё не завершено, доведи его до штатного сабмодуля по образцу Vacation. Используй существующую копию при совпадении origin. Не клонируй поверх рабочего каталога. Не публикуй исходники закрытых приложений.
3. Проверь .NET 10 Blazor Interactive Server, совместимые MudBlazor и Extensions, Windows Negotiate с fallback policy, локализацию, PathBase, общие assets и скрипты, reconnect, обработку ошибок, печать, диалоги и присутствие. Применяй принятые `AddClayDeployment`, `ClayCorporateCulture`, `CLAYZOR_CONFIG`, `ClaySqlWindowsIdentity`, `DapperColumnMapper` и доступ к нужным DS. Рабочие строки подключения, реквизиты ЕНП и данные сотрудников в репозиторий не попадают. Совместимость с SQL Server 2008 R2 обязательна. Сначала собери проект без запуска.

## Первый запуск

Центральная регистрация остаётся в основной копии. При смене конфигурации уточни её по инструкции проекта. Прочитай свежий реестр и исходник CLI. На [срезе Launcher](https://github.com/Postnn/Clayzor.Launcher/blob/cfe6456298a2abb5a952797176cee9d440e774f7/launcher.json) возможный кандидат был 5030. Фактическое состояние определяет единый реестр на VM. Сначала ищи `DocsSZ` и путь проекта. Если запись уже есть, сверь соответствие и переиспользуй назначенный порт. При отсутствии регистрации используй `config register --auto-port` до запуска. `config next-port` даёт подсказку и ничего не резервирует.

Проверяй код возврата и данные после **каждой** команды. Основной Launcher проверяет существование проекта в своём корне ещё до назначения порта. При отсутствии проекта там допустима только полноценная копия проверенного нового модуля на опубликованном SHA в свободном целевом каталоге. Учитывай порядок из #171 и текущего руководства. Не переключай ветку Kimi, не меняй чужие файлы, не используй пустой csproj, junction или второй реестр. Оставь в handoff путь и SHA такой копии для последующего подключения gitlink.

```powershell
$root = 'C:\CLAYZOR-KIMI\Clayzor'
Set-Location -LiteralPath $root
$launcher = Join-Path $root 'tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$registry = Join-Path $root 'tools\Clayzor.Launcher\launcher.json'
$project = 'src/Kesco.App.Web.Docs.SZ/Kesco.App.Web.Docs.SZ.csproj'
$hash = (Get-FileHash -LiteralPath $launcher -Algorithm SHA256).Hash
if ($hash -ne (Get-Content -LiteralPath ($launcher + '.sha256') -Raw).Trim()) { throw 'Проверь поставку Launcher' }
function Invoke-SZLauncherCheck {
    & $launcher @args
    if ($LASTEXITCODE -ne 0) { throw 'Проверь ответ Launcher до следующего шага' }
}
Invoke-SZLauncherCheck status --json
Invoke-SZLauncherCheck config validate --json
Invoke-SZLauncherCheck config scan --json
Invoke-SZLauncherCheck config next-port --json
```

До правки сохрани локальную копию реестра вне Git и проверь состояние Launcher. Сверь source, PID, owned, каталоги и занятость портов. При продолжении уже начатой регистрации проверь её эффект до повтора. Если приложение ранее запускалось, восстанови хронологию по фактам и не отмечай порядок запуска подтверждённым без доказательства.

```powershell
if (-not (Test-Path -LiteralPath (Join-Path $root $project) -PathType Leaf)) { throw 'В основном корне нет проекта' }
function Get-SZRegistration {
    $cfg = Get-Content -LiteralPath $registry -Encoding UTF8 -Raw | ConvertFrom-Json
    $cfg.apps | Where-Object { $_.id -eq 'DocsSZ' -or ($_.project -replace '\\','/') -eq $project }
}
if (@(Get-SZRegistration).Count -eq 0) {
    Invoke-SZLauncherCheck config register --id DocsSZ --title 'Служебные записки' --project $project --profile Development --auto-port --json
}
$app = @(Get-SZRegistration)
if ($app.Count -ne 1 -or $app[0].id -ne 'DocsSZ' -or ($app[0].project -replace '\\','/') -ne $project -or $app[0].port -lt 1) {
    throw 'Проверь конфликт регистрации'
}
$port = [int]$app[0].port
Invoke-SZLauncherCheck config validate --json
Invoke-SZLauncherCheck config scan --json
Invoke-SZLauncherCheck status --json
```

Сверь фактический порт с Development, launchSettings и ссылками. Не меняй существующее назначение самостоятельно. Собери и запусти именно версию из рабочей копии Codex по действующему порядку. Проверяй `instances[].directory`, PID, адрес, источник DLL и ресурсов. `start` из основной копии может собрать другой код. Не останавливай чужие экземпляры.

## Дерево форм

- Предлагаемые `readyPath=/master.aspx`, `home=docs.sz.master`. **Сразу после первого интерактивного открытия каждой формы** в той же записи добавь уникальные узлы `docs.sz.master` и `docs.sz.sz1` … `docs.sz.sz5` для `/master.aspx` и пяти URL. Свяжи алиасы, подпиши назначение, параметры и применимые безопасные presets. Отдельно учти действительно самостоятельные дочерние URL. Внутренние диалоги проверь из родителя и укажи способ открытия.
- `id`, `DocId`, `fieldId`, `contractId`, `auto`, `parentID`, `currentperson`, `readonly`, `noSign`, `noSendMsg`, `msg`, `prn` и `tz` объявляй только там, где они поддержаны. Безопасные примеры — новый документ, чтение по заданному тестовому ID, `prn=yes`. Не смешивай отсутствие и 0. Не храни динамические токены возврата. Проверяй конфликт редактирования реестра, перечитывай свежую версию и сохраняй чужие записи.
- Повтори validate, scan, status. Проверь `& $launcher open docs.sz.master --port $port` и каждый узел с параметрами из основной копии. Покажи интерактивный экран под реальным тестовым пользователем и возврат. URL-only, редирект, 401 и загрузка HTML без интерактивности не подтверждают результат.
- В основной копии Launcher могли остаться локальные изменения до SZ. Сравни с исходным снимком, проверь изменения со времени чтения и сохрани чужие записи. При уже начатой регистрации выдели дельту СЗ по истории, реестру и фактическим узлам. Публикуй только запись СЗ и связанные узлы поверх актуального Launcher/main из чистой копии. Проверь отличия структурно и по Git, затем validate. Сохрани текущую ветку и рабочее дерево Kimi без посторонних коммитов. Не публикуй локальные настройки VM. Сверь SHA у origin, затем закрепи этот gitlink в main суперпроекта вместе с проверенными SHA приложения и библиотек. Повтори проверку после чистой инициализации модулей. Укажи итоговый порт в issue и handoff.
