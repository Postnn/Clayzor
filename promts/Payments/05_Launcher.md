# PY02 · Приложение, ветки и единый Launcher

Повтори порядок [СЗ](https://github.com/Postnn/Clayzor/blob/f5b083306fd94d828ce2b575eb02add924a0c577/promts/SZ/05_Launcher.md) с актуальными [инструкциями Launcher](https://github.com/Postnn/Clayzor/blob/f5b083306fd94d828ce2b575eb02add924a0c577/docs/agents/launcher.md). Регистрацию приложения и код реализует Codex в GOAL. Комплект задания не создаёт приложение, подмодуль или порт.

## До запуска

1. Рабочая копия кода — `C:\CLAYZOR-CODEX\Clayzor`, ветка `main`. Сверь Git remotes, HEAD, индекс, локальные изменения, вложенные worktree, процессы и версии модулей. Проверь через авторизованный `gh repo view Postnn/Kesco.App.Web.Docs.Payments --json nameWithOwner,visibility,defaultBranchRef,url`. Отличай отсутствие проекта от ошибки доступа. Только если отсутствует и владелец дал команду, создай пустой публичный репозиторий с основной веткой main. Существующему сохрани видимость и историю. Источник KescoDev оставь для чтения.
2. Создай настоящий `src/Kesco.App.Web.Docs.Payments/Kesco.App.Web.Docs.Payments.csproj` с общей загрузкой платформы, ресурсами, аутентификацией, обработкой ошибок и локализацией. Настрой PathBase, правильные адреса страниц, JS, CSS и статической печати. Подключи как отдельный submodule и проект в `Clayzor.sln`, проверь режим 160000, .gitmodules, состав решения и сборку без запуска. Launcher в решение не добавляй.
3. **Единственный рабочий реестр** — `C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json`. Перед правкой сохрани копию вне Git. Убедись, что в основном корне есть реальный проект. Если отсутствует, как для СЗ сначала опубликуй минимальную рабочую версию модуля без секретов, только в свободном пути основного корня размести полноценную копию этого модуля на сверенном SHA. Не меняй ветку Kimi, индекс суперпроекта Kimi и чужую работу. Без пустого csproj, junction, подмены другого проекта и второго активного реестра. Сохрани сведения для следующего merge. Если путь занят, исследуй и сохрани текущее состояние, продолжай независимые шаги.
4. На срезе [Launcher/main](https://github.com/Postnn/Clayzor.Launcher/blob/f1211999f9aa56e1f9e174bb4f5461f8d08b79a9/launcher.json) СЗ занимает 5030, BudgetLines 5031. Учитывай Kimi и возможное появление ExpenseItems. Сверь локальные и удалённые назначения перед записью. Исключи занятые IPv4 и IPv6, server.port, ports.reserved и все apps, даже остановленные. Учти недостающие назначения до автоматического выбора. Временный резерв допустим только со сверкой изменений, сохранением прежних резервов и удалением исключительно собственной временной добавки даже при сбое. **Номер заранее не фиксировать.**

Пример для основной копии. Проверяй вывод перед изменением. Если CLI отличается, уточни поддерживаемые ключи. Команды не должны запускать приложение до регистрации.

```powershell
$central = 'C:\CLAYZOR-KIMI\Clayzor'
$tool = Join-Path $central 'tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$registry = Join-Path $central 'tools\Clayzor.Launcher\launcher.json'
$project = 'src/Kesco.App.Web.Docs.Payments/Kesco.App.Web.Docs.Payments.csproj'
if ((Get-FileHash -LiteralPath $tool -Algorithm SHA256).Hash -ne (Get-Content -LiteralPath ($tool + '.sha256') -Raw).Trim()) { throw 'Проверь Launcher' }
function Invoke-PaymentsLauncher {
    & $tool @args
    if ($LASTEXITCODE -ne 0) { throw 'Проверь ответ Launcher' }
}
function Get-PaymentsRegistration {
    $data = Get-Content -LiteralPath $registry -Raw -Encoding UTF8 | ConvertFrom-Json
    $data.apps | Where-Object { $_.id -eq 'DocsPayments' -or ($_.project -replace '\\','/') -eq $project }
}
Set-Location -LiteralPath $central
Invoke-PaymentsLauncher status --json
Invoke-PaymentsLauncher config validate --json
Invoke-PaymentsLauncher config scan --json
Invoke-PaymentsLauncher config next-port --json
Get-PaymentsRegistration
```

Только для новой регистрации до первого запуска, после сверки занятости и резервной копии. Команда next-port не резервирует порт. После ошибки либо гонки сначала перечитай результат.

```powershell
if (-not (Test-Path -LiteralPath (Join-Path $central $project) -PathType Leaf)) { throw 'Проект отсутствует' }
if (@(Get-PaymentsRegistration).Count -eq 0) {
    Invoke-PaymentsLauncher config register --id DocsPayments --title 'Платёжные документы' --project $project --profile Development --auto-port --json
}
$app = @(Get-PaymentsRegistration)
if ($app.Count -ne 1 -or $app[0].id -ne 'DocsPayments' -or ($app[0].project -replace '\\','/') -ne $project -or $app[0].port -lt 1) { throw 'Конфликт регистрации' }
$port = [int]$app[0].port
Invoke-PaymentsLauncher config validate --json
Invoke-PaymentsLauncher config scan --json
Invoke-PaymentsLauncher status --json
```

Согласуй полученный порт с Development, launchSettings и адресами приложений-получателей. Для запуска вернись в рабочий корень Codex. Подтверди, что запущена **сборка Codex** по пути, DLL, PID, owned, source, instances[].directory и адресу. Основной start может собрать чужую копию. Сверь необходимые instanceDirs, не останавливай чужие процессы.

## Дерево и сценарии

Сразу после первого успешного интерактивного открытия **каждой** формы добавляй её в тот же узел, без дублирования приложения. Конкретные ID ниже предложены для единообразия. Проверь доступные параметры при регистрации, адреса с виртуальным каталогом и при повторном входе. Не создавай фиктивный мастер. Предлагаемые home и readyPath — `docs.payments.f2066` и `/f2066.aspx` при отсутствии эффекта от чтения.

| Узел | Путь | Что должно открыться из дерева |
|---|---|---|
| docs.payments.f2066 | /f2066.aspx | Новая ЭФ, чтение Id, печать, СЗ и part=0, привязка существующего, импорт |
| docs.payments.f2259 | /f2259.aspx | Новый SWIFT, чтение, печать, СЗ3, импорт |
| docs.payments.f2339 | /f2339.aspx | Новый ордер, чтение, печать, импорт |
| docs.payments.vat и docs.payments.budget | Position.aspx и BudgetPosition.aspx | Переход через реального владельца и выбранную строку. Если нужен прямой совместимый URL, не разрешай произвольное редактирование чужого черновика |
| docs.payments.bc | /BC/default.aspx, алиас /BC/ | Журнал БК и проверенные фильтры без автоматического изменения статуса |
| docs.payments.bc.details | /BC/details.aspx | По recid и отдельно по id с необязательным bcId |
| docs.payments.bc.import | /BC/Import/browse.aspx | Через выбранную в журнале пару bcid и orgid. Никакой автоматической загрузки |
| docs.payments.bc.help | /BC/Hlp/help.htm | Действующие разделы справки импорта и экспорта. При контекстном показе документируй маршрут через владельца |

Обработчики POST — контракты команд, не ссылки GET. Не публикуй регистрационные токены, реальные ID платформы клиента, локальные секреты и тестовые данные VM. Пресеты с изменением данных запрещены. Если добавляется другая подтверждённая вызываемая форма, зафиксируй и её путь. Открой из панели по `open <узел> --port <порт>` и из настоящего потребителя. Нужны интерактивность, параметры, работа ресурсов и возврат. Отдельно проверь `config validate`, `config scan` и `status`.

## Публикация

Исходный снимок JSON сравни со свежим, береги расхождения и не оставляй временных резервов. В чистой копии Launcher/main выдели только дельту своей регистрации и узлов. Это подготовка коммита, не второй рабочий Launcher. Сверь структурный diff, проверь сохранность СЗ, Vacation, BudgetLines и остальных записей, согласованный порт и отсутствие гонки с Kimi. Обычный push в main, проверка SHA с origin, затем gitlink в Clayzor. Доступность приложения проверь после чистой инициализации закреплённых модулей.
