@echo off
REM Ollama Configuration Test Runner for Windows

echo ====================================================================
echo Ollama Configuration Test Harness
echo ====================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
)

REM Check if requirements are installed
pip show requests >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    echo.
)

REM Parse arguments
if "%1"=="" (
    set TEST_TYPE=behavioral
) else (
    set TEST_TYPE=%1
)

if "%2"=="" (
    set URL=http://localhost:11434
) else (
    set URL=%2
)

echo Test Type: %TEST_TYPE%
echo Ollama URL: %URL%
echo.

if "%TEST_TYPE%"=="basic" (
    echo Running basic API query test...
    python ollama_test_harness.py --url %URL%
) else if "%TEST_TYPE%"=="behavioral" (
    echo Running behavioral test...
    python ollama_config_tester.py --url %URL%
) else if "%TEST_TYPE%"=="example" (
    echo Running examples...
    python example_usage.py
) else (
    echo Unknown test type: %TEST_TYPE%
    echo Usage: run_test.bat [basic^|behavioral^|example] [url]
    echo Example: run_test.bat behavioral http://localhost:11434
)

echo.
pause

