# 07. Приложение, суперпроект и тестовый запуск

## До запуска

1. Установи фактическую рабочую копию Codex. Ожидается `C:\CLAYZOR-CODEX\Clayzor`, ветка main. Проверь `AGENTS.md`, `docs/Clayzor-Agents.md`, `docs/agents/project.md`, `git.md`, `deployment.md` и `launcher.md`. Проверь применимые договорённости по занятым работам и каталогам, не переключай чужую ветку. Не назначай номер порта по порядку выдачи заданий.
2. Создай `src/Kesco.App.Web.Docs.Vacation/Kesco.App.Web.Docs.Vacation.csproj`. Проект должен быть в `Clayzor.sln`, наравне с другими Web-приложениями. Целевой модуль `Postnn/Kesco.App.Web.Docs.Vacation`. Проверь наличие репозитория и доступ, включая установленный приватный доступ. Не считать один 404 доказательством отсутствия. При запуске командой из START.md создай при необходимости закрытый репозиторий с main и подключи штатный сабмодуль, соблюдая границы #171. Публикуй только проверенный код. Проверь `.gitmodules`, режим 160000, удалённую достижимость SHA и чистую инициализацию зависимостей. Не публикуй в суперпроекте ссылку на недоступный commit. При технической недоступности Git продолжай локальный проект, решение, тесты и разрешённую регистрацию. Незавершённое подключение настоящего сабмодуля явно отрази в отчёте.
3. Ориентиры — `Kesco.App.Web.Residences` для компактного хоста и `Kesco.App.Web.Inventory/Program.cs` для работы с разными DS. Стек .NET 10 Blazor Interactive Server, принятые версии MudBlazor, Negotiate и fallback policy, общие assets и PathBase, `ClayCorporateCulture`, `AddClayDeployment`, `CLAYZOR_CONFIG`, `DapperColumnMapper`, `ClaySqlWindowsIdentity`, `ClayErrorBar`, reconnect, диалоги, присутствие и черновики. Проверь маршруты App, Routes, Layout, импорты, StyleGuard, web.config, launchSettings и подключение к тестам. Не добавляй SOAP или дерево из примера без потребителя. Не включай рабочие настройки, логи и секреты.
4. На исследованной ревизии основной реестр — `C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json`. Повторно проверь правило. В `config.go` 180–203 и `store_windows.go` 215–262 CLI проверяет реальный файл .csproj в основном корне ещё до регистрации. Если проекта там нет, в рамках адресной регистрации помести в свободный целевой каталог основного корня полноценную копию только нового проекта из проверенного исходника, предпочтительно закреплённый clone модуля при наличии origin. Не перезаписывай существующие файлы, не делай пустышку, ссылку или junction, не меняй ветку Kimi. Если это невозможно, зафиксируй препятствие и продолжай независимую работу. Не заводи второй реестр.
5. Сверь EXE и поставляемую контрольную сумму, текущую конфигурацию, PID, `owned`, адреса и каталоги экземпляров. Зарегистрируй приложение **до первого запуска**. Пример команд для основной копии. Проверяй код возврата и содержимое каждого ответа, не исполняй секцию регистрации повторно при имеющейся записи.

```powershell
$launcherRoot = 'C:\CLAYZOR-KIMI\Clayzor'
$launcher = Join-Path $launcherRoot 'tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$project = 'src/Kesco.App.Web.Docs.Vacation/Kesco.App.Web.Docs.Vacation.csproj'
$registry = Join-Path $launcherRoot 'tools\Clayzor.Launcher\launcher.json'
Set-Location -LiteralPath $launcherRoot
$hash = (Get-FileHash -LiteralPath $launcher -Algorithm SHA256).Hash
$expected = (Get-Content -LiteralPath ($launcher + '.sha256') -Raw).Trim()
if ($hash -ne $expected) { throw 'Проверьте поставку Launcher' }
& $launcher status --json
& $launcher config validate --json
& $launcher config scan --json
& $launcher config next-port --json
```

```powershell
# Выполнять только после проверки результатов предыдущих команд.
if (-not (Test-Path -LiteralPath (Join-Path $launcherRoot $project) -PathType Leaf)) {
    throw 'В основной копии отсутствует проект'
}
$cfg = Get-Content -LiteralPath $registry -Raw -Encoding UTF8 | ConvertFrom-Json
$existing = @($cfg.apps | Where-Object { $_.id -eq 'DocsVacation' -or $_.project -eq $project })
if ($existing.Count -eq 0) {
    & $launcher config register --id DocsVacation --title 'Заявление на отпуск' --project $project --profile Development --auto-port --json
    if ($LASTEXITCODE -ne 0) { throw 'Проверьте реестр и результат регистрации' }
} elseif ($existing.Count -ne 1 -or $existing[0].id -ne 'DocsVacation' -or $existing[0].project -ne $project) {
    throw 'Найден конфликт регистрации. Сохраните существующие данные'
}
$cfg = Get-Content -LiteralPath $registry -Raw -Encoding UTF8 | ConvertFrom-Json
$actual = @($cfg.apps | Where-Object { $_.id -eq 'DocsVacation' })
if ($actual.Count -ne 1 -or $actual[0].project -ne $project -or $actual[0].port -lt 1) {
    throw 'Регистрация не подтверждена'
}
$port = [int]$actual[0].port
$actual | Select-Object id, project, port, profile
& $launcher config validate --json
& $launcher config scan --json
& $launcher status --json
```

`config next-port` показывает кандидата. `register --auto-port` заново выбирает первый свободный от ports.first с учётом server.port, reserved, 9081, всех приложений и двух loopback-адресов IPv4/IPv6. При повторной сверке [Launcher main 88afb0ec](https://github.com/Postnn/Clayzor.Launcher/blob/88afb0ec8d1987036497f70ef4bce4a345aa00a7/launcher.json) уже содержит Residences на 5027 и BProjects на 5028. После сдачи BProjects в Clayzor 96e2c16 уже закреплён 88afb0ec. Версия f36201fb относится только к исходному срезу. Не затирай свежую запись старым реестром. 5029 — лишь кандидат по снимку, не назначай его вручную. Единственный результат — порт из подтверждённой свежей записи на VM. Согласуй с `Properties/launchSettings.json`, профилем Development и фактическим URL. При конфликте нового слушателя разберись с владельцем, без автоматического изменения чужого порта.

## Первая форма и повторная проверка

Запускай проверяемую сборку Codex согласно правилам текущей копии. Основной `start` может собирать проект из другой директории. Сопоставь `instances[].directory`, source, pid, port, версию загруженных DLL и статических ресурсов. Обычная копия с Clayzor.sln и bin распознаётся автоматически, `instanceDirs` нужен лишь при нестандартном выводе. Этот параметр не заменяет существование проекта и не меняет основную директорию сборки.

После первого интерактивного открытия каждой формы сразу дополни тот же реестр. Для основной записи предлагаются `id=DocsVacation`, `readyPath=/Holiday.aspx`, `home=docs.vacation.holiday`. Пример одного узла в `forms` после реализации маршрутов. Не заменяй файл или весь массив этим фрагментом.

```json
{
  "id": "docs.vacation.holiday",
  "title": "Заявление на отпуск",
  "path": "/Holiday.aspx",
  "aliases": ["/"],
  "parameters": [
    {"key":"id","label":"Документ","type":"int","description":"Ключ карточки, 0 или отсутствие для создания","min":0},
    {"key":"prn","label":"Печать","type":"string","description":"yes для печатного вида"}
  ],
  "presets": [
    {"id":"new","title":"Новое заявление","values":{"id":0}}
  ]
}
```

Сверь схему Launcher. Регистрируй только фактические веб-параметры и алиасы. Параметр msg возможен только при доказанной поддержке в форме. Добавь способ открытия существующей ЭФ и печати с вводом разрешённого тестового ключа, без реальных ID в Git. Диалог замещения опиши через владельца, отдельный маршрут ему не нужен. Редактор не является селектором документов. Укажи только фактические URI-привязки к Users/Persons и зависимости. Сохрани чужие изменения, формат UTF-8 и атомарность, не блокируй JSON. Не перестраивай Launcher из-за изменений реестра.

```powershell
& $launcher config validate --json
& $launcher config scan --json
& $launcher status --json
& $launcher open docs.vacation.holiday --port $port --param id=0 --url-only
& $launcher open docs.vacation.holiday --port $port --param id=0
```

Подтверди открытие из дерева и успешную интерактивную команду в браузере. Проверь фактическую принадлежность порта проверяемой сборке. Приложи результаты, различия первичной и рабочей копий и состояние своих процессов. Опубликуй адресный commit Launcher, подтверди доступный SHA и только после этого обнови gitlink суперпроекта. При отказе доступа укажи точный перечень оставшихся действий.
