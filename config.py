from flask import url_for, request
import mysql.connector
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
env_path = ROOT / ".env"
if env_path.exists():
    load_dotenv(env_path)
# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "peachtree"),
    "autocommit": os.getenv("DB_AUTOCOMMIT", "False").lower() in ("1", "true", "yes"),
    "port": int(os.getenv("DB_PORT", 3306)),
}
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")

# # App configuration
# SECRET_KEY = "change-me-in-production"

# helper reused in templates
def page_wrapper(title, body_html):
    nav_html = f"""
    <nav style="margin-bottom:1rem;">
        <a href="{url_for('main_menu')}">🏠 Main Menu</a> |
        <a href="{url_for('population_form')}">Population Form</a> |
        <a href="{url_for('holiday_list')}">Holiday List</a> |
        <a href="{url_for('report1')}">Report 1</a> |
        <a href="{url_for('report2')}">Report 2</a> |
        <a href="{url_for('report3')}">Report 3</a> |
        <a href="{url_for('report4')}">Report 4</a> |
        <a href="{url_for('report5')}">Report 5</a> |
        <a href="{url_for('report6')}">Report 6</a> |
        <a href="{url_for('report7')}">Report 7</a> |
        <a href="{url_for('report8')}">Report 8</a>
    </nav>
    """
    home_btn = ""
    if request.path != url_for('main_menu'):
        home_btn = f'<a class="btn btn-home" href="{url_for("main_menu")}" title="Back to Main Menu">Home</a>'

    html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8"/>
            <title>{title}</title>
            <style>
                body {{ font-family: system-ui, sans-serif; margin: 2rem; }}
                table {{ border-collapse: collapse; width: 100%; margin-bottom:2rem; }}
                th, td {{ border: 1px solid #ccc; padding: 0.4rem 0.6rem; text-align:left; }}
                th {{ background:#f7f7f7; }}
                .ok250 {{ background-color: #c8f7c5; }}
                .warn30 {{ background-color: #f7c5c5; }}
                .box {{ border:1px solid #aaa; padding:1rem; margin-bottom:1rem; border-radius:6px; }}
                .inline-form label {{ display:block; margin-top:0.5rem; }}
                .inline-form input, .inline-form select {{ padding:0.4rem; min-width:200px; }}
                .btn {{ display:inline-block; padding:0.4rem 0.8rem; border:1px solid #333; background:#eee;
                        border-radius:4px; text-decoration:none; color:#000; margin-top:0.5rem; }}
            </style>
        </head>
        <body>
            <h1>Team 011 — CS6400 Phase 3 Demo：Peachtree Savings Club</h1>
            {nav_html}
            {body_html}
            {home_btn}
        </body>
        </html>
        """
    return html
    # html = f"""
    # <!DOCTYPE html>
    # <html>
    # <head>
    #     <meta charset="utf-8"/>
    #     <title>{title}</title>
    #     <style>
    #         body {{ font-family: system-ui, sans-serif; margin: 2rem; }}
    #         table {{ border-collapse: collapse; width: 100%; margin-bottom:2rem; }}
    #         th, td {{ border: 1px solid #ccc; padding: 0.4rem 0.6rem; text-align:left; }}
    #         th {{ background:#f7f7f7; }}
    #         .ok250 {{ background-color: #c8f7c5; }} /* green-ish */
    #         .warn30 {{ background-color: #f7c5c5; }} /* red-ish */
    #         .box {{ border:1px solid #aaa; padding:1rem; margin-bottom:1rem; border-radius:6px; }}
    #         .inline-form label {{ display:block; margin-top:0.5rem; }}
    #         .inline-form input, .inline-form select {{ padding:0.4rem; min-width:200px; }}
    #         .btn {{ display:inline-block; padding:0.4rem 0.8rem; border:1px solid #333; background:#eee;
    #                 border-radius:4px; text-decoration:none; color:#000; margin-top:0.5rem; }}
    #     </style>
    # </head>
    # <body>
    #     <h1>Team 011 — CS6400 Phase 3 Demo：Peachtree_Savings_Club</h1>
    #     {nav_html}
    #     {body_html}
    #     <a class="btn btn-home" href="{url_for('main_menu')}" title="Back to Main Menu">Home</a>
    # </body>
    # </html>
    # """
    # return html
