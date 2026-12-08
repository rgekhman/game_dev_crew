@echo off
REM Run this from inside your game_dev_crew project folder
REM (the folder that contains crewai-env, src, knowledge, etc.)

echo Creating .gitignore...
(
echo # Virtual environment
echo crewai-env/
echo venv/
echo .venv/
echo.
echo # Python cache
echo __pycache__/
echo *.py[cod]
echo *.egg-info/
echo.
echo # CrewAI run artifacts
echo output/
echo knowledge/previous_runs/
echo.
echo # Editor
echo .vscode/
echo.
echo # OS cruft
echo .DS_Store
echo Thumbs.db
) > .gitignore

echo.
echo Initializing git repo...
git init

echo.
echo Staging files...
git add .

echo.
echo ==================================================
echo Review the list below - crewai-env should NOT appear
echo ==================================================
git status

echo.
set /p CONFIRM="Does this look right? Commit now? (y/n): "
if /i "%CONFIRM%"=="y" (
    git commit -m "Initial commit"
    echo.
    echo Done. Now add your GitHub remote and push:
    echo   git remote add origin https://github.com/YOUR_USERNAME/game_dev_crew.git
    echo   git branch -M main
    echo   git push -u origin main
) else (
    echo Skipped commit. Fix .gitignore or unstage files with: git reset
)

pause
