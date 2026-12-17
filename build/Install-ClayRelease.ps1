#requires -Version 7.0
#requires -RunAsAdministrator
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Inventory','Locations','Users','Resources','Persons','Themes','Styles')][string]$Name,
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]{1,100}$')][string]$Version,
    [Parameter(Mandatory)][string]$Root,
    [string]$ConfigRoot = (Join-Path $Root 'configs'),
    [string]$PackageRoot = 'C:\ClayzorPackages',
    [Parameter(Mandatory)][string]$Site,
    [Parameter(Mandatory)][string]$Pool,
    [Parameter(Mandatory)][ValidatePattern('^[0-9A-Fa-f]{64}$')][string]$Sha256
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/ClayLibraries.ps1"
$Root = (Resolve-Path -LiteralPath $Root).Path
$ConfigRoot = (Resolve-Path -LiteralPath $ConfigRoot).Path
$appcmd = "$env:windir\System32\inetsrv\appcmd.exe"
function Invoke-ClayIis {
    $result = & $appcmd @args
    if ($LASTEXITCODE) { throw ($result -join ' ') }
    $result
}
if ((Invoke-ClayIis list app "$Site/" /text:applicationPool) -ne $Pool) { throw 'Проверьте пул сайта' }
$styles = Join-Path $Root 'www/Styles/Clayzor'
$active = Join-Path $ConfigRoot 'styles.active'
$stylesOnly = $Name -eq 'Styles'
$target = if ($stylesOnly) { $styles } else { Join-Path $Root "apps/$Name" }
if (!$stylesOnly) {
    foreach ($file in 'Connections.config','Settings.config','URI.config','Clayzor.Culture.config','styles.active') {
        if (!(Test-Path -LiteralPath "$ConfigRoot/$file")) { throw "Отсутствует $file" }
    }
    $paths = Invoke-ClayIis list app "/site.name:$Site" /text:path
    $registered = $paths -contains "/$Name"
    if ($registered) {
        $assignedPool = Invoke-ClayIis list app "$Site/$Name" /text:applicationPool
        $current = Invoke-ClayIis list vdir "$Site/$Name/" /text:physicalPath
        if ($assignedPool -ne $Pool -or [IO.Path]::GetFullPath($current) -ne $target) {
            throw "Проверьте пул и путь приложения $Site/$Name"
        }
    }
}

function Assert-ClayStyles([string]$Directory) {
    foreach ($asset in 'css/clay.css','js/clayTreePanel.js','js/clayEditorFocus.js') {
        if (!(Test-Path -LiteralPath "$Directory/$asset" -PathType Leaf)) { throw "Отсутствует $asset" }
    }
}

# Готовим файлы за пределами www. Во время распаковки приложение продолжает обслуживать запросы.
$stage = Join-Path $Root ".install-$Name-$([guid]::NewGuid())"
$previous = "$stage.previous"
$lock = [IO.FileStream]::new((Join-Path $Root ".install-$Name.lock"), [IO.FileMode]::OpenOrCreate,
    [IO.FileAccess]::ReadWrite, [IO.FileShare]::None, 1, [IO.FileOptions]::DeleteOnClose)
try {
    $archive = Join-Path $PackageRoot "$Name-$Version.zip"
    if ((Get-FileHash -LiteralPath $archive).Hash -ne $Sha256) { throw 'Проверьте SHA-256 пакета' }
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
    [void][IO.Directory]::CreateDirectory((Split-Path $target -Parent))
    if ($stylesOnly) {
        Assert-ClayStyles $stage
        if (Test-Path -LiteralPath "$stage/Libraries") { throw 'Пакет Styles не должен заменять общие библиотеки' }
        $temp = "$active-$([guid]::NewGuid())"
        $changed = [Collections.Generic.Stack[string]]::new()
        $restored = $true
        try {
            [IO.File]::WriteAllText($temp,$Version)
            foreach ($file in Get-ChildItem -LiteralPath $stage -File -Recurse) {
                $relative = [IO.Path]::GetRelativePath($stage, $file.FullName)
                $live = Join-Path $target $relative
                $backup = Join-Path $previous $relative
                [void][IO.Directory]::CreateDirectory((Split-Path $live -Parent))
                if (Test-Path -LiteralPath $live) {
                    [void][IO.Directory]::CreateDirectory((Split-Path $backup -Parent))
                    [IO.File]::Copy($live, $backup)
                }
                [IO.File]::Move($file.FullName, $live, $true)
                $changed.Push($relative)
            }
            [IO.File]::Move($temp,$active,$true)
        } catch {
            $restored = $false
            foreach ($relative in $changed) {
                $live = Join-Path $target $relative
                $backup = Join-Path $previous $relative
                if (Test-Path -LiteralPath $backup) {
                    [IO.File]::Move($backup, $live, $true)
                } else {
                    [IO.File]::Delete($live)
                }
            }
            $restored = $true
            throw
        } finally {
            [IO.File]::Delete($temp)
            if ($restored -and (Test-Path -LiteralPath $previous)) { [IO.Directory]::Delete($previous, $true) }
        }
        return
    }

    $binary = "Kesco.App.Web.$Name.dll"
    Get-FileHash -LiteralPath "$stage/$binary"
    [xml]$xml = Get-Content "$stage/web.config" -Raw
    $ancm = $xml.configuration.location.'system.webServer'.aspNetCore
    if ($ancm.hostingModel -ne 'OutOfProcess') { throw 'Требуется OutOfProcess' }
    $keys = Join-Path $Root "keys/$Name"
    $variables = @{CLAYZOR_CONFIG = $ConfigRoot; ClayKeys__Directory = $keys}
    $manifest = Join-Path $stage 'ClayLibraries.sha256'
    if (Test-Path -LiteralPath $manifest) {
        $hash = [IO.File]::ReadAllText($manifest).Trim()
        Install-ClayLibraries -Root $Root -PackageRoot $PackageRoot -Hash $hash
        $variables.ClayLibraries__Directory = Join-Path $Root 'www/Styles/Clayzor/Libraries'
        $variables.ClayLibraries__Hash = $hash
    } elseif (!(Test-Path -LiteralPath "$stage/wwwroot/_content/MudBlazor/MudBlazor.min.js")) {
        throw 'В архиве отсутствуют библиотеки и их контрольная сумма'
    }
    foreach ($pair in $variables.GetEnumerator()) {
        $variable = $xml.CreateElement('environmentVariable')
        $variable.SetAttribute('name', $pair.Key)
        $variable.SetAttribute('value', $pair.Value)
        [void]$ancm.environmentVariables.AppendChild($variable)
    }
    $xml.Save("$stage/web.config")
    [void][IO.Directory]::CreateDirectory($keys)
    icacls.exe $keys /grant "IIS AppPool\$($Pool):(OI)(CI)M" | Out-Null
    if ($LASTEXITCODE) { throw 'Проверьте права на каталог ключей' }

    if (Test-Path -LiteralPath $target) {
        $item = Get-Item -LiteralPath $target
        if (!$registered -or $item.LinkType -or !(Test-Path -LiteralPath "$target/$binary")) {
            throw "Непредвиденное содержимое $target"
        }
        # В общем пуле возможен перезапуск соседних приложений. Сохраняем чужой маркер обслуживания.
        $offline = Join-Path $target 'app_offline.htm'
        New-Item -Path $offline -ItemType File -Value 'Обновление приложения' -ErrorAction Stop | Out-Null
        # IIS может удерживать корень приложения. Переносим содержимое, сохраняя web.config до конца.
        $undo = [Collections.Generic.Stack[object]]::new()
        $ready = $false
        try {
            [void][IO.Directory]::CreateDirectory($previous)
            $deadline = [DateTime]::UtcNow.AddSeconds(40)
            foreach ($source in $target, $stage) {
                $destination = if ($source -eq $target) { $previous } else { $target }
                $entries = Get-ChildItem -LiteralPath $source -Force |
                    Where-Object Name -NotIn 'app_offline.htm','web.config'
                foreach ($entry in $entries) {
                    $to = Join-Path $destination $entry.Name
                    while ($true) {
                        try {
                            [IO.Directory]::Move($entry.FullName, $to)
                            break
                        } catch [IO.IOException] {
                            if ([DateTime]::UtcNow -ge $deadline) { throw }
                            Start-Sleep -Milliseconds 250
                        }
                    }
                    $undo.Push(@($to, $entry.FullName))
                }
            }
            # Перезапись web.config при неизменной конфигурации может вызвать перезапуск общего пула.
            if ((Get-FileHash "$stage/web.config").Hash -ne (Get-FileHash "$target/web.config").Hash) {
                [IO.File]::Replace("$stage/web.config", "$target/web.config", "$previous/web.config")
            }
            $ready = $true
        } catch {
            foreach ($pair in $undo) { [IO.Directory]::Move($pair[0], $pair[1]) }
            $ready = $true
            throw
        } finally {
            if ($ready) {
                [IO.File]::Delete($offline)
                if (Test-Path -LiteralPath $previous) { [IO.Directory]::Delete($previous, $true) }
            }
        }
    } else {
        [IO.Directory]::Move($stage, $target)
        if (!$registered) {
            try {
                Invoke-ClayIis add app "/site.name:$Site" "/path:/$Name" "/physicalPath:$target" "/applicationPool:$Pool"
            } catch {
                [IO.Directory]::Move($target, $stage)
                throw
            }
        }
    }
} finally {
    $lock.Dispose()
    if (Test-Path -LiteralPath $stage) { [IO.Directory]::Delete($stage, $true) }
}
