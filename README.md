## Run the application locally

1. Open Command Prompt in the project folder.
2. Activate the environment:

   ```cmd
   .venv312\Scripts\activate.bat
   ```

3. Start the app:

   ```cmd
   python -m uvicorn app.main:app --reload
   ```

4. Open http://127.0.0.1:8000 in your browser.

Keep Command Prompt open while using the app. Press Ctrl+C to stop it.