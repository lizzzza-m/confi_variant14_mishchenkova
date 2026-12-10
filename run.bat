@echo off
where py >nul 2>nul
if errorlevel 1 (
    python -m src.main %*
) else (
    py -m src.main %*
)
exit /b %errorlevel%
