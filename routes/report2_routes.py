"""
Report 2 – Category Report
- For each category, show: category name, number of products, number of unique manufacturers, average retail price, and total revenue (actual selling price).
- Sort by category name (ascending).
"""

from flask import render_template_string
from config import page_wrapper
from db import query_all

def register_report2_routes(app):
    @app.route("/report2")
    def report2():
        rows = query_all(
            """
            SELECT 
                c.Name AS CategoryName, 
                COUNT(DISTINCT pc.PID) AS ProductCount, 
                COUNT(DISTINCT p.ManufacturerID) AS ManufacturerCount, 
                AVG(p.RetailPrice) AS AvgRetailPrice, 
                SUM(
                    CASE
                        WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice
                        ELSE ds.Quantity * p.RetailPrice
                    END
                ) AS TotalRevenue 
            FROM Category c 
            JOIN ProductCategory pc ON c.Name = pc.CategoryName 
            JOIN Product p ON pc.PID = p.PID 
            LEFT JOIN DailySales ds ON p.PID = ds.ProductPID 
            LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID 
                     AND ds.CalendarDate = pr.CalendarDate 
            GROUP BY c.Name 
            ORDER BY c.Name ASC;
            """
        )

        trs = ""
        for r in rows:
            total_rev = r["TotalRevenue"] if r["TotalRevenue"] is not None else 0
            trs += f"""
            <tr>
                <td>{r['CategoryName']}</td>
                <td>{r['ProductCount']}</td>
                <td>{r['ManufacturerCount']}</td>
                <td>{float(r['AvgRetailPrice']):.2f}</td>
                <td>{float(total_rev):.2f}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Category Report</h2>
            <table>
                <tr>
                    <th>Category</th>
                    <th>#Products</th>
                    <th>#Manufacturers</th>
                    <th>Avg Retail Price</th>
                    <th>Total Revenue</th>
                </tr>
                {trs or "<tr><td colspan='5'>(no data)</td></tr>"}
            </table>
        </div>
        """
        return render_template_string(page_wrapper("Report 2", body))
