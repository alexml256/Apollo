param([Parameter(Mandatory)][string]$PackageDirectory)
$ErrorActionPreference = 'Stop'

$source = (Resolve-Path -LiteralPath $PackageDirectory).Path
# Install the portable package as tools/package_release.py assembles it.
$files = @(Get-ChildItem -LiteralPath $source -File | Sort-Object Name | ForEach-Object Name)
foreach ($required in @('ApolloHome.exe', 'Apollo.exe', 'LICENSE', 'THIRD-PARTY-NOTICES.txt')) {
    if ($files -notcontains $required) { throw "Not a complete Apollo portable package: $required is missing" }
}
$hashes = @{}
foreach ($name in $files) {
    $hashes[$name] = (Get-FileHash -LiteralPath (Join-Path $source $name) -Algorithm SHA256).Hash
}
$digest = [Security.Cryptography.SHA256]::Create()
try {
    $manifest = ($files | ForEach-Object { $hashes[$_] }) -join [char]10
    $version = [BitConverter]::ToString($digest.ComputeHash([Text.Encoding]::UTF8.GetBytes($manifest))).Replace('-', '').Substring(0, 20).ToLowerInvariant()
} finally { $digest.Dispose() }

$root = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Programs/Apollo'
$release = [IO.Directory]::CreateDirectory((Join-Path $root "releases/$version")).FullName
# Finish and verify the complete pair before publishing its shortcut.
foreach ($name in $files) {
    $destination = Join-Path $release $name
    if (-not [IO.File]::Exists($destination)) {
        $stage = Join-Path $release ('.apollo-' + [Guid]::NewGuid().ToString('N') + '.tmp')
        try {
            [IO.File]::Copy((Join-Path $source $name), $stage)
            if ((Get-FileHash -LiteralPath $stage).Hash -ne $hashes[$name]) { throw "Incomplete copy of $name" }
            try { [IO.File]::Move($stage, $destination) }
            catch [IO.IOException] { if (-not [IO.File]::Exists($destination)) { throw } }
        } finally { if ([IO.File]::Exists($stage)) { [IO.File]::Delete($stage) } }
    }
    if ((Get-FileHash -LiteralPath $destination).Hash -ne $hashes[$name]) { throw "Invalid installed file $name" }
}

$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$link = Join-Path $desktop 'Apollo.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($link)
if ([IO.File]::Exists($link) -and $shortcut.TargetPath -and
    -not [IO.Path]::GetFullPath($shortcut.TargetPath).StartsWith(($root + '\'), [StringComparison]::OrdinalIgnoreCase)) {
    throw "The existing Apollo shortcut points to a different installation: $($shortcut.TargetPath)"
}
$homeExe = Join-Path $release 'ApolloHome.exe'
$shortcut.TargetPath = $homeExe
$shortcut.Arguments = ''
$shortcut.WorkingDirectory = $release
$shortcut.IconLocation = "$homeExe,0"
$shortcut.Description = 'Apollo — Documents at native speed.'
$shortcut.Save()
$verified = $shell.CreateShortcut($link)
if ($verified.TargetPath -ine $homeExe -or $verified.IconLocation -notlike "*ApolloHome.exe,0") {
    throw 'Could not verify the Apollo shortcut'
}
[pscustomobject]@{ Shortcut=$link; Target=$homeExe; Editor=(Join-Path $release 'Apollo.exe'); Version=$version } | ConvertTo-Json -Compress
