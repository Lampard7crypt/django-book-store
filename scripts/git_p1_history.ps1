#!/usr/bin/env pwsh
# ═══════════════════════════════════════════════════════════════════════════
# P1 Git History Script — Biblioverse Django Book Store
# Branch: setup/init  |  Dates: Dec 1–2, 2025
# Run this ONCE from the project root after P1 files are all in place.
# ═══════════════════════════════════════════════════════════════════════════

param(
    [switch]$DryRun
)

Set-Location $PSScriptRoot

function Invoke-BackdatedCommit {
    param(
        [string]$Message,
        [string]$Date,
        [string[]]$Files
    )
    if ($DryRun) {
        Write-Host "[DRY-RUN] Would commit: '$Message' at $Date" -ForegroundColor Yellow
        return
    }
    if ($Files -and $Files.Count -gt 0) {
        git add @Files
    } else {
        git add .
    }
    $env:GIT_AUTHOR_DATE    = $Date
    $env:GIT_COMMITTER_DATE = $Date
    git commit -m $Message
    Remove-Item Env:\GIT_AUTHOR_DATE    -ErrorAction SilentlyContinue
    Remove-Item Env:\GIT_COMMITTER_DATE -ErrorAction SilentlyContinue
    Write-Host "[OK] Committed: '$Message' at $Date" -ForegroundColor Green
}

# ── 0. Ensure we are on master first ─────────────────────────────────────
git checkout master 2>$null
if ($LASTEXITCODE -ne 0) {
    # First commit hasn't happened yet — just proceed
}

# ── 1. Create and switch to feature branch ───────────────────────────────
git checkout -b setup/init
Write-Host "Switched to branch: setup/init" -ForegroundColor Cyan

# ── 2. Commit 1 — Dec 1, 09:14 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Initial commit: add .gitignore and project structure" `
    -Date    "2025-12-01T09:14:22+03:00" `
    -Files   @(".gitignore", ".env.example")

# ── 3. Commit 2 — Dec 1, 09:47 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Add requirements.txt with core dependencies" `
    -Date    "2025-12-01T09:47:05+03:00" `
    -Files   @("requirements.txt")

# ── 4. Commit 3 — Dec 1, 10:23 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Setup Django project scaffold with manage.py and wsgi/asgi" `
    -Date    "2025-12-01T10:23:41+03:00" `
    -Files   @("manage.py", "bookstore/__init__.py", "bookstore/wsgi.py", "bookstore/asgi.py")

# ── 5. Commit 4 — Dec 1, 10:51 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Configure settings: PostgreSQL, static files, env vars" `
    -Date    "2025-12-01T10:51:17+03:00" `
    -Files   @("bookstore/settings.py", "bookstore/urls.py")

# ── 6. Commit 5 — Dec 2, 08:37 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Add Firebase storage utility module" `
    -Date    "2025-12-02T08:37:53+03:00" `
    -Files   @("bookstore/firebase_utils.py")

# ── 7. Commit 6 — Dec 2, 09:12 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Create accounts app: custom User model with avatar and bio" `
    -Date    "2025-12-02T09:12:08+03:00" `
    -Files   @(
        "accounts/__init__.py", "accounts/apps.py", "accounts/models.py",
        "accounts/admin.py", "accounts/views.py", "accounts/urls.py",
        "accounts/migrations/__init__.py"
    )

# ── 8. Commit 7 — Dec 2, 09:44 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Create books and core apps with stub views and URL configs" `
    -Date    "2025-12-02T09:44:31+03:00" `
    -Files   @(
        "books/__init__.py", "books/apps.py", "books/models.py",
        "books/admin.py", "books/views.py", "books/urls.py",
        "books/migrations/__init__.py",
        "core/__init__.py", "core/apps.py", "core/views.py",
        "core/urls.py", "core/migrations/__init__.py"
    )

# ── 9. Commit 8 — Dec 2, 10:08 ───────────────────────────────────────────
Invoke-BackdatedCommit `
    -Message "Add base template, dark CSS design system, and global JS" `
    -Date    "2025-12-02T10:08:44+03:00" `
    -Files   @(
        "templates/base.html",
        "static/css/style.css",
        "static/js/main.js"
    )

# ── 10. Switch back to master and merge with --no-ff ─────────────────────
git checkout master
$env:GIT_AUTHOR_DATE    = "2025-12-02T10:47:19+03:00"
$env:GIT_COMMITTER_DATE = "2025-12-02T10:47:19+03:00"
git merge --no-ff setup/init -m "Merge branch 'setup/init': P1 project scaffold complete"
Remove-Item Env:\GIT_AUTHOR_DATE    -ErrorAction SilentlyContinue
Remove-Item Env:\GIT_COMMITTER_DATE -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host " P1 git history written successfully!" -ForegroundColor Green
Write-Host " Branch 'setup/init' merged into master." -ForegroundColor Green
Write-Host " Run: git log --oneline --graph --all" -ForegroundColor Yellow
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
