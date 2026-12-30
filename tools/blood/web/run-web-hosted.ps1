# Review-only Windows runner. No publish, upload, default ref or installer.
param(
  [Parameter(Mandatory=$true)][ValidateSet('tracker','dashboard')][string]$Kind,
  [Parameter(Mandatory=$true)][ValidateSet('0.0.23','0.0.24','0.0.28')][string]$Version,
  [Parameter(Mandatory=$true)][ValidateSet('windows-2025','windows-11-arm')][string]$HostLabel,
  [Parameter(Mandatory=$true)][string]$Scratch,
  [Parameter(Mandatory=$true)][string]$Checkout,
  [switch]$RegressionOnly
)
$ErrorActionPreference = 'Stop'
if ($Version -eq '0.0.28' -and !$RegressionOnly) { throw 'Explicit .28 migration selector required' }
if ($Version -ne '0.0.28' -and $Kind -eq 'dashboard' -and ($Version -ne '0.0.24' -or $RegressionOnly)) { throw 'Dashboard .24 primary only' }
if ($Version -ne '0.0.28' -and $Kind -eq 'tracker' -and (($Version -eq '0.0.24') -ne [bool]$RegressionOnly)) { throw 'Tracker .24 regression-only; preserve .23 primary' }
$Base = Split-Path -Parent $PSScriptRoot
$Kit = Join-Path $Base 'windows'
$Shared = Join-Path $Base 'components'
$Profile = if ($Version -eq '0.0.23') { 'tagged-023-baseline' } elseif ($Version -eq '0.0.28') { 'migration-028' } else { 'new-024-candidate' }
if (Test-Path -LiteralPath $Scratch) { throw 'Use fresh private scratch' }
# Refuse changed reviewed helper sources before the generic toolchain download/launch.
$HelperPins = @{
  'windows/UPSTREAM-MIT.txt' = 'b1fe69afe2f6fe0884efc8936dab69bbdf3a319b3828a965ee1304fbd6a60021'
  'windows/example/run-hosted.ps1' = '7e4d78669e3adfbbb30c4af35a050eb5a37be8c2933503dd42d64eb2a6b1b828'
  'windows/oracle.py' = '83ac24ca5707c01b046f84c32e767373f2335b7502d0935263a324185456e89e'
  'windows/pe_probe.py' = 'd7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953'
  'windows/pins-windows.json' = '92de6c5c085ee6d875c32c394ed316d280b8a92028a27cf6490e831b6343a79c'
  'windows/source/main.blood' = '31df6f196d6970a090e615985ad39e8c14d481df32aef06b387fc89d091929c6'
  'windows/source/package.blood' = '13046fdb93d1eeb4d29a362445b2c40aae987d219a5d427c0caad7f15fddf4e2'
  'windows/stage_archive.py' = 'c75ba1f6cd11c2289af0c4dcf1ba6ad1ebe89a56c54ee340159e3ee6c7c69533'
  'windows/win_observe.py' = '6fae5cfa6be645d4a861e4e8e0f5facfab04aa3e162d0222633b0d3d3ce28bbc'
  'windows/windows_gate.py' = 'b37590d0563714ea515fad3a7afd0d536c5955e5c53495d6a89dc787becbec76'
  'components/pack_source.py' = 'e6f3c17dfd8d899b8ae87784994bb8a56481e91931d238a3a263628f1548854a'
  'components/run_windows_component.py' = '787b15ec6c5ade58165b4570c18db1a1eeb9600f25176a1c5d94ab0cf3a15dca'
  'components/source_profiles.json' = '0bd97c0b6c9a8c257ff907039a2ea5fa23527b3ce0b8638ac89678a5cd9f73b7'
  'components/windows_component_gate.py' = '30ac7cd875f71f25acf3abab19710df4920975d9c47a381c7bf12fc9d8dbc3d9'
  'components/windows_component_hooks.py' = 'f77fd8a60ffec95d46b12069e6adf142b1f194fdff3ffc9bf5b91ee842475bad'
  'web/run_web_windows.py' = '5e15fb7e283f223b4643af9a034439b7bc2177f743330104e5c716f00e9c4187'
  'web/web_source_profiles.json' = '9c406c27ece6ff9fa870bad79730cd8a2d791616b9588339b830f789b09a6afe'
  'web/project_windows_smoke.py' = '929cbd30575c4f614d1603ffd8a77634663ef89547fc7d7e92a8e58cb55031d5'
}
if ($Kind -eq 'dashboard') { $HelperPins['web/win_observe-stdin-proposed.py'] = '1db0544d525df2062f84e1e84fe0b580588a1b22720738af5395be6ca3149aae'; }
foreach ($Rel in $HelperPins.Keys) {
  $File = Join-Path $Base $Rel
  $Item = Get-Item -LiteralPath $File -Force
  if ($Item.PSIsContainer -or ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or (Get-FileHash -Algorithm SHA256 -LiteralPath $File).Hash.ToLowerInvariant() -ne $HelperPins[$Rel]) {
    throw 'Reviewed helper pin mismatch; HOLD'
  }
}
# Separate first-stage real compiler fixture; a successful process is mandatory.
& pwsh -NoProfile -File (Join-Path $Kit 'example\run-hosted.ps1') -Profile $Profile -HostLabel $HostLabel -Scratch $Scratch
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$Proof = Join-Path $Scratch 'proof'
$Archive = Join-Path $Scratch "blood-$Version-windows-x86_64.zip"
if (!(Test-Path -LiteralPath (Join-Path $Proof 'receipt.json'))) { throw 'Actual generic fixture receipt missing' }
# Reinitialize exactly the reviewed x64 SDK on this distinct product runner.
$VsWhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
if (!(Test-Path -LiteralPath $VsWhere)) { throw 'Microsoft C++ build tools missing; HOLD' }
$VS = (& $VsWhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath | Select-Object -First 1)
if (!$VS) { throw 'Visual Studio x64 target SDK missing; HOLD' }
$DevCmd = Join-Path $VS 'Common7\Tools\VsDevCmd.bat'
$HostArch = if ($HostLabel -eq 'windows-11-arm') { 'arm64' } else { 'x64' }
$Setup = 'call "{0}" -no_logo -arch=x64 -host_arch={1} >nul && set' -f $DevCmd,$HostArch
$Lines = & $env:ComSpec /d /c $Setup
if ($LASTEXITCODE -ne 0) { throw 'x64 target environment initialization failed; HOLD' }
$Allowed = 'PATH','INCLUDE','LIB','LIBPATH','VSINSTALLDIR','VCINSTALLDIR','VCToolsInstallDir','WindowsSdkDir','WindowsSDKVersion','UniversalCRTSdkDir','UCRTVersion','VSCMD_ARG_TGT_ARCH'
foreach ($Line in $Lines) {
  if ($Line -match '^([^=]+)=(.*)$' -and $Allowed -contains $Matches[1]) {
    [Environment]::SetEnvironmentVariable($Matches[1],$Matches[2],'Process')
  }
}
if ($env:VSCMD_ARG_TGT_ARCH -ne 'x64') { throw 'Wrong SDK target' }
$Clang = Get-Command clang.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
$ClangPath = (Get-Item -LiteralPath $Clang.Source -ErrorAction Stop).FullName
$LlvmBin = Split-Path -Parent $ClangPath
$LldPath = Join-Path $LlvmBin 'lld-link.exe'
if (!(Test-Path -LiteralPath $LldPath -PathType Leaf)) { throw 'Matching LLVM lld-link.exe missing; HOLD' }
$env:PATH = $LlvmBin + [IO.Path]::PathSeparator + $env:PATH
$env:BLOOD_CC = $ClangPath
# setup-python is authoritative; Get-Command python.exe can include the Windows Store alias.
if (!$env:pythonLocation -or ![IO.Path]::IsPathFullyQualified($env:pythonLocation)) { throw 'Absolute setup-python location required; HOLD' }
$PythonExe = Join-Path $env:pythonLocation 'python.exe'
if (!(Test-Path -LiteralPath $PythonExe -PathType Leaf)) { throw 'Configured setup-python executable missing; HOLD' }
& $PythonExe -I -S -c 'import struct,sys; assert sys.version_info[:2] == (3,12) and struct.calcsize("P") == 8'
if ($LASTEXITCODE -ne 0) { throw 'Configured Python 3.12 x64 required; HOLD' }
$Output = Join-Path $Scratch 'web-product'
$Argv = @((Join-Path $PSScriptRoot 'run_web_windows.py'), '--kind',$Kind,'--version',$Version,'--host',$HostLabel,'--checkout',$Checkout,'--foundation',$Kit,'--shared',$Shared,'--generic-proof',$Proof,'--archive',$Archive,'--out',$Output)
if ($RegressionOnly) { $Argv += '--regression-only' }
& $PythonExe @Argv
$Status = $LASTEXITCODE
$Receipt = Join-Path $Output 'receipt.json'
if ($env:GITHUB_STEP_SUMMARY -and (Test-Path -LiteralPath $Receipt)) {
  Add-Content -LiteralPath $env:GITHUB_STEP_SUMMARY -Value '### Experimental native CLI Windows proof (not full app/release certification)'
  Add-Content -LiteralPath $env:GITHUB_STEP_SUMMARY -Value '~~~json'
  Get-Content -LiteralPath $Receipt | Add-Content -LiteralPath $env:GITHUB_STEP_SUMMARY
  Add-Content -LiteralPath $env:GITHUB_STEP_SUMMARY -Value '~~~'
}
exit $Status
