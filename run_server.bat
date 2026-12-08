@echo off
title Millet Mart - E-Commerce Server
echo ========================================================
echo   MILLET MART - HEALTHY POWDERED FOOD E-COMMERCE
echo ========================================================
echo.
echo [1/3] Applying database migrations...
python manage.py migrate

echo.
echo [2/3] Checking initial sample data...
python manage.py seed_data

echo.
echo [3/3] Starting development server on http://127.0.0.1:8000/ ...
echo.
echo Customer Store : http://127.0.0.1:8000/
echo Admin Portal   : http://127.0.0.1:8000/admin-login/
echo.
echo Default Demo Accounts:
echo   - Customer: customer / customer123
echo   - Admin   : admin / admin123
echo.
echo Press CTRL+C to stop the server.
echo ========================================================
python manage.py runserver 127.0.0.1:8000
pause
