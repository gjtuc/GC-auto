<#
.SYNOPSIS
  Puts a reissued Naver app password into every local env file that holds it.
  Asks for the password once through a hidden prompt; never prints it.

.DESCRIPTION
  Looks for env-style files (KEY=VALUE) under -Roots plus known locations, and
  changes the password line only where the matching account line in the same file
  equals -Account:

      password key            account key in the same file
      NAVER_APP_PASSWORD      NAVER_EMAIL           (GC-auto, stock_screener, stock_growth, stack)
      ST_AUTH_SMTP_PASSWORD   ST_AUTH_SMTP_USER     (stock Trading UI magic-link mail)
      ST_IMAP_PASSWORD        ST_IMAP_EMAIL         (stock GC2 push IMAP)
      ASR_SMTP_PASS           ASR_SMTP_USER         (A-sentence-reading)

  Files of another account (for example a second Naver sender on GC2) are left alone.
  Templates (*.example, *.template, deploy\gc_automation.env.gc*) and placeholders are skipped.
  Before writing, each file is copied to a backup folder outside every repo:
      %USERPROFILE%\naver_pw_backups\<timestamp>\<drive>\<original path>
  Encoding (BOM or not), line endings and quotes are kept.

  Cloud: with -UpdateGcpSecret it also adds a new version to Secret Manager secret
  st-auth-smtp-password (used by Cloud Run st-trading-ui, asr-sentence-reading,
  asr-sentence-reading-worker). Off by default. Cloud Run picks up ':latest' only for new
  instances, so deploy a new revision afterwards.
  With -UpdateGithubSecret it also sets GitHub Actions secret ASR_SMTP_PASS in -GithubRepo.
  With -RedeployCloudRun it starts a new revision of each -CloudRunServices service (a label
  change only; image and settings stay), so they read the new secret version.
  With -UploadAsrRuntime it re-runs A-sentence-reading's upload_gcs_runtime_secrets.py, which
  rebuilds gs://asr-runtime-secrets-*/secrets/asr-runtime.env from Secret Manager.
  -All = -TestImap -UpdateGcpSecret -UpdateGithubSecret -RedeployCloudRun -UploadAsrRuntime
  (use it on the PC that has gcloud and gh signed in; on other PCs use -TestImap only).

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\rotate_naver_app_password.ps1 -Account someone@naver.com -DryRun
  powershell -ExecutionPolicy Bypass -File scripts\rotate_naver_app_password.ps1 -Account someone@naver.com -TestImap
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Account,
    [string[]]$Roots = @(),
    [switch]$DryRun,
    [switch]$TestImap,
    [switch]$UpdateGcpSecret,
    [string]$GcpProject = "peaceful-basis-503207-t4",
    [string]$GcpSecret = "st-auth-smtp-password",
    [switch]$UpdateGithubSecret,
    [string]$GithubRepo = "gjtuc/A-sentence-reading",
    [switch]$RedeployCloudRun,
    [string[]]$CloudRunServices = @("st-trading-ui", "asr-sentence-reading", "asr-sentence-reading-worker"),
    [string]$CloudRunRegion = "asia-northeast3",
    [switch]$UploadAsrRuntime,
    [string]$AsrUploadScript = "D:\A-sentence-reading\scripts\upload_gcs_runtime_secrets.py",
    [switch]$All
)
$ErrorActionPreference = "Stop"
if ($All) { $TestImap = $true; $UpdateGcpSecret = $true; $UpdateGithubSecret = $true; $RedeployCloudRun = $true; $UploadAsrRuntime = $true }
if (($RedeployCloudRun -or $UploadAsrRuntime) -and -not $UpdateGcpSecret) {
    Write-Host "Note: -RedeployCloudRun / -UploadAsrRuntime only help after the secret is updated (-UpdateGcpSecret)."
}

$Pairs = [ordered]@{
    "NAVER_APP_PASSWORD"    = "NAVER_EMAIL"
    "ST_AUTH_SMTP_PASSWORD" = "ST_AUTH_SMTP_USER"
    "ST_IMAP_PASSWORD"      = "ST_IMAP_EMAIL"
    "ASR_SMTP_PASS"         = "ASR_SMTP_USER"
}
$Placeholder = '(?i)(your_|16자리|<|xxx|example|_here|changeme|^\*+$|^\.\.\.$)'
$SkipDir = '(?i)\\(node_modules|\.git|__pycache__|\.venv|venv|site-packages|AppData\\Local\\Temp|\$Recycle\.Bin|naver_pw_backups|google-cloud-sdk)(\\|$)'
$SkipFile = '(?i)(\.example$|\.template$|\\deploy\\gc_automation\.env\.gc\d$|\.pwbak|\.backup-)'

# ---------- 1. candidate files ----------
$home_ = $env:USERPROFILE
$known = @(
    "D:\GC-auto\data_pc\gc_automation.env",
    "D:\GC-auto\data_pc\.env",
    "$home_\gc-data-pc\gc_automation.env",
    "$home_\Desktop\KCH\gc_automation.env",
    "$home_\Desktop\.cursor\gc_automation.env",
    "$home_\Desktop\.cursor\KCH\gc_automation.env",
    "$home_\Desktop\박은규\_GC자동화\gc_automation.env",
    "$env:LOCALAPPDATA\stock-trading-secrets\cloud_run_auth.env"
)
if ($Roots.Count -eq 0) {
    $Roots = @($home_) + (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Root -ne "C:\" -and $_.Used -gt 0 } | ForEach-Object { $_.Root })
}
$keyPattern = '^\s*(' + (($Pairs.Keys) -join '|') + ')\s*='
Write-Host "Searching: $($Roots -join ', ')  (this can take a few minutes)"
$cands = New-Object System.Collections.Generic.HashSet[string]([StringComparer]::OrdinalIgnoreCase)
foreach ($k in $known) { if (Test-Path -LiteralPath $k -PathType Leaf) { [void]$cands.Add($k) } }
foreach ($r in $Roots) {
    if (-not (Test-Path -LiteralPath $r)) { continue }
    Get-ChildItem -LiteralPath $r -Recurse -File -Force -ErrorAction SilentlyContinue |
        Where-Object {
            $_.FullName -notmatch $SkipDir -and $_.Length -lt 200KB -and
            ($_.Name -match '(?i)^(gc_automation\.env|\.env|.*\.env|.*\.env\.local)$')
        } |
        ForEach-Object {
            if (Select-String -LiteralPath $_.FullName -Pattern $keyPattern -Quiet -ErrorAction SilentlyContinue) {
                [void]$cands.Add($_.FullName)
            }
        }
}

# ---------- 2. decide per file (no values shown) ----------
function Get-EnvValue([string[]]$lines, [string]$key) {
    foreach ($l in $lines) {
        if ($l -match ('^\s*' + [regex]::Escape($key) + '\s*=\s*(.*)$')) {
            return ($Matches[1].Trim() -replace '\s+#.*$', '').Trim('"', "'")
        }
    }
    return $null
}
$plan = @()
foreach ($f in ($cands | Sort-Object)) {
    if ($f -match $SkipFile) { Write-Host "  skip (template)  $f"; continue }
    $lines = Get-Content -LiteralPath $f -Encoding UTF8
    $keys = @()
    foreach ($pk in $Pairs.Keys) {
        $pv = Get-EnvValue $lines $pk
        if ($null -eq $pv -or $pv -eq "" -or $pv -match $Placeholder) { continue }
        $user = Get-EnvValue $lines $Pairs[$pk]
        if ($null -eq $user) { Write-Host "  skip (no $($Pairs[$pk]) in file, check by hand)  $f : $pk"; continue }
        if ($user -ne $Account) { Write-Host "  skip (other account)  $f : $pk"; continue }
        $keys += $pk
    }
    if ($keys.Count) { $plan += [pscustomobject]@{ Path = $f; Keys = $keys } }
}

Write-Host ""
Write-Host "Files to update for $Account :"
if (-not $plan) { Write-Host "  (none)" }
$plan | ForEach-Object { Write-Host ("  {0}  [{1}]" -f $_.Path, ($_.Keys -join ', ')) }
if ($UpdateGcpSecret) { Write-Host "  GCP Secret Manager: $GcpProject / $GcpSecret (new version)" }
if ($UpdateGithubSecret) { Write-Host "  GitHub Actions secret: $GithubRepo / ASR_SMTP_PASS" }
if ($RedeployCloudRun) { Write-Host "  Cloud Run new revision: $($CloudRunServices -join ', ') ($GcpProject, $CloudRunRegion)" }
if ($UploadAsrRuntime) {
    $found = Test-Path -LiteralPath $AsrUploadScript
    Write-Host "  Re-upload asr-runtime.env via $AsrUploadScript $(if (-not $found) { '(NOT FOUND)' })"
}
if ($DryRun) { Write-Host "`nDry run: nothing changed."; return }
if (-not $plan -and -not $UpdateGcpSecret -and -not $UpdateGithubSecret -and -not $RedeployCloudRun -and -not $UploadAsrRuntime) { return }

# ---------- 3. ask once, hidden ----------
$s1 = Read-Host "New Naver app password for $Account" -AsSecureString
$s2 = Read-Host "Type it again" -AsSecureString
function ConvertFrom-Secure([Security.SecureString]$s) {
    $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
    try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b) } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
}
$pw = ConvertFrom-Secure $s1
if ($pw -cne (ConvertFrom-Secure $s2)) { throw "The two entries differ. Nothing changed." }
$pw = $pw.Trim() -replace '\s', ''   # Naver shows it with spaces sometimes
if ($pw.Length -lt 8 -or $pw -match '[\r\n"#]') { throw "That does not look like an app password. Nothing changed." }

# ---------- 4. optional IMAP check before writing ----------
if ($TestImap) {
    $tcp = New-Object Net.Sockets.TcpClient("imap.naver.com", 993)
    try {
        $ssl = New-Object Net.Security.SslStream($tcp.GetStream())
        $ssl.AuthenticateAsClient("imap.naver.com")
        $rd = New-Object IO.StreamReader($ssl); $wr = New-Object IO.StreamWriter($ssl); $wr.AutoFlush = $true
        [void]$rd.ReadLine()
        $esc = { param($t) '"' + ($t -replace '\\', '\\' -replace '"', '\"') + '"' }
        $wr.Write("a1 LOGIN " + (& $esc $Account) + " " + (& $esc $pw) + "`r`n")
        $ok = $false
        while ($null -ne ($line = $rd.ReadLine())) { if ($line -like "a1 *") { $ok = $line -like "a1 OK*"; break } }
        if ($ok) { $wr.Write("a2 LOGOUT`r`n") }
    } finally { $tcp.Close() }
    if (-not $ok) { throw "IMAP login with the new password failed. Nothing changed." }
    Write-Host "IMAP login with the new password: OK"
}

# ---------- 5. backup + replace ----------
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$bakRoot = Join-Path $home_ "naver_pw_backups\$stamp"
foreach ($p in $plan) {
    $bak = Join-Path $bakRoot ($p.Path -replace ':', '')
    New-Item -ItemType Directory -Force -Path (Split-Path $bak) | Out-Null
    Copy-Item -LiteralPath $p.Path -Destination $bak -Force

    $bytes = [IO.File]::ReadAllBytes($p.Path)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $text = (New-Object Text.UTF8Encoding($false)).GetString($bytes)
    if ($bom) { $text = $text.Substring(1) }
    foreach ($k in $p.Keys) {
        $rx = '(?m)^(\s*' + [regex]::Escape($k) + '\s*=\s*)(["'']?)[^"''\r\n#\s]*(\2)'
        $text = [regex]::Replace($text, $rx, { param($m) $m.Groups[1].Value + $m.Groups[2].Value + $pw + $m.Groups[3].Value })
    }
    [IO.File]::WriteAllText($p.Path, $text, (New-Object Text.UTF8Encoding($bom)))
    Write-Host ("  updated  {0}  [{1}]" -f $p.Path, ($p.Keys -join ', '))
}
if ($plan) { Write-Host "Backups (contain the OLD password; delete when done): $bakRoot" }

# ---------- 6. optional GCP secret ----------
if ($UpdateGcpSecret) {
    $tmp = Join-Path $env:TEMP ("np-" + [guid]::NewGuid().ToString("n"))
    try {
        [IO.File]::WriteAllText($tmp, $pw, (New-Object Text.UTF8Encoding($false)))
        & gcloud secrets versions add $GcpSecret --project=$GcpProject --data-file=$tmp --quiet | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "gcloud secrets versions add failed (exit $LASTEXITCODE)" }
        Write-Host "  GCP: new version added to $GcpSecret. Redeploy Cloud Run services that use it."
    } finally { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
}
# ---------- 7. optional GitHub Actions secret (A-sentence-reading CD) ----------
if ($UpdateGithubSecret) {
    # PowerShell 5.1 adds a newline when piping to an exe, so feed gh from a file without one.
    $tmpg = Join-Path $env:TEMP ("ng-" + [guid]::NewGuid().ToString("n"))
    try {
        [IO.File]::WriteAllText($tmpg, $pw, (New-Object Text.UTF8Encoding($false)))
        cmd /c "gh secret set ASR_SMTP_PASS -R $GithubRepo < `"$tmpg`""
        if ($LASTEXITCODE -ne 0) { Write-Host "  GitHub: gh secret set failed (exit $LASTEXITCODE)" }
        else { Write-Host "  GitHub: ASR_SMTP_PASS updated in $GithubRepo" }
    } finally { Remove-Item -LiteralPath $tmpg -Force -ErrorAction SilentlyContinue }
}
$pw = $null; [GC]::Collect()

# Run a native command without letting its stderr stop the script.
# PowerShell 5.1 turns redirected stderr lines (gcloud's "Deploying...") into NativeCommandError,
# which $ErrorActionPreference = "Stop" makes fatal. Returns @{ Out = stdout lines; Rc = exit code }.
function Invoke-Native([scriptblock]$cmd) {
    $ErrorActionPreference = "Continue"
    $all = & $cmd 2>&1
    $rc = $LASTEXITCODE
    $out = @($all | Where-Object { $_ -isnot [Management.Automation.ErrorRecord] } | ForEach-Object { "$_" })
    @{ Out = $out; Rc = $rc }
}

# ---------- 8. optional Cloud Run new revisions (they read ':latest' at start) ----------
if ($RedeployCloudRun) {
    $tag = Get-Date -Format "yyyyMMdd-HHmmss"
    foreach ($svc in $CloudRunServices) {
        try {
            $fmt = "value(status.latestReadyRevisionName)"
            $before = (Invoke-Native { gcloud run services describe $svc --region=$CloudRunRegion --project=$GcpProject --format=$fmt }).Out -join ""
            Write-Host "  Cloud Run: deploying $svc (1-2 min)..."
            $rc = (Invoke-Native { gcloud run services update $svc --region=$CloudRunRegion --project=$GcpProject --update-labels="smtp-pw-rotated=$tag" --quiet }).Rc
            $after = (Invoke-Native { gcloud run services describe $svc --region=$CloudRunRegion --project=$GcpProject --format=$fmt }).Out -join ""
            if ($rc -eq 0 -and $after -and $after -ne $before) { Write-Host "  Cloud Run: $svc  $before -> $after" }
            else { Write-Host "  Cloud Run: $svc  NOT redeployed (exit $rc, revision $after). Check in the console." }
        } catch { Write-Host "  Cloud Run: $svc  error: $($_.Exception.Message)" }
    }
}

# ---------- 9. optional asr-runtime.env re-upload (reads the new secret version itself) ----------
if ($UploadAsrRuntime) {
    if (Test-Path -LiteralPath $AsrUploadScript) {
        # The repo's venv has google-cloud-storage; plain python may not.
        $asrRoot = Split-Path (Split-Path $AsrUploadScript)
        $py = Join-Path $asrRoot "venv\Scripts\python.exe"
        if (-not (Test-Path -LiteralPath $py)) { $py = "python" }
        # The upload script only looks for gcloud.cmd under Program Files; point it at the one on PATH.
        $gc = Get-Command gcloud.cmd -ErrorAction SilentlyContinue | Select-Object -First 1
        $env:NPW_ASR_UPLOAD = $AsrUploadScript
        $env:NPW_GCLOUD = $(if ($gc) { $gc.Source } else { "" })
        $shim = "import importlib.util,os,sys;p=os.environ['NPW_ASR_UPLOAD'];s=importlib.util.spec_from_file_location('ugs',p);m=importlib.util.module_from_spec(s);sys.argv=[p];s.loader.exec_module(m);g=os.environ.get('NPW_GCLOUD');m._gcloud=(lambda:g) if g else m._gcloud;raise SystemExit(m.main())"
        $r = Invoke-Native { & $py -I -c $shim }
        $r.Out | ForEach-Object { Write-Host "    $_" }
        if ($r.Rc -ne 0) { Write-Host "  asr-runtime.env upload failed (exit $($r.Rc))" }
        else { Write-Host "  asr-runtime.env re-uploaded" }
        Remove-Item Env:NPW_ASR_UPLOAD, Env:NPW_GCLOUD -ErrorAction SilentlyContinue
    } else { Write-Host "  asr-runtime.env: $AsrUploadScript not found, skipped" }
}
Write-Host "Done. Restart running GC scripts (data_pc watch, gc_automation) so they reload the env."
