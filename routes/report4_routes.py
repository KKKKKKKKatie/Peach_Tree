"""
Report 4 – Store Revenue by Year by State
- For a selected state, show each store’s number, address, zip code, city, sales year, total revenue, revenue at retail price, and revenue at discounted price.
- Sort by year (descending), then by revenue (descending).
- Add year subtotals for TotalRevenue and a final state subtotal (all years).
"""

from flask import render_template_string, request
from config import page_wrapper
from db import query_all

def register_report4_routes(app):
    @app.route("/report4")
    def report4():
        selected_state = request.args.get("state", "").strip()
        states = query_all("SELECT DISTINCT State FROM Store ORDER BY State;")
        state_options = "".join(
            [
                f"<option value='{s['State']}' "
                + ("selected" if s["State"] == selected_state else "")
                + f">{s['State']}</option>"
                for s in states
            ]
        )

        results_html = ""
        if selected_state:
            rows = query_all(
                """
                SELECT  
                   s.State, 
                   s.StoreNumber, 
                   s.StreetAddress, 
                   s.Zipcode, 
                   s.CityName, 
                   YEAR(ds.CalendarDate) AS SalesYear, 
                   SUM(
                        CASE  
                            WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice 
                            ELSE ds.Quantity * p.RetailPrice 
                        END
                   ) AS TotalRevenue, 
                   SUM(CASE WHEN pr.SalePrice IS NULL THEN ds.Quantity * p.RetailPrice ELSE 0 END)
                        AS RevenueAtRetail, 
                   SUM(CASE WHEN pr.SalePrice IS NOT NULL THEN ds.Quantity * pr.SalePrice ELSE 0 END)
                        AS RevenueAtDiscount 
                FROM Store s
                JOIN DailySales ds ON s.StoreNumber = ds.StoreNumber 
                JOIN Product p ON ds.ProductPID = p.PID 
                LEFT JOIN Promotion pr 
                    ON ds.ProductPID = pr.ProductPID 
                   AND ds.CalendarDate = pr.CalendarDate 
                WHERE s.State = %s 
                GROUP BY s.State, s.StoreNumber, s.StreetAddress, s.Zipcode, s.CityName, SalesYear 
                ORDER BY SalesYear DESC, TotalRevenue DESC;
                """,
                (selected_state,),
            )

            # --- compute year subtotals and state subtotal (TotalRevenue only) ---
            from collections import defaultdict
            year_totals = defaultdict(float)
            state_total = 0.0
            for r in rows:
                tr = float(r["TotalRevenue"] or 0)
                year_totals[r["SalesYear"]] += tr
                state_total += tr

            # --- build table rows with per-store rows and year subtotal breaks ---
            tr_rows = ""
            current_year = None
            for idx, r in enumerate(rows):
                y = r["SalesYear"]

                # if we're starting a new year block, close out the previous one with a subtotal
                if current_year is not None and y != current_year:
                    yt = year_totals[current_year]
                    tr_rows += f"""
                    <tr class="subtotal">
                        <td>{current_year}</td>
                        <td colspan="4"><em>Year subtotal</em></td>
                        <td><strong>{yt:.2f}</strong></td>
                        <td></td>
                        <td></td>
                    </tr>
                    """
                current_year = y

                tr_rows += f"""
                <tr>
                    <td>{r['SalesYear']}</td>
                    <td>{r['StoreNumber']}</td>
                    <td>{r['StreetAddress']}</td>
                    <td>{r['Zipcode']}</td>
                    <td>{r['CityName']}</td>
                    <td>{float(r['TotalRevenue'] or 0):.2f}</td>
                    <td>{float(r['RevenueAtRetail'] or 0):.2f}</td>
                    <td>{float(r['RevenueAtDiscount'] or 0):.2f}</td>
                </tr>
                """

                # after the last row, append the subtotal for its year
                if idx == len(rows) - 1 and current_year is not None:
                    yt = year_totals[current_year]
                    tr_rows += f"""
                    <tr class="subtotal">
                        <td>{current_year}</td>
                        <td colspan="4"><em>Year subtotal</em></td>
                        <td><strong>{yt:.2f}</strong></td>
                        <td></td>
                        <td></td>
                    </tr>
                    """

            # style + table with final state subtotal (all years)
            results_html = f"""
            <style>
                .subtotal {{ background:#fff6cc; font-weight:600; }}
            </style>
            <h3>Results for state: {selected_state}</h3>
            <table>
                <tr>
                    <th>Year</th>
                    <th>Store #</th>
                    <th>Address</th>
                    <th>Zip</th>
                    <th>City</th>
                    <th>Total Revenue</th>
                    <th>Revenue @ Retail</th>
                    <th>Revenue @ Discount</th>
                </tr>
                {tr_rows or "<tr><td colspan='8'>(no sales)</td></tr>"}
                <tfoot>
                    <tr class="subtotal">
                        <td colspan="5"><strong>State subtotal (all years)</strong></td>
                        <td><strong>{state_total:.2f}</strong></td>
                        <td></td>
                        <td></td>
                    </tr>
                </tfoot>
            </table>
            """

        body = f"""
        <div class="box">
            <h2>Store Revenue with Selected State</h2>
            <form method="GET" class="inline-form">
                <label>Select State:
                    <select name="state" required>
                        <option value="">-- choose --</option>
                        {state_options}
                    </select>
                </label>
                <button class="btn" type="submit">Run Report</button>
            </form>
        </div>
        <div class="box">
            {results_html}
        </div>
        """
        return render_template_string(page_wrapper("Report 4", body))
