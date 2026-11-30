@echo off
rem Empaqueta el parcheador en dist\FF2_Traduccion_ES_v1.0\ y dist\FF2_Traduccion_ES_v1.0.zip (SPEC 02, SPEC 04).
rem Requisito: haber generado antes parche\ff2_es.patch con
rem   python parche\build_patch.py <iso_original>
setlocal
cd /d "%~dp0.."

if not exist "parche\ff2_es.patch" (
    echo [-] Falta parche\ff2_es.patch. Ejecuta antes: python parche\build_patch.py ^<iso_original^>
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [+] Creando .venv...
    python -m venv .venv || exit /b 1
)

".venv\Scripts\python.exe" -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo [+] Instalando PyInstaller en .venv...
    ".venv\Scripts\python.exe" -m pip install --upgrade pyinstaller || exit /b 1
)

".venv\Scripts\python.exe" -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo [+] Instalando Pillow en .venv...
    ".venv\Scripts\python.exe" -m pip install --upgrade pillow || exit /b 1
)
".venv\Scripts\python.exe" parche\make_icon.py || exit /b 1

rem Limpia builds anteriores (onefile .exe suelto, carpeta y .zip).
if exist "dist\FF2_Traduccion_ES_v1.0.exe" del /q "dist\FF2_Traduccion_ES_v1.0.exe"
if exist "dist\FF2_Traduccion_ES_v1.0.zip" del /q "dist\FF2_Traduccion_ES_v1.0.zip"

rem --onedir (SPEC 04): el --onefile lo marca Defender como Sabsik.TE.A!ml.
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onedir --windowed ^
    --name "FF2_Traduccion_ES_v1.0" ^
    --icon "parche\icono.ico" ^
    --paths parche ^
    --add-data "parche\ff2_es.patch;." ^
    --add-data "parche\LEEME.txt;." ^
    --add-data "parche\icono.ico;." ^
    --add-data "parche\logo_saul_48.png;." ^
    --add-data "parche\paypal_18.png;." ^
    --add-data "parche\titulo_380.png;." ^
    --add-data "parche\ff2_sound.mp3;." ^
    parche\gui.py || exit /b 1

rem tar (incluido en Windows 10/11) crea un .zip estándar con rutas "/".
tar -a -c -f "dist\FF2_Traduccion_ES_v1.0.zip" -C dist "FF2_Traduccion_ES_v1.0" || exit /b 1

echo [+] Listo: dist\FF2_Traduccion_ES_v1.0\FF2_Traduccion_ES_v1.0.exe
echo [+] Para publicar: dist\FF2_Traduccion_ES_v1.0.zip
endlocal
