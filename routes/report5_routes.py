"""
Report 5 – Air Conditioners on Groundhog Day
- For each year, show: year, total air conditioning units sold, average units sold per day (year/365), and units sold on Groundhog Day (Feb 2).
- Sort by year (ascending).
"""

from flask import render_template_string
from config import page_wrapper
from db import query_all

def register_report5_routes(app):
    @app.route("/report5")
    def report5():
        rows = query_all(
            """
            SELECT  
               YEAR(ds.CalendarDate) AS Year, 
               SUM(ds.Quantity) AS TotalUnitsSold, 
               SUM(ds.Quantity)/365 AS AvgUnitsPerDay, 
               SUM(CASE
                    WHEN MONTH(ds.CalendarDate) = 2
                     AND DAY(ds.CalendarDate) = 2
                    THEN ds.Quantity ELSE 0 END) AS UnitsSoldOnGroundhogDay 
            FROM DailySales ds 
            JOIN Product p ON ds.ProductPID = p.PID 
            JOIN ProductCategory pc ON p.PID = pc.PID 
            JOIN Category c ON pc.CategoryName = c.Name 
            WHERE c.Name = 'Air Conditioning' 
            GROUP BY Year 
            ORDER BY Year ASC;
            """
        )

        tr_rows = ""
        for r in rows:
            tr_rows += f"""
            <tr>
                <td>{r['Year']}</td>
                <td>{r['TotalUnitsSold'] or 0}</td>
                <td>{float(r['AvgUnitsPerDay'] or 0):.2f}</td>
                <td>{r['UnitsSoldOnGroundhogDay'] or 0}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Air Conditioners on Groundhog Day?</h2>
            <table>
                <tr>
                    <th>Year</th>
                    <th>Total AC Units Sold (Year)</th>
                    <th>Avg Units / Day (Year ÷ 365)</th>
                    <th>Units Sold on Feb 2</th>
                </tr>
                {tr_rows or "<tr><td colspan='4'>(no AC sales in data)</td></tr>"}
            </table>
        </div>
        """
        return render_template_string(page_wrapper("Report 5", body))
