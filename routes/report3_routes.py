"""
Report 3 – Actual vs Predicted Revenue for Speaker Units
- For each product in the Speaker category, show: product id, name, retail price, total units sold, units sold at discount, units sold at retail, actual revenue, predicted revenue (if never discounted, 75% volume on sale days), and the difference.
- Only show products with revenue difference > $5000 (positive or negative), sorted by difference (descending).
"""

from flask import render_template_string
from config import page_wrapper
from db import query_all

def register_report3_routes(app):
    @app.route("/report3")
    def report3():
        rows = query_all(
            """
            SELECT 
                p.PID, 
                p.Name AS ProductName, 
                p.RetailPrice, 
                SUM(ds.Quantity) AS TotalUnitsSold, 
                SUM(CASE WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity ELSE 0 END) AS UnitsSoldAtDiscount, 
                SUM(CASE WHEN pr.SalePrice IS NULL THEN ds.Quantity ELSE 0 END) AS UnitsSoldAtRetail, 
                SUM(ds.Quantity * COALESCE(pr.SalePrice, p.RetailPrice)) AS ActualRevenue, 
                SUM(
                    CASE 
                        WHEN pr.SalePrice IS NOT NULL THEN 0.75 * ds.Quantity * p.RetailPrice 
                        ELSE ds.Quantity * p.RetailPrice 
                    END
                ) AS PredictedRevenue, 
                SUM(
                    ds.Quantity * COALESCE(pr.SalePrice, p.RetailPrice)
                    -
                    CASE 
                        WHEN pr.SalePrice IS NOT NULL THEN 0.75 * ds.Quantity * p.RetailPrice 
                        ELSE ds.Quantity * p.RetailPrice 
                    END
                ) AS RevenueDifference 
            FROM Product p 
            JOIN ProductCategory pc ON p.PID = pc.PID 
            JOIN Category c ON pc.CategoryName = c.Name 
            LEFT JOIN DailySales ds ON p.PID = ds.ProductPID 
            LEFT JOIN Promotion pr ON ds.ProductPID = pr.ProductPID 
                     AND ds.CalendarDate = pr.CalendarDate 
            WHERE c.Name = 'Speaker' 
            GROUP BY p.PID, p.Name, p.RetailPrice 
            HAVING ABS(RevenueDifference) > 5000 
            ORDER BY RevenueDifference DESC;
            """
        )

        trs = ""
        for r in rows:
            trs += f"""
            <tr>
                <td>{r['PID']}</td>
                <td>{r['ProductName']}</td>
                <td>{float(r['RetailPrice']):.2f}</td>
                <td>{r['TotalUnitsSold'] or 0}</td>
                <td>{r['UnitsSoldAtDiscount'] or 0}</td>
                <td>{r['UnitsSoldAtRetail'] or 0}</td>
                <td>{float(r['ActualRevenue'] or 0):.2f}</td>
                <td>{float(r['PredictedRevenue'] or 0):.2f}</td>
                <td>{float(r['RevenueDifference'] or 0):.2f}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Actual versus Predicted Revenue for Speaker units</h2>
            <table>
                <tr>
                    <th>PID</th>
                    <th>Name</th>
                    <th>Retail Price</th>
                    <th>Total Units Sold</th>
                    <th>Units Sold @ Discount</th>
                    <th>Units Sold @ Retail</th>
                    <th>Actual Revenue</th>
                    <th>Predicted Revenue</th>
                    <th>Revenue Difference</th>
                </tr>
                {trs or "<tr><td colspan='9'>(no qualifying rows)</td></tr>"}
            </table>
            <div style="margin-top:10px; padding:8px 12px; background:#f8f9fa; border-left:4px solid #219ebc; border-radius:6px;">
                <strong>Notes:</strong>
                <ul style="margin:6px 0 0 18px; line-height:1.5;">
                    <li>Revenue Difference = Actual Revenue - Predicted Revenue</li>
                    <li>Predicted Revenue: If never discounted, 75% volume on sale days, all at retail price</li>
                    <li>Only products with |Revenue Difference| &gt; $5000 are shown</li>
                    <li>If no rows appear, either no 'Speaker' products or no qualifying revenue difference in your data</li>
                </ul>
            </div>
        </div>
        """
        return render_template_string(page_wrapper("Report 3", body))
