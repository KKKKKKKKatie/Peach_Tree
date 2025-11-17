"""
Report 8 – Membership Trends per Year
- For each year, show: year, total memberships sold, sorted by year (descending).
- Click totals to drill into top/bottom 25 cities for that year.
- From city, drill into stores (if multi-store city), sorted by total memberships sold.

"""


from flask import render_template_string, url_for, request
from config import page_wrapper
from db import query_all

def register_report8_routes(app):
    @app.route("/report8")
    def report8():
        rows = query_all("""
            SELECT
                YEAR(SignupDate) AS Year,
                COUNT(*) AS TotalYearSignup
            FROM Membership
            GROUP BY Year
            ORDER BY Year DESC;
        """)

        trs = ""
        for r in rows:
            detail_link = url_for("report8_year_detail", year=int(r["Year"]))
            trs += f"""
            <tr>
                <td>{r['Year']}</td>
                <td><a href="{detail_link}">{r['TotalYearSignup']}</a></td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Membership Trends per Year</h2>
            <table>
                <tr>
                    <th>Year</th>
                    <th>Total Membership Sold</th>
                </tr>
                {trs or "<tr><td colspan='2'>(no memberships yet)</td></tr>"}
            </table>
            <p>Click totals to drill into top/bottom 25 cities for that year, then (if multi-store) down to store level.</p>
        </div>
        """
        return render_template_string(page_wrapper("Report 8", body))

    #(Top/Bottom 25）
    @app.route("/report8/cities/<int:year>")
    def report8_year_detail(year: int):
        # Top 25
        top_rows = query_all(f"""
            SELECT
                s.CityName AS City,
                s.State AS State,
                COUNT(*) AS TotalCitySignups,
                (
                  SELECT COUNT(*) FROM Store s2
                  WHERE s2.CityName = s.CityName AND s2.State = s.State
                ) AS StoreCounts
            FROM Membership m
            JOIN Store s ON m.SignupStoreNumber = s.StoreNumber
            WHERE YEAR(m.SignupDate) = {year}
            GROUP BY s.CityName, s.State
            ORDER BY TotalCitySignups DESC, s.CityName ASC
            LIMIT 25;
        """)

        # Bottom 25
        bottom_rows = query_all(f"""
            SELECT
                s.CityName AS City,
                s.State AS State,
                COUNT(*) AS TotalCitySignups,
                (
                  SELECT COUNT(*) FROM Store s2
                  WHERE s2.CityName = s.CityName AND s2.State = s.State
                ) AS StoreCounts
            FROM Membership m
            JOIN Store s ON m.SignupStoreNumber = s.StoreNumber
            WHERE YEAR(m.SignupDate) = {year}
            GROUP BY s.CityName, s.State
            ORDER BY TotalCitySignups ASC, s.CityName ASC
            LIMIT 25;
        """)

        def render_city_rows(rows):
            trs = ""
            for r in rows:
                total = int(r["TotalCitySignups"])
                store_cnt = int(r["StoreCounts"] or 1)

        
                # decide a CSS class to apply to the entire total cell
                cell_class = ""
                if total >= 250:
                    cell_class = "green-cell"
                elif total <= 30:
                    cell_class = "red-cell"

                if store_cnt > 1:
                    store_link = url_for(
                        "report8_store_detail",
                        year=year, city=r["City"], state=r["State"]
                    )
                    total_html = f"<a href='{store_link}'>{total}</a>"
                else:
                    total_html = f"{total}"

                trs += f"""
                <tr>
                    <td>{r['City']}</td>
                    <td>{r['State']}</td>
                    <td class=\"{cell_class}\">{total_html}</td>
                </tr>
                """
            return trs or "<tr><td colspan='3'>(no cities)</td></tr>"

        body = f"""
        <div class="box">
            <h2>Year {year} – Membership Trends per City</h2>
            <p><a href="{url_for('report8')}">⬅ Back to Years</a></p>

            <h3>Top 25 Cities</h3>
            <table>
                <tr>
                    <th>City</th><th>State</th><th>Total Membership Sold</th>
                </tr>
                {render_city_rows(top_rows)}
            </table>

            <h3>Bottom 25 Cities</h3>
            <table>
                <tr>
                    <th>City</th><th>State</th><th>Total Membership Sold</th>
                </tr>
                {render_city_rows(bottom_rows)}
            </table>
            <style>
                .green-cell {{ background:#d1e7dd; color:#0f5132; padding:6px; }}
                .red-cell   {{ background:#f8d7da; color:#842029; padding:6px; }}
                .muted {{ color:#8892a6; }}
            </style>
        </div>
        """
        return render_template_string(page_wrapper(f"Report 8 – {year} Cities", body))

    # City -> Store
    @app.route("/report8/stores")
    def report8_store_detail():
        year = int(request.args.get("year", 0))
        city = request.args.get("city")
        state = request.args.get("state")
        if not (year and city and state):
            return render_template_string(page_wrapper(
                "Report 8 – Stores",
                "<div class='box'><p>Missing parameters: year, city, state.</p></div>"
            ))

        rows = query_all(f"""
            SELECT
                s.StoreNumber,
                s.StreetAddress,
                s.ZipCode,
                s.CityName,
                s.State,
                COUNT(m.SignupStoreNumber) AS TotalStoreSignups
            FROM Store s
            LEFT JOIN Membership m
                ON m.SignupStoreNumber = s.StoreNumber
                AND YEAR(m.SignupDate) = {year}        
            WHERE s.CityName = '{city}'
                AND s.State = '{state}'
            GROUP BY s.StoreNumber, s.StreetAddress, s.ZipCode, s.CityName, s.State
            ORDER BY TotalStoreSignups DESC, CAST(s.StoreNumber AS UNSIGNED) ASC;
        """)

        trs = ""
        for r in rows:
            trs += f"""
            <tr>
                <td>{r['StoreNumber']}</td>
                <td>{r['StreetAddress']}</td>
                <td>{r['ZipCode']}</td>
                <td>{r['CityName']}</td>
                <td>{r['State']}</td>
                <td>{r['TotalStoreSignups']}</td>
            </tr>
            """

        body = f"""
        <div class="box">
            <h2>Year {year} – Membership Trend per Stores in {city}, {state}</h2>
            <p><a href="{url_for('report8_year_detail', year=year)}">⬅ Back to Cities</a></p>
            <table>
                <tr>
                    <th>Store #</th><th>Street Address</th><th>Zip</th><th>City</th><th>State</th><th>Total Membership Sold</th>
                </tr>
                {trs or "<tr><td colspan='6'>(no stores)</td></tr>"}
            </table>
        </div>
        """
        return render_template_string(page_wrapper(f"Report 8 – {year} Stores", body))
