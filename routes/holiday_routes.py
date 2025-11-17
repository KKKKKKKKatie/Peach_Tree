import re

from flask import request, render_template_string, url_for
from datetime import date, datetime
from config import page_wrapper
from db import query_one, exec_write, query_all


def register_holiday_routes(app):
    @app.route("/holidays")
    def holiday_list():
        """
        Display all holidays stored in the database.
        Shows month and day only (MM-DD), not the year.
        """
        holidays = query_all(
            """
            SELECT d.CalendarDate, h.Name
            FROM Date d
            JOIN Holiday h ON d.CalendarDate = h.CalendarDate
            ORDER BY d.CalendarDate ASC;
            """
        )

        # Format table rows: only show MM-DD (hide the year)
        rows_html = "".join(
            f"<tr><td>{h['CalendarDate'].strftime('%Y-%m-%d')}</td><td>{h['Name']}</td></tr>"
            for h in holidays
        )

        body = f"""
        <div class="box">
            <h2>Holiday List</h2>
            <table>
                <tr><th>Date (YYYY-MM-DD)</th><th>Name</th></tr>
                {rows_html or "<tr><td colspan='2'>(none)</td></tr>"}
            </table>

            <a class="btn" href="{url_for('holiday_add')}">Add Holiday</a>
        </div>
        """
        return render_template_string(page_wrapper("Holiday List", body))

    @app.route("/holidays/add", methods=["GET", "POST"])
    def holiday_add():
        """
        Add a new holiday record.
        Rules:
        - Input date must be in YYYY-MM-DD format.
        - Multiple holidays may share the same name across different dates.
        - Only one holiday is allowed on the same date.
        """
        if request.method == "POST":
            new_date = request.form.get("holiday_date", "").strip()
            new_name = request.form.get("holiday_name", "").strip()

            # --- Input Validation ---

            # 1) Non-empty checks
            if not new_date:
                return "<script>alert('ERROR: Please select a date (YYYY-MM-DD).'); window.history.back();</script>"
            if not new_name:
                return "<script>alert('ERROR: Holiday name is required.'); window.history.back();</script>"

            # 2) Enforce strict YYYY-MM-DD format first (regex), then parse
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", new_date):
                return "<script>alert('ERROR: Date must be in YYYY-MM-DD format.'); window.history.back();</script>"

            try:
                # Validate that the date actually exists (e.g., 2025-02-30 should fail)
                datetime.strptime(new_date, "%Y-%m-%d")
            except ValueError:
                return "<script>alert('ERROR: Invalid calendar date (YYYY-MM-DD).'); window.history.back();</script>"

            # Check if date already exists
            existing_date = query_one(
                "SELECT COUNT(*) AS c FROM Holiday WHERE CalendarDate=%s;", (new_date,)
            )["c"]

            if existing_date and existing_date > 0:
                return f"<script>alert('ERROR: A holiday already exists for this date.'); window.history.back();</script>"

            # Check if holiday name already exists (case-insensitive)
            existing_name = query_one(
                "SELECT COUNT(*) AS c FROM Holiday WHERE LOWER(Name)=LOWER(%s);", (new_name,)
            )["c"]
            # there can be two or more holidays with the same name
            # if existing_name and existing_name > 0:
            #     return f"<script>alert('ERROR: Holiday name already exists.'); window.history.back();</script>"

            # Passed all validations → insert into database
            exec_write(
                """
                INSERT INTO Date (CalendarDate)
                SELECT %s
                WHERE NOT EXISTS (
                    SELECT 1 FROM Date d WHERE d.CalendarDate = %s
                );
                """,
                (new_date, new_date),
            )

            exec_write(
                "INSERT INTO Holiday (CalendarDate, Name) VALUES (%s, %s);",
                (new_date, new_name),
            )

            # Show success popup and redirect
            return f"""
            <script>
                alert("Holiday '{new_name}' added successfully!");
                window.location.href = "{url_for('holiday_list')}";
            </script>
            """

        # --- Render the add form (GET request) ---
        form_html = f"""
        <div class="box">
            <h2>Add Holiday</h2>
            <form method="POST" class="inline-form">
                <label>Holiday Date (YYYY-MM-DD):
                    <input type="text" name="holiday_date" placeholder="e.g. 2025-12-25" required />
                </label>
                <label>Holiday Name:
                    <input type="text" name="holiday_name" required />
                </label>
                <div style="margin-top: 1rem;">
                    <button class="btn" type="submit">Save</button>
                    <a class="btn" href="{url_for('holiday_list')}">Back</a>
                </div>
            </form>
        </div>
        """

        return render_template_string(page_wrapper("Add Holiday", form_html))
