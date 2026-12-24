#requires -Version 5.1
<#
.SYNOPSIS
    Safely preview or install the LLM-Wiki-V3 marker block into global Claude Code and Codex instructions.
.DESCRIPTION
    Dry-run by default. Pass -Apply ONLY after guseoh/llm-wiki is published and cutover is approved.
    Preserves all existing instructions outside the BEGIN/END LLM-WIKI-V3 marker block and creates a
    timestamped backup before writing.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$LlmWikiPath,

    [switch]$Apply,

    [string]$ClaudeFile = (Join-Path $env:USERPROFILE '.claude\CLAUDE.md'),
    [string]$CodexFile = (Join-Path $env:USERPROFILE '.codex\AGENTS.md')
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$claudeSnippetPath = Join-Path $scriptDir 'claude\CLAUDE.md.snippet'
$codexSnippetPath = Join-Path $scriptDir 'codex\AGENTS.md.snippet'
$beginMarker = '<!-- BEGIN LLM-WIKI-V3 -->'
$endMarker = '<!-- END LLM-WIKI-V3 -->'

$targets = @(
    @{ Name = 'Claude Code'; File = $ClaudeFile; Snippet = $claudeSnippetPath },
    @{ Name = 'Codex';       File = $CodexFile;  Snippet = $codexSnippetPath }
)

foreach ($t in $targets) {
    $block = (Get-Content -LiteralPath $t.Snippet -Raw -Encoding UTF8).Replace('{{LLM_WIKI_PATH}}', $LlmWikiPath).TrimEnd()
    $existing = if (Test-Path -LiteralPath $t.File) {
        Get-Content -LiteralPath $t.File -Raw -Encoding UTF8
    } else {
        ''
    }
    if ($null -eq $existing) { $existing = '' }

    $pattern = '(?s)' + [regex]::Escape($beginMarker) + '.*?' + [regex]::Escape($endMarker)
    if ($existing -match $pattern) {
        $updated = [regex]::Replace($existing, $pattern, $block)
        $action = 'UPDATE_BLOCK'
    } elseif ($existing.Trim().Length -eq 0) {
        $updated = $block + "`n"
        $action = 'CREATE_OR_POPULATE'
    } else {
        $updated = $existing.TrimEnd() + "`n`n" + $block + "`n"
        $action = 'APPEND_BLOCK'
    }

    if (-not $Apply) {
        Write-Output "[DRY-RUN] $($t.Name): $action -> $($t.File) (existingBytes=$($existing.Length), newBytes=$($updated.Length))"
        continue
    }

    $parent = Split-Path -Parent $t.File
    if (-not (Test-Path -LiteralPath $parent)) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    if (Test-Path -LiteralPath $t.File) {
        $stamp = Get-Date -Format 'yyyyMMdd-HHmmssfff'
        $backup = "$($t.File).bak-$stamp"
        Copy-Item -LiteralPath $t.File -Destination $backup -Force
        Write-Output "[BACKUP] $backup"
    }
    [System.IO.File]::WriteAllText($t.File, $updated, (New-Object System.Text.UTF8Encoding($false)))
    Write-Output "[APPLIED] $($t.Name): $action -> $($t.File)"
}

if (-not $Apply) {
    Write-Output "Dry-run complete. No files were modified. Re-run with -Apply after cutover approval."
}
