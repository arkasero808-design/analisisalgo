@echo off
cd /d "%~dp0"
echo ==========================================================
echo   MODE AUTO-SYNC GITHUB AKTIF (Memantau perubahan file...)
echo   Biarkan jendela ini terbuka saat mengedit kode.
echo   Tekan Ctrl + C untuk menghentikan pemantauan.
echo ==========================================================

git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo.
    set /p REPO_URL="Masukkan URL Repo GitHub terlebih dahulu (contoh: https://github.com/arkasero808-design/integer-knapsack.git): "
    git remote add origin "%REPO_URL%"
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "while ($true) { git add -A; $diff = git status --porcelain; if ($diff) { $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'; Write-Host \"[$ts] Perubahan terdeteksi, meng-upload ke GitHub...\" -ForegroundColor Green; git commit -m \"Auto-update ($ts)\"; git push -u origin main; Write-Host \"[$ts] Berhasil ter-update di GitHub!\" -ForegroundColor Cyan }; Start-Sleep -Seconds 4 }"
