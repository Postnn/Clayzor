#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$ConfigRoot,
    [Parameter(Mandatory)][uri]$SiteUrl,
    [string]$InventoryConfig = "$PSScriptRoot/../src/Kesco.App.Web.Inventory/web.config",
    [string]$LocationsConfig = "$PSScriptRoot/../src/Kesco.App.Web.Locations/web.config"
)
$ErrorActionPreference = 'Stop'
if (-not $SiteUrl.IsAbsoluteUri -or $SiteUrl.Scheme -notin 'http','https' -or $SiteUrl.AbsolutePath -ne '/') {
    throw 'Укажите корневой HTTP(S) адрес сайта IIS'
}
if (Test-Path -LiteralPath $ConfigRoot) { throw 'Для инициализации нужен новый каталог конфигурации' }
$ConfigRoot = [IO.Path]::GetFullPath($ConfigRoot)
$base = $SiteUrl.GetLeftPart([UriPartial]::Authority)
[xml]$inventory = Get-Content -LiteralPath $InventoryConfig -Raw
[xml]$locations = Get-Content -LiteralPath $LocationsConfig -Raw
$connections = $inventory.configuration.connectionStrings
foreach ($name in 'DS_user','DS_resource','DS_person','DS_doc') {
    if (-not $connections.SelectSingleNode("add[@name='$name']/@connectionString").Value) {
        throw "Отсутствует подключение $name"
    }
}

$uris = [ordered]@{}
foreach ($item in @($locations.configuration.appSettings.add) + @($inventory.configuration.appSettings.add)) {
    if ($item.key -notlike 'URI_*') { continue }
    $value = $item.value
    if ($value -match '^http://localhost:5020(/.*)$') { $value = "$base/Inventory$($Matches[1])" }
    elseif ($value -match '^http://localhost:5021(/.*)$') { $value = "$base/Locations$($Matches[1])" }
    elseif ($value -and $value -notmatch '^https?://') { $value = "$base/Inventory/" + $value.TrimStart('/') }
    $uris[$item.key] = $value
}
$uris.URI_styles = "$base/Styles"
$uris.URI_user_form = "$base/Users/user"
$uris.URI_user_search = "$base/Users/search"
$settings = [ordered]@{'ClayStyles:ActiveFile' = (Join-Path $ConfigRoot 'styles.active')}
foreach ($entry in $inventory.configuration.appSettings.add) {
    if ($entry.key -in 'ClayGrid:DefaultPageSize','Sql:CommandTimeout','Sql:UseWindowsImpersonation','ClayDraft:Enabled') {
        $settings[$entry.key] = $entry.value
    }
}

function Write-ClaySettingsFile($Name, $Values) {
    [xml]$xml = '<configuration><appSettings/></configuration>'
    foreach ($pair in $Values.GetEnumerator()) {
        $node = $xml.CreateElement('add')
        $node.SetAttribute('key', $pair.Key)
        $node.SetAttribute('value', $pair.Value)
        [void]$xml.DocumentElement.FirstChild.AppendChild($node)
    }
    $xml.Save((Join-Path $stage $Name))
}

$stage = "$ConfigRoot-$([guid]::NewGuid())"
[void][IO.Directory]::CreateDirectory($stage)
[xml]$xml = '<configuration/>'
[void]$xml.DocumentElement.AppendChild($xml.ImportNode($connections, $true))
$xml.Save((Join-Path $stage 'Connections.config'))
Write-ClaySettingsFile 'URI.config' $uris
Write-ClaySettingsFile 'Settings.config' $settings
Copy-Item -LiteralPath "$PSScriptRoot/../src/Clayzor.Lib.Web.Settings/Clayzor.Culture.config" -Destination $stage
[IO.Directory]::Move($stage, $ConfigRoot)
