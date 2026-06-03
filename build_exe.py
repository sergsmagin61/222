import os
import subprocess
import sys

# Удаляем старые сборки
import shutil
if os.path.exists("dist"):
    shutil.rmtree("dist")
if os.path.exists("build"):
    shutil.rmtree("build")

# Устанавливаем pyinstaller если нет
subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])

# Команда сборки через python -m
cmd = [
    sys.executable, "-m", "PyInstaller",
    "--onefile",
    "--windowed",
    "--name", "Chitaigorod",
    "--add-data", "picture.png;.",
    "--add-data", "logo.png;.",
    "--hidden-import=mysql.connector",
    "--hidden-import=PIL",
    "--hidden-import=openpyxl",
    "login.py"
]

subprocess.run(cmd)

print("\n✅ Готово! Файл находится в папке dist/Chitaigorod.exe")