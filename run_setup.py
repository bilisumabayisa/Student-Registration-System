"""
SRS Setup & Run Script
Run with:  python run_setup.py

Steps:
  1. makemigrations per app
  2. migrate
  3. seed demo data
  4. collectstatic
  5. runserver on 0.0.0.0:8000
"""
import subprocess
import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
PY = sys.executable

def run(cmd, check=True):
    label = ' '.join(str(c) for c in cmd)
    print(f'\n>>> {label}')
    r = subprocess.run(cmd)
    if check and r.returncode != 0:
        print(f'\nERROR: command failed with exit code {r.returncode}')
        sys.exit(r.returncode)
    return r

# 1. Migrations per app (avoids cross-app ordering issues)
APPS = ['accounts', 'students', 'courses', 'enrollment', 'notifications', 'audit']
for app in APPS:
    run([PY, 'manage.py', 'makemigrations', app])

# 2. Apply all migrations
run([PY, 'manage.py', 'migrate'])

# 3. Seed demo data
run([PY, 'manage.py', 'seed_data'])

# 4. Collect static files
run([PY, 'manage.py', 'collectstatic', '--noinput'], check=False)

print('\n' + '=' * 55)
print('  ✅  SRS is ready!  Open: http://127.0.0.1:8000')
print()
print('  Demo credentials:')
print('    admin@srs.edu        / Admin@1234        (Admin)')
print('    registrar@srs.edu    / Registrar@1234    (Registrar)')
print('    instructor@srs.edu   / Instructor@1234   (Instructor)')
print('    student@srs.edu      / Student@1234      (Student)')
print('=' * 55 + '\n')

# 5. Start development server
subprocess.run([PY, 'manage.py', 'runserver', '0.0.0.0:8000'])
