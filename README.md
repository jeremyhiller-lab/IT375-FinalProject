# IT375 Final Project - Secure Notes Application

## Name & Track
* Jeremy Hiller
* Track A: Build Secure From the Start: Secure Notes Web Application Flask + HTML Template.

## What the Application Does
A small web based notes app with flask and sqlite that has user authentication, role-based access control ('user' and 'admin'), encrypted note storage, and an admin panel for viewing users and notes, creating user accounts, and deleting notes. New accounts created by an admin always receive the 'user' role.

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
    export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
    export NOTES_ENCRYPTION_KEY="$(python3 -c 'import os; print(os.urandom(32).hex())')"
    python3 init_db.py
    python3 app.py
    ```

    (Windows Powershell)
    ```powershell
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install flask cryptography
    $env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
    $env:NOTES_ENCRYPTION_KEY = (python -c "import os; print(os.urandom(32).hex())")
    python init_db.py
    python app.py
    ```

   Generate these keys only once for this database and keep them private and outside the repository. In the same terminal, restart the app with `python3 app.py`; do not run the key-generation commands again. In a new terminal, restore the same saved key values before running the app. Changing or losing `NOTES_ENCRYPTION_KEY` makes existing notes unreadable.

4. Open 'http://127.0.0.1:5000' in your web browser.
5. Login with a test account.
6. Add a couple of notes and search.
7. Logout.
8. Press Ctrl + C to stop the server