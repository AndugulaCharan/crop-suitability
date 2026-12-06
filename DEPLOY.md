# Deploying Smart Crop Suitability to a cloud host (Render example)

The app runs from `uvicorn app.main:app`. A cloud host runs this command for you,
so no laptop, Uvicorn window or ngrok is needed.

## 1. Before you start
- Do NOT upload `run_project.bat.txt` (it contains your MySQL password). It is listed in `.gitignore`.
  Use `run_project.example.bat` as a template for local runs.
- `requirements.txt` now lists exact versions and includes `mysql-connector-python`.
  `scikit-learn==1.9.0` matches the version used to save `models/crop_model.joblib`.

## 2. Put the project on GitHub
1. Create a new GitHub repository (public or private).
2. Upload the contents of this folder (app, data, models, notebooks, reports, tests,
   requirements.txt, Procfile, render.yaml, .gitignore). Do not upload `.venv312`.

## 3. Create the web service on Render
1. Sign in at render.com with GitHub -> New -> Web Service -> select your repository.
2. Settings:
   - Runtime: Python 3
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
   - Environment variable: `PYTHON_VERSION` = `3.12.3`
   (If you choose "Blueprint", `render.yaml` fills these in for you.)
3. Create the service and wait for the build to finish.
4. Open the URL shown by Render (for example https://your-service.onrender.com).
   Visit `/health` first; it should show {"status":"ok"}.

## 4. Database
- Without any DB variables the app saves each prediction in a SQLite file
  (`predictions.db`). On free hosts this file is erased when the service restarts,
  so use it only for demonstration.
- To keep predictions permanently, use a cloud MySQL database and add these
  environment variables in the Render dashboard:
  `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.
  The `predictions` table is created automatically on the first prediction.
  When `DB_PASSWORD` is set the app uses MySQL, as it did on your laptop.

## 5. Test the deployed link
- Open the landing page, enter values, press "Recommend Suitable Crops".
- POST test: send JSON to `https://<your-url>/api/predict`.
- Free plans may sleep after inactivity; open the link a few minutes before the demo.

Other hosts (Railway, PythonAnywhere, Hugging Face Spaces) use the same start command
or the included `Procfile`.
