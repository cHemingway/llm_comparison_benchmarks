# Sets up the three logins used by benchmark_solidcraft\bench.yaml. Run it yourself:
#   pwsh -ExecutionPolicy Bypass -File set-bench-credentials.ps1
# It holds no secrets. Credentials go to your user environment variables and ~/.codex/auth.json.
# Add -Force to replace values that are already set.
param([switch]$Force)
$ErrorActionPreference = 'Stop'

function Save-UserSecret([string]$Name, [string]$Value) {
    [Environment]::SetEnvironmentVariable($Name, $Value, 'User')
    Set-Item "env:$Name" $Value
    Write-Host "$Name saved." -ForegroundColor Green
}

function Test-UserSecret([string]$Name) {
    $existing = [Environment]::GetEnvironmentVariable($Name, 'User')
    if ($existing) { Set-Item "env:$Name" $existing }
    return [bool]$existing
}

# 1. Claude subscription token
if (-not $Force -and (Test-UserSecret 'CLAUDE_CODE_OAUTH_TOKEN')) {
    Write-Host 'CLAUDE_CODE_OAUTH_TOKEN already set.'
} else {
    Write-Host "`nRunning 'claude setup-token'. Sign in, then copy the token it prints (starts sk-ant-oat)." -ForegroundColor Cyan
    claude setup-token
    while ($true) {
        $reply = Read-Host "`nWith the token on the clipboard, press Enter (or type s to skip)"
        if ($reply -eq 's') { break }
        # Removing whitespace repairs a token that wrapped over two lines.
        $token = ((Get-Clipboard -Raw) -replace '\s', '')
        if ($token -match '^sk-ant-oat\d\d-[A-Za-z0-9_-]{40,}$') {
            Save-UserSecret 'CLAUDE_CODE_OAUTH_TOKEN' $token
            Set-Clipboard -Value ' '
            Write-Host 'Clipboard cleared. If clipboard history (Win+V) is on, delete the entry there too.'
            break
        }
        Write-Host 'The clipboard does not hold just a setup token. Copy only the token and try again.' -ForegroundColor Yellow
    }
    Remove-Variable token -ErrorAction SilentlyContinue
}

# 2. ChatGPT login for Codex
if (-not $Force -and (Test-Path "$HOME\.codex\auth.json")) {
    Write-Host 'Codex auth.json already present.'
} else {
    Write-Host "`nRunning 'codex login' (choose your ChatGPT account)." -ForegroundColor Cyan
    codex login
    if (-not (Test-Path "$HOME\.codex\auth.json")) {
        Write-Warning 'No ~/.codex/auth.json. Set cli_auth_credentials_store = "file" in ~/.codex/config.toml and log in again.'
    }
}

# 3. OpenRouter API key
if (-not $Force -and (Test-UserSecret 'OPENROUTER_API_KEY')) {
    Write-Host 'OPENROUTER_API_KEY already set.'
} else {
    $secure = Read-Host "`nPaste your OpenRouter API key (hidden; Enter to skip)" -AsSecureString
    $key = [System.Net.NetworkCredential]::new('', $secure).Password.Trim()
    if ($key) { Save-UserSecret 'OPENROUTER_API_KEY' $key }
    Remove-Variable key, secure
}

[Environment]::SetEnvironmentVariable('HARBOR_TELEMETRY', '0', 'User')
Write-Host "`nDone. Open a new terminal (or restart your editor) so it picks up the variables, then run:"
Write-Host '  harbor run -c bench.yaml --dry-run'
