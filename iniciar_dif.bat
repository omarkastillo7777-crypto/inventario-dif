@echo off
TITLE Sistema DIF - Cargando...

cd /d C:\Users\omar castillo perez\Downloads\inventario.dif

:: 0.5. Validación: Verificar que la base de datos exista
if not exist "db.sqlite3" (
    mshta "javascript:alert('¡Atención! No se encuentra el archivo de la base de datos (db.sqlite3). Asegúrate de no haberlo movido.');close();"
    exit
)

:: 1. Limpiar procesos viejos de python por seguridad
taskkill /f /im python.exe > nul 2>&1

:: 2. Crear respaldo único con fecha y hora exacta
if not exist "respaldos" mkdir respaldos
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-3 delims=: " %%a in ('time /t') do (set mytime=%%a-%%b-%%c)
copy db.sqlite3 "respaldos\db_respaldo_%mydate%_%mytime%.sqlite3" > nul

:: 3. Iniciar el servidor Django usando el entorno virtual .venv
start /b .venv\Scripts\python.exe manage.py runserver 8000 > nul 2>&1

:: 4. Abrir la pantalla de carga gráfica
start "" "C:\Users\omar castillo perez\Downloads\inventario.dif\cargando.html"

:: 5. Esperar 3 segundos a que arranque bien el servidor
timeout /t 3 /nobreak > nul

start chrome http://127.0.0.1:8000/
exit