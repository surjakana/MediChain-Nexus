# MediChain Nexus - Local Toolchain Check (Windows PowerShell)
Write-Host "=== MediChain Nexus P0 Toolchain Check ===" -ForegroundColor Cyan

$tools = @(
    @{ Name = "git"; Cmd = "git --version" },
    @{ Name = "python"; Cmd = "python --version" },
    @{ Name = "node"; Cmd = "node --version" },
    @{ Name = "npm"; Cmd = "npm --version" },
    @{ Name = "docker"; Cmd = "docker --version" },
    @{ Name = "make"; Cmd = "make --version" }
)

foreach ($tool in $tools) {
    $cmdName = $tool.Name
    $found = Get-Command $cmdName -ErrorAction SilentlyContinue
    if ($null -eq $found) {
        Write-Host "[MISSING] $cmdName" -ForegroundColor Yellow
        if ($cmdName -eq "make") {
            Write-Host "          Tip: Install GNU Make on Windows via 'winget install GnuWin32.Make' or use Docker/PowerShell scripts." -ForegroundColor DarkGray
        }
    } else {
        try {
            $out = Invoke-Expression $tool.Cmd 2>&1 | Select-Object -First 1
            Write-Host "[OK]      $cmdName -> $out" -ForegroundColor Green
        } catch {
            Write-Host "[WARN]    $cmdName found but failed to run: $_" -ForegroundColor Yellow
        }
    }
}

Write-Host "`nChecking .env file..." -ForegroundColor Cyan
if (Test-Path ".env") {
    Write-Host "[OK]      .env exists" -ForegroundColor Green
} else {
    Write-Host "[INFO]    .env not found. Copy .env.example to .env before running services." -ForegroundColor Yellow
}
