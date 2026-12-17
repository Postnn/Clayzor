#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][uri]$SiteUrl,
    [Parameter(Mandatory)][string]$Version
)
$ErrorActionPreference = 'Stop'
$options = @{ UseDefaultCredentials = $true; TimeoutSec = 45; MaximumRedirection = 0 }
if ($SiteUrl.Scheme -eq 'http' -and $SiteUrl.IsLoopback) { $options.AllowUnencryptedAuthentication = $true }
$base = $SiteUrl.GetLeftPart([UriPartial]::Authority)
$prefix = "$base/Styles/Clayzor/"
$libraries = "$base/Styles/Clayzor/Libraries/"
$libraryHash = $null
$resources = [Collections.Generic.HashSet[string]]::new()
foreach ($path in '/Users/search','/Users/search?return=1','/Users/search?return=2','/Inventory/',
    '/Inventory/Default/FinderTel','/Locations/Search','/Locations/Search.aspx','/Resources/Search','/Resources/Search.aspx',
    '/Persons/Search','/Persons/Search.aspx','/Themes/Search','/Themes/search.aspx') {
    $app = $path.Split('/')[1]
    $response = Invoke-WebRequest "$base$path" @options
    $page = $response.Content
    if (!$page.Contains("<base href=" + '"' + "/$app/" + '"') -or
        !$page.Contains($prefix + "css/clay.css?v=$Version") -or !$page.Contains($prefix + "js/clayTree.js?v=$Version") -or
        $page.Contains('/Styles/Clayzor/releases/')) {
        throw "Проверьте базовый путь, версию Styles и карту модулей на $path"
    }
    $linkedLibraries = 0
    foreach ($match in [regex]::Matches($page,'<(?:script|link)\b[^>]*\b(?:src|href)="([^"]+\.(?:js|css)(?:\?[^"]*)?)"')) {
        $url = [uri]::new([uri]"$base/$app/", $match.Groups[1].Value)
        if ($url.GetLeftPart([UriPartial]::Authority) -ne $base) { throw "Внешний ресурс $url" }
        if ($url.AbsoluteUri.StartsWith($prefix) -and !$url.AbsoluteUri.StartsWith($libraries) -and $url.Query -ne "?v=$Version") {
            throw "Ожидалась метка кеша $Version в $url"
        }
        if ($url.AbsoluteUri.StartsWith($libraries)) {
            if ($url.Query -cnotmatch '^\?v=[0-9A-F]{64}$') { throw "Нет суммы библиотек в $url" }
            if ($libraryHash -and $libraryHash -ne $url.Query) { throw "Разные зависимости на $path" }
            $libraryHash = $url.Query
            $linkedLibraries++
        }
        [void]$resources.Add($url.AbsoluteUri)
    }
    if ($linkedLibraries -lt 4) { throw "Проверьте CSS и JS MudBlazor в $path" }
    foreach ($module in 'clayTreePanel','clayTransientSensitiveInputs','clayFieldChange','clayEditorFocus') {
        $url = $prefix + "js/$module.js?v=$Version"
        if (!$page.Contains('"./_content/Clayzor/js/' + $module + '.js":"' + $url + '"')) {
            throw "Нет адреса $module в карте импортов $path"
        }
        [void]$resources.Add($url)
    }
    Write-Output "$path HTTP $($response.StatusCode)"
}
foreach ($app in 'Users','Locations','Inventory','Resources','Persons','Themes') {
    $modules = Invoke-RestMethod "$base/$app/Kesco.App.Web.$app.modules.json" @options
    foreach ($module in $modules) {
        if (!$module.StartsWith('_content/')) { throw "Неожиданный путь модуля $module" }
        [void]$resources.Add("$base/$app/$module")
    }
    [void]$resources.Add("$base/$app/_content/BlazorJS/BlazorJS.lib.eventHelper.js")
    [void]$resources.Add("$base/$app/_content/MudBlazor/MudBlazor.min.css")
    $info = Invoke-RestMethod "$base/$app/_blazor/negotiate?negotiateVersion=1" -Method Post @options
    if ($info.availableTransports.transport -notcontains 'WebSockets') { throw "Проверьте SignalR для $app" }
}
[void]$resources.Add("$base/Styles/BackToList.gif")
[void]$resources.Add("$base/Styles/House.gif")
foreach ($url in $resources) {
    $response = Invoke-WebRequest $url @options
    $mime = switch ([IO.Path]::GetExtension(([uri]$url).AbsolutePath)) {
        '.gif' { 'image/gif' }
        '.js'  { 'javascript' }
        '.css' { 'text/css' }
    }
    if ($response.RawContentLength -eq 0 -or $response.Headers['Content-Type'] -notmatch $mime) {
        throw "Проверьте MIME и содержимое $url"
    }
}
Write-Output "Styles $Version. Проверено ресурсов $($resources.Count), согласование SignalR для 6 приложений."
