"""
Report 1 – Manufacturer’s Product Report
- For each manufacturer, show: manufacturer id, name, total number of products, average retail price, min/max retail price, and price range.
- Sort by average price (descending), show top 100.
- Drill-down: For each manufacturer, show their products with product id, name, categories (concatenated), and price, sorted by price (descending) and product id (ascending).
"""

from flask import render_template_string, url_for
from config import page_wrapper
from db import query_all, query_one

def register_report1_routes(app):
    @app.route("/report1")
    def report1():
        rows = query_all(
            """
            SELECT  
                m.ID AS ManufacturerID,
                m.Name AS ManufacturerName,
                COUNT(p.PID) AS NumProductsByManu,
                AVG(p.RetailPrice) AS AvgRetailPrice,
                MIN(p.RetailPrice) AS MinRetailPrice,
                MAX(p.RetailPrice) AS MaxRetailPrice,
                (MAX(p.RetailPrice) - MIN(p.RetailPrice)) AS RetailPriceRange
            FROM Manufacturer AS m
            JOIN Product AS p ON m.ID = p.ManufacturerID
            GROUP BY m.ID, m.Name
            ORDER BY AvgRetailPrice DESC
            LIMIT 100;
            """
        )

        table_rows = ""
        for idx, r in enumerate(rows, start=1):
            link = url_for("report1_detail", manufacturer_id=r["ManufacturerID"])
            table_rows += f"""
            <tr>
                <td>#{idx}</td>
                <td><a href="{link}">{r['ManufacturerID']}</a></td>
                <td>{r['ManufacturerName']}</td>
                <td>{r['NumProductsByManu']}</td>
                <td>{float(r['AvgRetailPrice']):.2f}</td>
                <td>{float(r['MinRetailPrice']):.2f}</td>
                <td>{float(r['MaxRetailPrice']):.2f}</td>
                <td>{float(r['RetailPriceRange']):.2f}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Manufacturer’s Product Report</h2>
            <table>
                <tr>
                    <th>#</th>
                    <th>Manufacturer ID</th>
                    <th>Name</th>
                    <th>Products</th>
                    <th>Avg Retail Price</th>
                    <th>Min Price</th>
                    <th>Max Price</th>
                    <th>Price Range</th>
                </tr>
                {table_rows or "<tr><td colspan='8'>(no data)</td></tr>"}
            </table>
        </div>
        """
        return render_template_string(page_wrapper("Report 1", body))

    @app.route("/report1/<manufacturer_id>")
    def report1_detail(manufacturer_id):
        manu_info = query_one(
            """
            SELECT ID, Name, MaxDiscount
            FROM Manufacturer
            WHERE ID = %s;
            """,
            (manufacturer_id,),
        )

        manu_summary = query_one(
            """
            SELECT  
                COUNT(p.PID) AS NumProductsByManu,
                AVG(p.RetailPrice) AS AvgRetailPrice,
                MIN(p.RetailPrice) AS MinRetailPrice,
                MAX(p.RetailPrice) AS MaxRetailPrice
            FROM Manufacturer m
            JOIN Product p ON m.ID = p.ManufacturerID
            WHERE m.ID = %s
            GROUP BY m.ID;
            """,
            (manufacturer_id,),
        )

        products = query_all(
            """
            SELECT  
                p.PID,
                p.Name AS ProductName,
                GROUP_CONCAT(DISTINCT pc.CategoryName
                              ORDER BY pc.CategoryName
                              SEPARATOR '/') AS Categories,
                p.RetailPrice
            FROM Product AS p
            JOIN ProductCategory AS pc ON p.PID = pc.PID
            WHERE p.ManufacturerID = %s
            GROUP BY p.PID, p.Name, p.RetailPrice
            ORDER BY p.RetailPrice DESC, p.PID ASC;
            """,
            (manufacturer_id,),
        )

        products_rows = ""
        for p in products:
            products_rows += f"""
            <tr>
                <td>{p['PID']}</td>
                <td>{p['ProductName']}</td>
                <td>{p['Categories'] or ''}</td>
                <td>{float(p['RetailPrice']):.2f}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Manufacturer Detail</h2>
            <a class="btn" href="{url_for('report1')}">Back</a>
            <p><strong>ID:</strong> {manu_info['ID']}</p>
            <p><strong>Manufacturer Name:</strong> {manu_info['Name']}</p>
            <p><strong>Max Discount:</strong> {
                (str(int(manu_info['MaxDiscount'] * 100)) + '%') 
                if manu_info['MaxDiscount'] is not None 
                else 'N/A'
            }</p>

            <h3>Summary</h3>
            <ul>
                <li>#Products: {manu_summary['NumProductsByManu']}</li>
                <li>Avg Retail Price: {float(manu_summary['AvgRetailPrice']):.2f}</li>
                <li>Min Retail Price: {float(manu_summary['MinRetailPrice']):.2f}</li>
                <li>Max Retail Price: {float(manu_summary['MaxRetailPrice']):.2f}</li>
            </ul>
        </div>

        <div class="box">
            <h3>Products</h3>
            <table>
                <tr><th>PID</th><th>Name</th><th>Categories</th><th>Retail Price</th></tr>
                {products_rows or "<tr><td colspan='4'>(none)</td></tr>"}
            </table>
            
        </div>
        """
        return render_template_string(page_wrapper("Report 1 Drilldown", body))
