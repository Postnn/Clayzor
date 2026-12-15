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
$prefix = "$base/Styles/Clayzor/releases/$Version/"
$resources = [Collections.Generic.HashSet[string]]::new()
foreach ($path in '/Users/search','/Users/search?return=1','/Users/search?return=2','/Inventory/',
    '/Inventory/Default/FinderTel','/Locations/Locations/Search','/Locations/Locations/Search.aspx') {
    $app = $path.Split('/')[1]
    $response = Invoke-WebRequest "$base$path" @options
    $page = $response.Content
    if (!$page.Contains("<base href=" + '"' + "/$app/" + '"') -or
        !$page.Contains($prefix + 'css/clay.css') -or !$page.Contains($prefix + 'js/clayTree.js') -or
        !$page.Contains('"./_content/Clayzor/":"' + $prefix + '"')) {
        throw "Проверьте базовый путь, версию Styles и карту модулей на $path"
    }
    foreach ($match in [regex]::Matches($page,'<(?:script|link)\b[^>]*\b(?:src|href)="([^"]+\.(?:js|css))"')) {
        $url = [uri]::new([uri]"$base/$app/", $match.Groups[1].Value)
        if ($url.GetLeftPart([UriPartial]::Authority) -ne $base) { throw "Внешний ресурс $url" }
        [void]$resources.Add($url.AbsoluteUri)
    }
    Write-Output "$path HTTP $($response.StatusCode)"
}
foreach ($app in 'Users','Locations','Inventory') {
    $info = Invoke-RestMethod "$base/$app/_blazor/negotiate?negotiateVersion=1" -Method Post @options
    if ($info.availableTransports.transport -notcontains 'WebSockets') { throw "Проверьте SignalR для $app" }
}
foreach ($module in 'clayTreePanel','clayTransientSensitiveInputs','clayFieldChange') {
    [void]$resources.Add($prefix + "js/$module.js")
}
[void]$resources.Add("$base/Styles/BackToList.gif")
[void]$resources.Add("$base/Styles/House.gif")
foreach ($url in $resources) {
    $response = Invoke-WebRequest $url @options
    $mime = switch ([IO.Path]::GetExtension($url)) {
        '.gif' { 'image/gif' }
        '.js'  { 'javascript' }
        '.css' { 'text/css' }
    }
    if ($response.RawContentLength -eq 0 -or $response.Headers['Content-Type'] -notmatch $mime) {
        throw "Проверьте MIME и содержимое $url"
    }
}
Write-Output "Styles $Version. Проверено ресурсов $($resources.Count), согласование SignalR для 3 приложений."
