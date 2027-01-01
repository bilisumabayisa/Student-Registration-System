@echo off
echo ============================================
echo  SRS - Student Registration System Setup
echo ============================================

cd /d "C:\Users\Mesay Computer\SRS"

echo.
echo [1/5] Installing Python dependencies...
python -m pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow python-decouple django-axes
if %ERRORLEVEL% neq 0 (echo ERROR: pip install failed & pause & exit /b 1)

echo.
echo [2/5] Creating logs directory...
if not exist logs mkdir logs

echo.
echo [3/5] Running database migrations...
python manage.py makemigrations accounts students courses enrollment notifications audit
python manage.py migrate
if %ERRORLEVEL% neq 0 (echo ERROR: migrate failed & pause & exit /b 1)

echo.
echo [4/5] Seeding demo data...
python manage.py seed_data

echo.
echo [5/5] Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ============================================
echo  Setup complete!
echo  Starting development server...
echo  Open: http://127.0.0.1:8000
echo ============================================
echo.
python manage.py runserver

pause
