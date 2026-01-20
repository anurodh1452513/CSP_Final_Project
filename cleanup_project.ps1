# DCATS Project - Complete Cleanup Script
# Removes ALL unnecessary files and folders

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "DCATS Complete Project Cleanup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$projectRoot = "c:\Users\dell\Downloads\FinalAssignment\FinalAssignment\Cybersecurity_project\DCATS"

# Remove unnecessary markdown documentation files
$docsToRemove = @(
    "2FA_INTEGRATION_GUIDE.md",
    "ADMIN_SECURITY_UPDATE.md",
    "BACKEND_ANALYSIS.md",
    "BACKEND_OPTIMIZATION_SUMMARY.md",
    "COMPLETION_CHECKLIST.md",
    "CONFIGURATION_GUIDE.txt",
    "FINAL_REPORT.md",
    "FINAL_SUMMARY.md",
    "FIX_REPORT.md",
    "IMPLEMENTATION_COMPLETE.md",
    "POSTGRESQL_SETUP.md",
    "POSTGRESQL_TROUBLESHOOTING.md",
    "POSTGRESQL_TRUST_SETUP.md",
    "QUICK_FIX.md",
    "QUICK_REFERENCE.md",
    "SYSTEM_SETUP_GUIDE.md",
    "SYSTEM_TEST_REPORT.md",
    "system_architecture.txt",
    "PROJECT_STATUS.txt"
)

Write-Host "Step 1: Removing unnecessary documentation files..." -ForegroundColor Yellow
$removed = 0
foreach ($file in $docsToRemove) {
    $filePath = Join-Path $projectRoot $file
    if (Test-Path $filePath) {
        Remove-Item $filePath -Force
        Write-Host "  Removed: $file" -ForegroundColor Green
        $removed++
    }
}
Write-Host "  Removed $removed documentation files" -ForegroundColor Cyan
Write-Host ""

# Remove debug scripts from root
$debugScripts = @(
    "debug_output.txt",
    "debug_report_serializer.py",
    "debug_url_scan.py",
    "verify_platform_forensics.py"
)

Write-Host "Step 2: Removing debug scripts..." -ForegroundColor Yellow
$debugRemoved = 0
foreach ($file in $debugScripts) {
    $filePath = Join-Path $projectRoot $file
    if (Test-Path $filePath) {
        Remove-Item $filePath -Force
        Write-Host "  Removed: $file" -ForegroundColor Green
        $debugRemoved++
    }
}
Write-Host "  Removed $debugRemoved debug scripts" -ForegroundColor Cyan
Write-Host ""

# Remove docs folder if it exists
Write-Host "Step 3: Removing docs folder..." -ForegroundColor Yellow
$docsFolder = Join-Path $projectRoot "docs"
if (Test-Path $docsFolder) {
    Remove-Item $docsFolder -Recurse -Force
    Write-Host "  Removed: docs folder" -ForegroundColor Green
}
else {
    Write-Host "  docs folder not found" -ForegroundColor Gray
}
Write-Host ""

# Remove .vscode folder
Write-Host "Step 4: Removing .vscode folder..." -ForegroundColor Yellow
$vscodeFolder = Join-Path $projectRoot ".vscode"
if (Test-Path $vscodeFolder) {
    Remove-Item $vscodeFolder -Recurse -Force
    Write-Host "  Removed: .vscode folder" -ForegroundColor Green
}
else {
    Write-Host "  .vscode folder not found" -ForegroundColor Gray
}
Write-Host ""

# Remove .venv folder (duplicate of venv in backend)
Write-Host "Step 5: Removing .venv folder..." -ForegroundColor Yellow
$venvFolder = Join-Path $projectRoot ".venv"
if (Test-Path $venvFolder) {
    Remove-Item $venvFolder -Recurse -Force
    Write-Host "  Removed: .venv folder" -ForegroundColor Green
}
else {
    Write-Host "  .venv folder not found" -ForegroundColor Gray
}
Write-Host ""

# Remove .git folder (version control not needed for submission)
Write-Host "Step 6: Removing .git folder..." -ForegroundColor Yellow
$gitFolder = Join-Path $projectRoot ".git"
if (Test-Path $gitFolder) {
    Remove-Item $gitFolder -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "  Removed: .git folder" -ForegroundColor Green
}
else {
    Write-Host "  .git folder not found" -ForegroundColor Gray
}
Write-Host ""

# Remove batch files (can use direct commands)
Write-Host "Step 7: Removing batch files..." -ForegroundColor Yellow
$batchFiles = @(
    "run_all.bat",
    "run_backend.bat",
    "run_migrations.bat"
)
$batchRemoved = 0
foreach ($file in $batchFiles) {
    $filePath = Join-Path $projectRoot $file
    if (Test-Path $filePath) {
        Remove-Item $filePath -Force
        Write-Host "  Removed: $file" -ForegroundColor Green
        $batchRemoved++
    }
}
Write-Host "  Removed $batchRemoved batch files" -ForegroundColor Cyan
Write-Host ""

# Remove setup scripts (already configured)
Write-Host "Step 8: Removing setup scripts..." -ForegroundColor Yellow
$setupFiles = @(
    "setup_database.ps1",
    "setup_database.sql"
)
$setupRemoved = 0
foreach ($file in $setupFiles) {
    $filePath = Join-Path $projectRoot $file
    if (Test-Path $filePath) {
        Remove-Item $filePath -Force
        Write-Host "  Removed: $file" -ForegroundColor Green
        $setupRemoved++
    }
}
Write-Host "  Removed $setupRemoved setup files" -ForegroundColor Cyan
Write-Host ""

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Cleanup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Final Project Structure:" -ForegroundColor Yellow
Write-Host "  backend/          - Django application" -ForegroundColor Green
Write-Host "  frontend/         - React application" -ForegroundColor Green
Write-Host "  .env              - Environment config" -ForegroundColor Green
Write-Host "  .env.example      - Example config" -ForegroundColor Green
Write-Host "  README.txt        - Complete documentation" -ForegroundColor Green
Write-Host "  cleanup_project.ps1 - This cleanup script" -ForegroundColor Green
Write-Host ""
Write-Host "Total files removed: $($removed + $debugRemoved + $batchRemoved + $setupRemoved)" -ForegroundColor Cyan
Write-Host ""
Write-Host "Your project is now clean and ready for submission!" -ForegroundColor White
Write-Host ""
