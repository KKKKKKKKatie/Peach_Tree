"""
Report 7 – Revenue by Population
- For each year, show: year, average revenue for cities in each population bucket (Small, Medium, Large, Extra Large).
- Sort by year (ascending).
"""

from flask import render_template_string
from config import page_wrapper
from db import query_all

def register_report7_routes(app):
    @app.route("/report7")
    def report7():
        rows = query_all(
            """
            SELECT  
                cy.Year,
                AVG(CASE WHEN cy.Population < 3700000
                         THEN cy.CityRevenue ELSE NULL END) AS AvgRevenueSmall, 
                AVG(CASE WHEN cy.Population >= 3700000
                          AND cy.Population < 6700000
                         THEN cy.CityRevenue  ELSE NULL END) AS AvgRevenueMedium, 
                AVG(CASE WHEN cy.Population >= 6700000
                          AND cy.Population < 9000000
                         THEN cy.CityRevenue  ELSE NULL END) AS AvgRevenueLarge, 
                AVG(CASE WHEN cy.Population >= 9000000
                         THEN cy.CityRevenue  ELSE NULL END) AS AvgRevenueExtraLarge 
            FROM (
                SELECT
                    YEAR(sr.CalendarDate) AS Year,
                    s.CityName,
                    s.State,
                    ci.Population,
                    SUM(sr.revenue) AS CityRevenue
                FROM (
                    SELECT
                        ds.StoreNumber,
                        ds.CalendarDate,
                        SUM(
                            CASE
                                WHEN pr.SalePrice IS NOT NULL
                                    THEN ds.Quantity * pr.SalePrice
                                ELSE ds.Quantity * p.RetailPrice
                            END
                        ) AS revenue
                    FROM DailySales ds 
                    JOIN Product p ON ds.ProductPID = p.PID 
                    LEFT JOIN Promotion pr
                        ON ds.ProductPID = pr.ProductPID
                        AND ds.CalendarDate = pr.CalendarDate 
                    GROUP BY ds.StoreNumber, ds.CalendarDate
                ) AS sr 
                JOIN Store s ON sr.StoreNumber = s.StoreNumber 
                JOIN City ci ON s.CityName = ci.Name AND s.State = ci.State 
                GROUP BY YEAR(sr.CalendarDate), s.CityName, s.State, ci.Population
            ) AS cy
            GROUP BY cy.Year 
            ORDER BY cy.Year ASC;
            """
        )

        trs = ""
        for r in rows:
            trs += f"""
            <tr>
                <td>{r['Year']}</td>
                <td>{float(r['AvgRevenueSmall'] or 0):.2f}</td>
                <td>{float(r['AvgRevenueMedium'] or 0):.2f}</td>
                <td>{float(r['AvgRevenueLarge'] or 0):.2f}</td>
                <td>{float(r['AvgRevenueExtraLarge'] or 0):.2f}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Revenue by Population</h2>
            <table>
                <tr>
                    <th>Year</th>
                    <th>Avg Revenue (Small)</th>
                    <th>Avg Revenue (Medium)</th>
                    <th>Avg Revenue (Large)</th>
                    <th>Avg Revenue (Extra Large)</th>
                </tr>
                {trs or "<tr><td colspan='5'>(no data)</td></tr>"}
            </table>

            <div style="margin-top:10px; padding:8px 12px; background:#f8f9fa; border-left:4px solid #219ebc; border-radius:6px;">
            <strong>Population buckets definitions:</strong>
                <ul style="margin:6px 0 0 18px; line-height:1.5;">
                    <li>Small: population < 3.7 M</li>
                    <li>Medium: 3.7 M ≤ population < 6.7 M</li>
                    <li>Large: 6.7 M ≤ population < 9.0 M</li>
                    <li>Extra Large: population ≥ 9.0 M</li>
                </ul>
            </div>
        </div>
        """
        return render_template_string(page_wrapper("Report 7", body))
