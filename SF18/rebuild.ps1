param(
 [string]$OutDir = (Join-Path $PSScriptRoot '../out'),
 [string]$Generator = 'Visual Studio 18 2026',
 [string]$CMake = 'cmake',
 [switch]$Edited
)
$ErrorActionPreference='Stop'
if ($CMake -eq 'cmake' -and !(Get-Command cmake -ErrorAction SilentlyContinue)) {
 $locator = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
 $CMake = & $locator -latest -products '*' -find 'Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe' | Select-Object -First 1
}
$bin = (Get-Command $CMake -CommandType Application).Source
$ctest = Join-Path (Split-Path $bin) 'ctest.exe'
$build = Join-Path $OutDir 'build'
$zip = Join-Path $OutDir 'TTTD-1.0-SF18-rebuilt.zip'
if(Test-Path -LiteralPath $zip){throw 'Use a new output directory'}
& $bin -S "$PSScriptRoot/../Source/Native" -B $build -G $Generator -A x64 -DTTTD_DEVELOPER_UI=OFF -DTTTD_DEVELOPER_FEATURES=OFF -DTTTD_DETAILED_DIAGNOSTICS=OFF
if($LASTEXITCODE){throw 'Configure failed'}
& $bin --build $build --config Release --parallel 5
if($LASTEXITCODE){throw 'Build failed'}
& $ctest --test-dir $build -C Release --output-on-failure --no-tests=error
if($LASTEXITCODE){throw 'Tests failed'}
$options = @()
if($Edited){$options += '--edited'}
& py -3 "$PSScriptRoot/pack.py" "$build/Release/TTTDNative.dll" $zip @options
if($LASTEXITCODE){throw 'FOMOD validation failed'}
Get-FileHash -LiteralPath $zip
