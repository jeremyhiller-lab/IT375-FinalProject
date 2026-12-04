# IT375 Final Project

## Track
Track A: Secure Notes Web Application Flask + HTML Template

## Project Structure
app.py Flask routes and note handling
templates/index.html HTML form, search bar and notes list
README.md Project overview and setup instructions

## Setup and How to Run
1. Download the repository zip from GitHub and unzip.
2. Right-click the folder and open it in a command line tool.
3. Run the following:

(macOS Terminal)
python3 -m venv venv
source venv/bin/activate
pip install flask
python3 init_db.py
python3 app.py

(Windows Powershell)
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install flask
python init_db.py
python app.py

4. Open 'http://127.0.0.1:5000' in your web browser.
5. Press Ctrl + C to stop the server