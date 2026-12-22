@echo off
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
python manage.py migrate
python manage.py seed_demo
echo.
echo Setup finished. Run run.bat to start the server.
pause
