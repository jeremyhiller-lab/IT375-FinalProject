# IT375 Final Project - Secure Notes Application

## Name & Track
* Jeremy Hiller
* Track A: Build Secure From the Start: Secure Notes Web Application Flask + HTML Template.

## What the Application Does
A small web based notes app with flask and sqlite that has user authentication, role-based access control ('user' and 'admin') and Admin Panel for managing users with their notes.

## Test Account for Each Role
* **User** username 'student1', password 'UserPass123!' - can access notes
* **Admin** username 'admin1', password 'AdminPass123!' - can access notes and Admin Panel

## Commands to Install & Run
1. Download the repository zip from GitHub and unzip.
2. Open folder in terminal or powershell.
3. Run the following:

    (macOS Terminal)
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install flask cryptography
    export NOTES_ENCRYPTION_KEY="$(python3 -c 'import os; print(os.urandom(32).hex())')"
    python3 init_db.py
    python3 app.py
    ```

    (Windows Powershell)
    ```powershell
    if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) { winget install --id Python.Python.3.12 -e --source winget --accept-source-agreements --accept-package-agreements }
    
    Close Powershell and Reopen on successful install of python

    if (Test-Path ".\IT375-FinalProject-main\app.py") { cd .\IT375-FinalProject-main }
    if (Get-Command py -ErrorAction SilentlyContinue) { py -m venv venv } else { python -m venv venv }
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\venv\Scripts\Activate.ps1
    pip install flask cryptography
    $env:NOTES_ENCRYPTION_KEY = -join ((1..64) | ForEach-Object { '{0:x}' -f (Get-Random -Max 16) })
    python init_db.py
    python app.py
    ```

4. Open 'http://127.0.0.1:5000' in your web browser.
5. Login with a test account.
6. Add a couple of notes and search.
7. Logout.
8. Press Ctrl + C to stop the server