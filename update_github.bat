@echo off
cd /d "%~dp0"
echo ===================================================
echo   SYNC PERUBAHAN KE GITHUB (INTEGER KNAPSACK)
echo ===================================================

git rev-parse --is-inside-work-tree >nul 2>&1
if errorlevel 1 (
    git init -b main
)

git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo.
    echo Remote GitHub belum terhubung.
    set /p REPO_URL="Masukkan URL Repo GitHub (contoh: https://github.com/arkasero808-design/integer-knapsack.git): "
    git remote add origin "%REPO_URL%"
)

git add -A
git diff --cached --quiet
if not errorlevel 1 (
    echo.
    echo [INFO] Tidak ada perubahan file baru untuk di-upload.
) else (
    git commit -m "Update aplikasi Integer Knapsack (%date% %time%)"
)

echo.
echo Mengirim update ke GitHub (branch main)...
git branch -M main
git push -u origin main
echo.
echo ===================================================
echo   SELESAI! GitHub ^& Streamlit otomatis ter-update.
echo ===================================================
pause
