#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Inventory','Locations','Users','Resources','Persons','Themes','Styles')][string]$Name,
    [ValidatePattern('^[a-zA-Z0-9_-]{1,100}$')][string]$Version,
    [string]$Output = 'C:\ClayzorPackages'
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/ClayLibraries.ps1"
$root = Split-Path $PSScriptRoot
$Output = [IO.Path]::GetFullPath($Output)
[void][IO.Directory]::CreateDirectory($Output)
if (!$Version) { $Version = [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss-fff') }
Write-Output "Версия $Name $Version"
$archive = Join-Path $Output "$Name-$Version.zip"
if (Test-Path -LiteralPath $archive) { throw 'Пакет уже существует' }
$stage = Join-Path ([IO.Path]::GetTempPath()) "ClayPublish-$([guid]::NewGuid())"
$payload = Join-Path $stage 'payload'
[void][IO.Directory]::CreateDirectory($payload)
try {
    if ($Name -eq 'Styles') {
        Copy-Item "$root/src/Clayzor.Lib.Web.Controls/wwwroot/*" -Destination $payload -Recurse
    } else {
        $app = "Kesco.App.Web.$Name"
        $publish = Join-Path $stage 'publish'
        dotnet publish "$root/src/$app" -c Release -r win-x64 --self-contained false -o $publish -v:q
        if ($LASTEXITCODE) { throw "Сбой публикации $app" }
        [xml]$xml = Get-Content -LiteralPath "$publish/web.config" -Raw
        $ancm = $xml.configuration.location.'system.webServer'.aspNetCore
        if ($ancm.hostingModel -ne 'OutOfProcess' -or $ancm.forwardWindowsAuthToken -ne 'true') {
            throw "Проверьте параметры ANCM для $app"
        }
        foreach ($node in $xml.SelectNodes('/configuration/connectionStrings | /configuration/appSettings/add')) {
            if ($node.Name -eq 'connectionStrings' -or $node.key -like 'URI_*' -or
                $node.key -in 'Clay:DevelopmentConnections','ClayGrid:DefaultPageSize','Sql:CommandTimeout','Sql:UseWindowsImpersonation','ClayDraft:Enabled') {
                [void]$node.ParentNode.RemoveChild($node)
            }
        }
        $xml.Save("$publish/web.config")
        Get-ChildItem $publish -Force -Exclude 'wwwroot','Clayzor.Culture.config','DataProtectionKeys','logs' |
            Copy-Item -Destination $payload -Recurse
        [void][IO.Directory]::CreateDirectory("$payload/wwwroot")
        Get-ChildItem "$publish/wwwroot" -Exclude '_content','styles' | Copy-Item -Destination "$payload/wwwroot" -Recurse
        $libraries = Join-Path $stage 'libraries'
        [void][IO.Directory]::CreateDirectory($libraries)
        foreach ($folder in Get-ChildItem "$publish/wwwroot/_content" -Directory -Exclude 'Clayzor') {
            [IO.Directory]::Move($folder.FullName, (Join-Path $libraries $folder.Name))
        }
        $hash = Get-ClayLibraryHash $libraries
        [IO.File]::WriteAllText("$payload/ClayLibraries.sha256", $hash)
        $bundle = Join-Path $Output "Libraries-$hash.zip"
        if (!(Test-Path -LiteralPath $bundle)) {
            $temp = "$bundle.tmp-$([guid]::NewGuid())"
            try {
                [IO.Compression.ZipFile]::CreateFromDirectory($libraries, $temp)
                try { [IO.File]::Move($temp, $bundle) }
                catch [IO.IOException] { if (!(Test-Path -LiteralPath $bundle)) { throw } }
            } finally { [IO.File]::Delete($temp) }
        }
        Write-Output "Общие зависимости $bundle"
        Get-FileHash "$payload/$app.dll"
    }
    [IO.Compression.ZipFile]::CreateFromDirectory($payload, "$archive.tmp-$PID")
    [IO.File]::Move("$archive.tmp-$PID", $archive)
    Get-FileHash $archive
} finally {
    if ([IO.Path]::GetDirectoryName($stage) -eq [IO.Path]::GetTempPath().TrimEnd('\') -and
        (Split-Path $stage -Leaf) -match '^ClayPublish-[0-9a-f-]{36}$') {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
}
