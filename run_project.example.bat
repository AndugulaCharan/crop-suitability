cd /d "PATH\TO\YOUR\PROJECT"
.venv312\Scripts\activate.bat

REM Fill in your own values. Never commit the real password.
set DB_HOST=127.0.0.1
set DB_PORT=3306
set DB_USER=root
set "DB_PASSWORD=YOUR_PASSWORD"
set DB_NAME=crop_project

python -m uvicorn app.main:app --reload
