#!/bin/bash
echo "Сборка исполняемого файла для Windows..."
echo ""

# Создание виртуального окружения (если нужно)
if [ ! -d "venv" ]; then
    echo "Создание виртуального окружения..."
    python3 -m venv venv
fi

# Активация виртуального окружения
source venv/bin/activate

# Установка зависимостей
echo "Установка зависимостей..."
pip install -r requirements.txt

# Сборка exe файла (требуется wine или Windows)
echo ""
echo "Сборка exe файла..."
echo "Примечание: для сборки .exe на Linux/Mac требуется wine или выполнение на Windows"
pyinstaller --onefile --windowed --name="ExperimentApp" main.py

echo ""
echo "Готово! Исполняемый файл находится в папке dist/ExperimentApp.exe"
echo ""

