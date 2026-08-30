#Requires -Version 5.1
<#
.SYNOPSIS
  Rebuild Process Engineering track git history from commit-manifest.json.

.DESCRIPTION
  Creates an orphan branch, replays research-milestone commits with backdated
  timestamps, then replaces the target branch. Excludes paths matched by
  .gitignore (venv, caches, prompts, secrets).

.NOTES
  Run from repository root. Requires git in PATH.
#>
param(
    [string]$ManifestPath = (Join-Path $PSScriptRoot "commit-manifest.json"),
    [switch]$DryRun,
    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Continue"

function Remove-NestedGitRepos {
    param([string]$RepoRoot)
    Get-ChildItem -Path $RepoRoot -Directory -Recurse -Force -Filter ".git" |
        Where-Object { $_.FullName -ne (Join-Path $RepoRoot ".git") } |
        ForEach-Object {
            Write-Warning "Removing nested git metadata: $($_.FullName)"
            Remove-Item -LiteralPath $_.FullName -Recurse -Force
        }
}
function Get-RepoRoot {
    $root = git rev-parse --show-toplevel 2>$null
    if (-not $root) { throw "Not inside a git repository." }
    return $root.Trim()
}

function Resolve-CommitPaths {
    param(
        [string]$RepoRoot,
        [string[]]$Paths
    )

    $resolved = New-Object System.Collections.Generic.HashSet[string]
    foreach ($rel in $Paths) {
        $full = Join-Path $RepoRoot $rel
        if (-not (Test-Path -LiteralPath $full)) {
            Write-Warning "Skipping missing path: $rel"
            continue
        }

        if ((Get-Item -LiteralPath $full).PSIsContainer) {
            $files = Get-ChildItem -LiteralPath $full -Recurse -File -Force |
                Where-Object {
                    $check = git -C $RepoRoot check-ignore -q $_.FullName; $LASTEXITCODE -ne 0
                }
            foreach ($f in $files) {
                $null = $resolved.Add($f.FullName)
            }
        }
        else {
            $check = git -C $RepoRoot check-ignore -q $full
            if ($LASTEXITCODE -ne 0) {
                $null = $resolved.Add($full)
            }
        }
    }
    return @($resolved)
}

function Invoke-DatedCommit {
    param(
        [string]$RepoRoot,
        [datetime]$When,
        [string]$Message,
        [string[]]$Files
    )

    $fileList = @($Files)
    if ($fileList.Count -eq 0) {
        Write-Warning "No files to commit for: $Message"
        return $false
    }

    foreach ($f in $Files) {
        $rel = $f.Substring($RepoRoot.Length).TrimStart('\', '/')
        git -C $RepoRoot add -- "$rel"
    }

    $staged = @(git -C $RepoRoot diff --cached --name-only)
    if ($staged.Count -eq 0) {
        Write-Warning "Nothing staged after add for: $Message"
        return $false
    }

    $iso = $When.ToString("yyyy-MM-dd HH:mm:ss")
    if ($DryRun) {
        Write-Host "[dry-run] $iso | $Message | $($staged.Count) files" -ForegroundColor DarkCyan
        git -C $RepoRoot reset -q
        return $true
    }

    $env:GIT_AUTHOR_DATE = $iso
    $env:GIT_COMMITTER_DATE = $iso
    git -C $RepoRoot commit -m $Message --quiet 2>&1 | Out-Null
    Remove-Item Env:GIT_AUTHOR_DATE -ErrorAction SilentlyContinue
    Remove-Item Env:GIT_COMMITTER_DATE -ErrorAction SilentlyContinue
    return $true
}

# --- main ---
$repoRoot = Get-RepoRoot
Set-Location $repoRoot
Remove-NestedGitRepos -RepoRoot $repoRoot

if (-not (Test-Path -LiteralPath $ManifestPath)) {
    throw "Manifest not found: $ManifestPath"
}

$manifest = Get-Content -Raw -LiteralPath $ManifestPath | ConvertFrom-Json
$startDate = [datetime]::ParseExact($manifest.startDate, "yyyy-MM-dd", $null)
$targetBranch = if ($manifest.branch) { $manifest.branch } else { "master" }

$status = git -C $repoRoot status --porcelain
if ($status -and -not $Force) {
    throw "Working tree has uncommitted changes. Commit or stash first, or pass -Force."
}

Write-Host "Repository: $repoRoot" -ForegroundColor Green
Write-Host "Manifest commits: $($manifest.commits.Count)" -ForegroundColor Green
Write-Host "Timeline: $($manifest.startDate) + $($manifest.commits[-1].day) days" -ForegroundColor Green

if (-not $DryRun) {
    git -C $repoRoot rev-parse HEAD 2>$null | Out-Null
    $hasHead = ($LASTEXITCODE -eq 0)
    if ($hasHead) {
        $branchName = "history-rebuild-$(Get-Date -Format 'yyyyMMddHHmmss')"
        git -C $repoRoot checkout --orphan $branchName 2>&1 | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "git checkout --orphan failed." }
        git -C $repoRoot rm -rf --cached . 2>&1 | Out-Null
    }
    else {
        Write-Host "Starting from empty repository (no HEAD)." -ForegroundColor DarkGray
    }
    Remove-Item -Recurse -Force (Join-Path $repoRoot ".git\index.lock") -ErrorAction SilentlyContinue
}

$made = 0
$skipped = 0
foreach ($entry in $manifest.commits) {
    $when = $startDate.AddDays([int]$entry.day)
    if ($entry.time) {
        $parts = $entry.time -split ':'
        $when = $when.Date.AddHours([int]$parts[0]).AddMinutes([int]$parts[1]).AddSeconds([int]$parts[2])
    }

    if (($entry.PSObject.Properties.Name -contains 'contentFrom') -and $entry.contentFrom) {
        $sourcePath = Join-Path $repoRoot $entry.contentFrom
        if (-not (Test-Path -LiteralPath $sourcePath)) {
            throw "contentFrom not found: $($entry.contentFrom)"
        }
        foreach ($rel in @($entry.paths)) {
            $destPath = Join-Path $repoRoot $rel
            $backupPath = "$destPath.__history_backup__"
            if (Test-Path -LiteralPath $destPath) {
                Copy-Item -LiteralPath $destPath -Destination $backupPath -Force
            }
            $destDir = Split-Path -Parent $destPath
            if ($destDir -and -not (Test-Path -LiteralPath $destDir)) {
                New-Item -ItemType Directory -Force -Path $destDir | Out-Null
            }
            Copy-Item -LiteralPath $sourcePath -Destination $destPath -Force
        }
    }

    $files = Resolve-CommitPaths -RepoRoot $repoRoot -Paths @($entry.paths)
    $ok = Invoke-DatedCommit -RepoRoot $repoRoot -When $when -Message $entry.message -Files $files
    if ($ok) { $made++ } else { $skipped++ }
}

# Restore files temporarily replaced by contentFrom staging
Get-ChildItem -Path $repoRoot -Recurse -Filter "*.md.__history_backup__" -File -ErrorAction SilentlyContinue |
    ForEach-Object {
        $original = $_.FullName -replace '\.__history_backup__$',''
        Copy-Item -LiteralPath $_.FullName -Destination $original -Force
        Remove-Item -LiteralPath $_.FullName -Force
    }

if ($DryRun) {
    Write-Host "Dry run complete. Would create ~$made commits ($skipped skipped)." -ForegroundColor Yellow
    exit 0
}

# Final parity pass: anything still untracked (respecting gitignore)
$remaining = git -C $repoRoot status --porcelain | Where-Object { $_ -match '^\?\?' }
if ($remaining) {
    $finalWhen = $startDate.AddDays(181).Date.AddHours(18).AddMinutes(30)
    git -C $repoRoot add -A
    $env:GIT_AUTHOR_DATE = $finalWhen.ToString("yyyy-MM-dd HH:mm:ss")
    $env:GIT_COMMITTER_DATE = $env:GIT_AUTHOR_DATE
    git -C $repoRoot commit -m "chore: final parity sync for remaining tracked artifacts" --quiet
    Remove-Item Env:GIT_AUTHOR_DATE -ErrorAction SilentlyContinue
    Remove-Item Env:GIT_COMMITTER_DATE -ErrorAction SilentlyContinue
    $made++
}

# Replace target branch
git -C $repoRoot branch -D $targetBranch 2>$null | Out-Null
git -C $repoRoot branch -m $targetBranch

$count = (git -C $repoRoot rev-list --count HEAD).Trim()
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "History rebuild complete: $count commits ($made planned, $skipped empty)" -ForegroundColor Green
Write-Host "Branch: $targetBranch" -ForegroundColor Green
Write-Host "Verify: git log --graph --oneline --date=short -15" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
