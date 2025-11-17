# Set up

## 1. Create the database in phpMyAdmin
1. Open your browser and go to `http://localhost:8080/phpmyadmin`.
2. Log in with the MySQL username and password that AMPPS uses.
3. In the left sidebar of phpMyAdmin, click `New`.
4. In Create database, type: peachtree, choose `utf8mb4_general_ci` and click `Create`.

## 2. Import the schema and sample data
1. Import `schema.sql`
2. Load Data
   - Import `sample_data.sql`
   - Run `python -m demo_data.convert_demo_data --load_file` to load demo data.

## 3. Create a virtual environment and install Flask + mysql-connector
1. Make the virtual environment:  
   - macOS/Linux: `python3 -m venv venv`  
   - Windows: `python -m venv venv`
2. Activate the virtual environment:  
   - macOS/Linux: `source venv/bin/activate`  
   - Windows: `venv\Scripts\activate`
3. Install the required packages:  
   `pip install flask mysql-connector-python python-dotenv pandas`

## 4. Set Up Environment Variables
Copy the example environment file:  
- macOS/Linux: `cp .env.example .env`  
- Windows (CMD): `copy .env.example .env`  
- Windows (PowerShell): `Copy-Item .env.example .env`

Open `.env` in a text editor and update it with your local MySQL credentials if needed.

The `.env` file is ignored by Git (see `.gitignore`) so that local credentials remain private.

## 5. Run the app
Make sure:
1. AMPPS is running and MySQL is started.
2. You imported `schema.sql` and `sample_data.sql` into `peachtree`.
3. Your virtual env is still active in the terminal (`(venv)` should still show).

Run:  
- macOS/Linux: `python3 main.py`  
- Windows: `python main.py`

You should see something like: `Running on http://127.0.0.1:5000/`  
Now open your browser and go to the page.