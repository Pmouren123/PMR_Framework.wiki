param(
    [Parameter(Mandatory = $true)][string]$PlantUmlJar,
    [string]$JavaPath = 'java'
)

$ErrorActionPreference = 'Stop'
$taskWikiRoot = Split-Path -Parent $PSScriptRoot
$taskSourceRoot = Join-Path $taskWikiRoot '07-框架架构图\图源'
$taskJarPath = (Resolve-Path -LiteralPath $PlantUmlJar).Path
$taskSources = @(Get-ChildItem -LiteralPath $taskSourceRoot -Filter '*.puml' -File | Sort-Object Name)
if ($taskSources.Count -eq 0) { throw 'No PlantUML sources found.' }

Push-Location -LiteralPath $taskSourceRoot
try {
    foreach ($taskSource in $taskSources) {
        & $JavaPath '-Dfile.encoding=UTF-8' -jar $taskJarPath -charset UTF-8 -failfast2 -tsvg -o '../图片' $taskSource.Name
        if ($LASTEXITCODE -ne 0) { throw "PlantUML failed: $($taskSource.Name)" }
    }
}
finally { Pop-Location }

Write-Output "Generated $($taskSources.Count) SVG diagrams."
