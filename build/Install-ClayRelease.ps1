#requires -Version 7.0
#requires -RunAsAdministrator
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Inventory','Locations','Users','Styles')][string]$Name,
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]{1,100}$')][string]$Version,
    [Parameter(Mandatory)][string]$Root,
    [Parameter(Mandatory)][string]$ConfigRoot,
    [Parameter(Mandatory)][string]$Site,
    [Parameter(Mandatory)][string]$Pool,
    [ValidatePattern('^[0-9A-Fa-f]{64}$')][string]$Sha256,
    [switch]$Rollback
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $Root).Path
$ConfigRoot = (Resolve-Path -LiteralPath $ConfigRoot).Path
$appcmd = "$env:windir\System32\inetsrv\appcmd.exe"
function Invoke-ClayIis {
    $result = & $appcmd @args
    if ($LASTEXITCODE) { throw ($result -join ' ') }
    $result
}
if ((Invoke-ClayIis list app "$Site/" /text:applicationPool) -ne $Pool) { throw 'Проверьте пул сайта' }
$styles = Join-Path $Root 'www/Styles/Clayzor/releases'
$active = Join-Path $ConfigRoot 'styles.active'
$target = if ($Name -eq 'Styles') { Join-Path $styles $Version } else { Join-Path $Root "releases/$Name/$Version" }
if (!$Rollback) {
    $archive = Join-Path $Root "Packages/$Name-$Version.zip"
    if (!$Sha256 -or (Get-FileHash -LiteralPath $archive).Hash -ne $Sha256) { throw 'Проверьте SHA-256 пакета' }
    if (Test-Path -LiteralPath $target) { throw 'Версия уже распакована. Для возврата используйте -Rollback' }
    $stage = "$target-$([guid]::NewGuid())"
    [IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
    if ($Name -ne 'Styles') {
        [xml]$xml = Get-Content "$stage/web.config" -Raw
        $ancm = $xml.configuration.location.'system.webServer'.aspNetCore
        if ($ancm.hostingModel -ne 'OutOfProcess') { throw 'Требуется OutOfProcess' }
        $keys = Join-Path $Root "keys/$Name"
        $variables = @{CLAYZOR_CONFIG = $ConfigRoot; ClayKeys__Directory = $keys}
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
    }
    [IO.Directory]::Move($stage,$target)
}
if ($Name -eq 'Styles') {
    foreach ($asset in 'css/clay.css','js/clayTreePanel.js','js/clayEditorFocus.js') {
        if (!(Test-Path -LiteralPath "$target/$asset")) { throw "Отсутствует $asset" }
    }
    $temp = "$active-$([guid]::NewGuid())"
    [IO.File]::WriteAllText($temp,$Version)
    [IO.File]::Move($temp,$active,$true)
    return
}
foreach ($file in 'Connections.config','Settings.config','URI.config','Clayzor.Culture.config','styles.active') {
    if (!(Test-Path -LiteralPath "$ConfigRoot/$file")) { throw "Отсутствует $file" }
}
Get-FileHash -LiteralPath "$target/Kesco.App.Web.$Name.dll"
[xml]$effective = Get-Content "$target/web.config" -Raw
if ($effective.SelectSingleNode("//environmentVariable[@name='CLAYZOR_CONFIG']").value -ne $ConfigRoot) {
    throw 'Каталог конфигурации отличается от выбранной среды'
}
$paths = Invoke-ClayIis list app "/site.name:$Site" /text:path
if ($paths -notcontains "/$Name") {
    Invoke-ClayIis add app "/site.name:$Site" "/path:/$Name" "/physicalPath:$target" "/applicationPool:$Pool"
} else {
    $assignedPool = Invoke-ClayIis list app "$Site/$Name" /text:applicationPool
    if ($assignedPool -ne $Pool) { throw 'Приложение использует другой пул' }
    $previous = Invoke-ClayIis list vdir "$Site/$Name/" /text:physicalPath
    Write-Output "Предыдущий путь $previous"
    Invoke-ClayIis set vdir "$Site/$Name/" "/physicalPath:$target"
}
