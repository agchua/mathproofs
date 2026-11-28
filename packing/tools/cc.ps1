# cc.ps1 - compile one C source file with the clang bundled in the Lean toolchain.
# Usage:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\User\mamser\packing\tools\cc.ps1 <source.c> [out.exe] [extra clang args...]
# Default output: C:\Users\User\mamser\packing\bin\<source name>.exe
# The toolchain has no hosted libc headers: sources must #include "pk.h" (this folder) instead of <stdio.h> etc.
param(
    [Parameter(Mandatory = $true, Position = 0)][string]$Source,
    [Parameter(Position = 1)][string]$Out,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Extra
)
$tc = "C:\Users\User\.elan\toolchains\leanprover--lean4---v4.37.0-rc1"
$tools = $PSScriptRoot
$bin = Join-Path (Split-Path $tools -Parent) "bin"
if (-not $Out) { $Out = Join-Path $bin ([IO.Path]::GetFileNameWithoutExtension($Source) + ".exe") }
$clangArgs = @("--sysroot", $tc, "-nostdinc", "-isystem", "$tc\include\clang", "-I", $tools,
    "-O3", "-march=native", "-Wall", "-Wno-unused-function", $Source, "-o", $Out,
    "-fuse-ld=lld", "-rtlib=compiler-rt", "-unwindlib=none", "-L", "$tc\lib")
if ($Extra) { $clangArgs += $Extra }
& "$tc\bin\clang.exe" @clangArgs
if ($LASTEXITCODE -eq 0) { Write-Output "built $Out" }
exit $LASTEXITCODE
