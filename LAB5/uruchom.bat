@echo off
setlocal
pushd "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.13 -m venv .venv
  if errorlevel 1 goto blad
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto blad
cd mini-shop
"..\.venv\Scripts\python.exe" manage.py check
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py migrate --noinput
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py oscar_populate_countries
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py seed_lab
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py seed_lab3
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py seed_lab4
if errorlevel 1 goto blad
"..\.venv\Scripts\python.exe" manage.py seed_lab5
if errorlevel 1 goto blad
echo Otworz w przegladarce: http://127.0.0.1:8005/
"..\.venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8005
popd
exit /b
:blad
echo Wystapil blad. Sprawdz komunikat powyzej.
echo Wymagany jest Python 3.13 oraz polaczenie z Internetem przy pierwszym uruchomieniu.
pause
popd
exit /b 1
