# SRS Setup and Run Script
Set-Location "C:\Users\Mesay Computer\SRS"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " SRS - Student Registration System Setup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Install dependencies
Write-Host "`n[1/5] Installing dependencies..." -ForegroundColor Yellow
python -m pip install django djangorestframework djangorestframework-simplejwt django-cors-headers Pillow python-decouple django-axes
if ($LASTEXITCODE -ne 0) { Write-Host "ERROR: pip failed" -ForegroundColor Red; exit 1 }

# 2. Create logs dir
Write-Host "`n[2/5] Creating logs directory..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# 3. Migrations
Write-Host "`n[3/5] Running migrations..." -ForegroundColor Yellow
python manage.py makemigrations accounts students courses enrollment notifications audit
python manage.py migrate
if ($LASTEXITCODE -ne 0) { Write-Host "ERROR: migrate failed" -ForegroundColor Red; exit 1 }

# 4. Seed data
Write-Host "`n[4/5] Seeding demo data..." -ForegroundColor Yellow
python manage.py seed_data

# 5. Static files
Write-Host "`n[5/5] Collecting static files..." -ForegroundColor Yellow
python manage.py collectstatic --noinput 2>&1 | Out-Null

Write-Host "`n============================================" -ForegroundColor Green
Write-Host " Setup complete! Starting server..." -ForegroundColor Green
Write-Host " Open: http://127.0.0.1:8000" -ForegroundColor Green
Write-Host " Login credentials:" -ForegroundColor Green
Write-Host "   Admin:      admin@srs.edu      / Admin@1234" -ForegroundColor White
Write-Host "   Registrar:  registrar@srs.edu  / Registrar@1234" -ForegroundColor White
Write-Host "   Instructor: instructor@srs.edu / Instructor@1234" -ForegroundColor White
Write-Host "   Student:    student@srs.edu    / Student@1234" -ForegroundColor White
Write-Host "============================================" -ForegroundColor Green

python manage.py runserver
