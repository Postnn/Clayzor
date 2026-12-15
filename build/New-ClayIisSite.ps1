#requires -Version 7.0
#requires -RunAsAdministrator
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Root,
    [Parameter(Mandatory)][string]$Site,
    [Parameter(Mandatory)][string]$Pool,
    [Parameter(Mandatory)][ValidateRange(1,65535)][int]$Port,
    [Parameter(Mandatory)][string]$LegacyStyles
)
$ErrorActionPreference = 'Stop'
$appcmd = "$env:windir\System32\inetsrv\appcmd.exe"
$www = [IO.Path]::GetFullPath((Join-Path $Root 'www'))
if ((& $appcmd list site "/name:$Site") -or (& $appcmd list apppool "/name:$Pool") -or
    (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)) {
    throw 'Используйте свободные имя сайта, пул и порт'
}
if (!(Test-Path -LiteralPath "$LegacyStyles/BackToList.gif")) { throw 'Проверьте каталог Legacy Styles' }
[void][IO.Directory]::CreateDirectory("$www/Styles")
Get-ChildItem -LiteralPath $LegacyStyles -File | Where-Object Extension -In '.gif','.jpg','.png','.ico','.svg' |
    Copy-Item -Destination "$www/Styles"
& $appcmd add apppool "/name:$Pool" /managedRuntimeVersion: /managedPipelineMode:Integrated
if ($LASTEXITCODE) { throw 'Не удалось создать пул' }
& $appcmd add site "/name:$Site" "/bindings:http/127.0.0.1:$($Port):localhost,http/[::1]:$($Port):localhost" "/physicalPath:$www" "/applicationDefaults.applicationPool:$Pool"
if ($LASTEXITCODE) { throw 'Не удалось создать сайт' }
& $appcmd set app "$Site/" "/applicationPool:$Pool"
if ($LASTEXITCODE) { throw 'Не удалось назначить пул' }
