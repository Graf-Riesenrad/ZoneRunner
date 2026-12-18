@echo off
setlocal
pushd "%~dp0" || (
    echo Error: Cannot access the build directory.
    pause
    exit /b 1
)

if not exist ".env-build\Scripts\python.exe" (
    echo Error: .env-build\Scripts\python.exe not found.
    goto :error
)
if not exist "gps_data\tarifzonen.gpkg" (
    echo Error: gps_data\tarifzonen.gpkg not found.
    goto :error
)

".env-build\Scripts\python.exe" -m PyInstaller --onedir --console --name ZoneRunner --paths src --collect-data pyogrio --hidden-import pyogrio._geometry src\main.py
if errorlevel 1 goto :error

if not exist "dist\ZoneRunner\gps_data\" mkdir "dist\ZoneRunner\gps_data"
if errorlevel 1 goto :error
copy /Y "gps_data\tarifzonen.gpkg" "dist\ZoneRunner\gps_data\tarifzonen.gpkg" >nul
if errorlevel 1 goto :error

echo Build complete: dist\ZoneRunner\ZoneRunner.exe
pause
popd
exit /b 0

:error
echo Build failed.
pause
popd
exit /b 1
