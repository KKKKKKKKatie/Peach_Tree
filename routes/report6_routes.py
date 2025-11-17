"""
Report 6 – State with Highest Volume for Each Category
- For a selected year and month, for each category, show: category name, state with highest units sold, and total units sold in that state.
- Sort by category name (ascending).
"""

from flask import render_template_string, request
from config import page_wrapper
from db import query_all

def register_report6_routes(app):
    @app.route("/report6")
    def report6():
        selected_year = request.args.get("year", "").strip()
        selected_month = request.args.get("month", "").strip()
        years = query_all(
            "SELECT DISTINCT YEAR(CalendarDate) AS Y FROM Date ORDER BY Y DESC;"
        )
        if selected_year:
            months = query_all(
                "SELECT DISTINCT MONTH(CalendarDate) AS M FROM Date WHERE YEAR(CalendarDate) = %s ORDER BY M ASC;",
                (selected_year,))
            print("months:", months)
        else:
            months = []

        results_html = ""
        if selected_year and selected_month:
            rows = query_all(
                """
                SELECT CategoryName, State, TotalUnitsSold
                FROM (
                    SELECT  
                        c.Name AS CategoryName, 
                        s.State, 
                        SUM(ds.Quantity) AS TotalUnitsSold, 
                        RANK() OVER (
                            PARTITION BY c.Name
                            ORDER BY SUM(ds.Quantity) DESC
                        ) AS rnk 
                    FROM Category c 
                    JOIN ProductCategory pc ON c.Name = pc.CategoryName 
                    JOIN Product p ON pc.PID = p.PID 
                    JOIN DailySales ds ON p.PID = ds.ProductPID 
                    JOIN Store s ON ds.StoreNumber = s.StoreNumber 
                    WHERE YEAR(ds.CalendarDate) = %s
                      AND MONTH(ds.CalendarDate) = %s
                    GROUP BY c.Name, s.State 
                ) ranked 
                WHERE rnk = 1 
                ORDER BY CategoryName ASC;
                """,
                (selected_year, selected_month),
            )

            trs = ""
            for r in rows:
                trs += f"""
                <tr>
                    <td>{r['CategoryName']}</td>
                    <td>{r['State']}</td>
                    <td>{r['TotalUnitsSold']}</td>
                </tr>
                """

            results_html = f"""
            <h3>Top States by Units Sold per Category ({selected_year}-{selected_month.zfill(2)})</h3>
            <table>
                <tr>
                    <th>Category</th>
                    <th>State</th>
                    <th>Total Units Sold</th>
                </tr>
                {trs or "<tr><td colspan='3'>(no data)</td></tr>"}
            </table>
            """

        year_opts = "".join(
            [
                f"<option value='{y['Y']}' "
                + ("selected" if str(y["Y"]) == selected_year else "")
                + f">{y['Y']}</option>"
                for y in years
            ]
        )
        month_opts = "".join(
            [
                f"<option value='{m['M']}' "
                + ("selected" if str(m["M"]) == selected_month else "")
                + f">{m['M']:02d}</option>"
                for m in months
            ]
        )

        body = f"""
        <div class="box">
            <h2>State with Highest Volume for each Category</h2>
            <form id="report6-form" method="GET" class="inline-form">
                <label>Year:
                    <select id="year" name="year" required>
                        <option value="">--year--</option>
                        {year_opts}
                    </select>
                </label>

                <label>Month:
                    <select id="month" name="month" required>
                        <option value="">--month--</option>
                        {month_opts}
                    </select>
                </label>

                <button class="btn" type="submit">Generate Report</button>
            </form>
        </div>

        <div class="box">
            {results_html}
        </div>
        
        <script>
            const form = document.getElementById('report6-form');
            const yearSel = document.getElementById('year');
            const monthSel = document.getElementById('month');

            yearSel.addEventListener('change', () => {{
                // Change Make the Month collection change by selected years.
                monthSel.selectedIndex = 0;
                monthSel.required = false;
                monthSel.disabled = true;
                form.submit();
            }});

            const navEntry = performance.getEntriesByType("navigation")[0];
            if (navEntry && navEntry.type === "reload") {{
                console.log("This page was accessed via a reload.");
                yearSel.selectedIndex = 0;
                monthSel.selectedIndex = 0;
                monthSel.disabled = false;
            }};
        </script>
        """
        return render_template_string(page_wrapper("Report 6", body))
