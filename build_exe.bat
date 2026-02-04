@echo off
echo Сборка исполняемого файла для Windows...
echo.

REM Создание виртуального окружения (если нужно)
if not exist "venv" (
    echo Создание виртуального окружения...
    python -m venv venv
)

REM Активация виртуального окружения
call venv\Scripts\activate.bat

REM Установка зависимостей
echo Установка зависимостей...
pip install -r requirements.txt

REM Сборка exe файла
echo.
echo Сборка exe файла...
pyinstaller --onefile --windowed --name="ExperimentApp" main.py

echo.
echo Готово! Исполняемый файл находится в папке dist\ExperimentApp.exe
echo.
pause

