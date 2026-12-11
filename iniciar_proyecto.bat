@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Odd Atelier Vet - servidor
echo ================================================
echo   Odd Atelier Vet - inicio automatico
echo ================================================
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] No se encontro Python. Instala Python 3.12 desde python.org
  echo y marca la casilla "Add python.exe to PATH".
  pause
  exit /b 1
)
if not exist .env (
  echo Creando .env con la configuracion por defecto de Laragon: usuario root sin clave, puerto 3306
  > .env echo DJANGO_SECRET_KEY=clave-local-odd-atelier
  >> .env echo DJANGO_DEBUG=True
  >> .env echo DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
  >> .env echo MYSQL_DATABASE=odd_atelier_vet
  >> .env echo MYSQL_USER=root
  >> .env echo MYSQL_PASSWORD=
  >> .env echo MYSQL_HOST=127.0.0.1
  >> .env echo MYSQL_PORT=3306
)
if not exist .venv\Scripts\activate.bat (
  echo Creando entorno virtual de Python...
  python -m venv .venv || goto error
)
call .venv\Scripts\activate.bat
echo Instalando dependencias...
python -m pip install -q -r requirements.txt || goto error
python crear_base_datos.py || goto error
python manage.py migrate || goto error
python manage.py cargar_veterinarios
echo.
echo Servidor en http://127.0.0.1:8000/  - NO cierres esta ventana
start "" http://127.0.0.1:8000/
python manage.py runserver 8000
pause
exit /b 0
:error
echo.
echo [ERROR] Algo fallo. Copia el mensaje de arriba y envialo a Claude.
pause
exit /b 1
