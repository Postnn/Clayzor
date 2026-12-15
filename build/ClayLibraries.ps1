#requires -Version 7.0

# Одинаковая сумма для одинаковых путей и байтов независимо от порядка распаковки и дат файлов.
function Get-ClayLibraryHash([string]$Directory) {
    $paths = [IO.Directory]::GetFiles($Directory, '*', [IO.SearchOption]::AllDirectories)
    if (!$paths.Length) { throw "Нет общих библиотек в $Directory" }
    [Array]::Sort($paths, [StringComparer]::Ordinal)
    $manifest = [Text.StringBuilder]::new()
    foreach ($path in $paths) {
        $relative = [IO.Path]::GetRelativePath($Directory, $path).Replace('\','/')
        $stream = [IO.File]::OpenRead($path)
        try {
            $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($stream))
        } finally {
            $stream.Dispose()
        }
        [void]$manifest.Append("$hash  $relative" + [char]10)
    }
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($manifest.ToString())))
}

function Install-ClayLibraries([string]$Root, [string]$PackageRoot, [string]$Hash) {
    if ($Hash -cnotmatch '^[A-F0-9]{64}$') { throw 'Некорректная сумма библиотек' }
    # IIS не всегда регистрирует тип модулей PDF.js. Ручную конфигурацию сайта сохраняем.
    $stylesConfig = Join-Path $Root 'www/Styles/web.config'
    if (!(Test-Path -LiteralPath $stylesConfig)) {
        $config = @"
<configuration>
  <system.webServer>
    <staticContent>
      <remove fileExtension=".mjs" />
      <mimeMap fileExtension=".mjs" mimeType="application/javascript" />
    </staticContent>
  </system.webServer>
</configuration>
"@
        [IO.File]::WriteAllText($stylesConfig, $config)
    }
    $target = Join-Path $Root 'www/Styles/Clayzor/Libraries'
    if (Test-Path -LiteralPath $target) {
        if ((Get-ClayLibraryHash $target) -ne $Hash) {
            throw 'Комплект Libraries отличается. Согласуйте совместное обновление зависимых приложений.'
        }
        return
    }

    $stage = Join-Path $Root ".libraries-$([guid]::NewGuid())"
    try {
        $archive = Join-Path $PackageRoot "Libraries-$Hash.zip"
        [IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
        if ((Get-ClayLibraryHash $stage) -ne $Hash) { throw 'Контрольная сумма Libraries не совпадает' }
        [IO.Directory]::Move($stage, $target)
    } finally {
        if (Test-Path -LiteralPath $stage) { [IO.Directory]::Delete($stage, $true) }
    }
}
