from flask import render_template_string, request, url_for
from config import page_wrapper
from db import query_one, query_all


# =====================
# MAIN MENU / DASHBOARD
# =====================

def register_main_routes(app):
    @app.route("/")
    def main_menu():
        # Counts on dashboard.
        store_count = query_one("SELECT COUNT(StoreNumber) AS CountStoreNumber FROM Store;")["CountStoreNumber"]
        manu_count = query_one("SELECT COUNT(ID) AS CountManufacturerID FROM Manufacturer;")["CountManufacturerID"]
        prod_count = query_one("SELECT COUNT(PID) AS CountProductID FROM Product;")["CountProductID"]
        memb_count = query_one("SELECT COUNT(MemberID) AS CountMemberID FROM Membership;")["CountMemberID"]

        body = f"""
        <div class="box">
            <p><strong>Count of Stores:</strong> {store_count}</p>
            <p><strong>Count of Manufacturers:</strong> {manu_count}</p>
            <p><strong>Count of Products:</strong> {prod_count}</p>
            <p><strong>Memberships sold:</strong> {memb_count}</p>
        </div>

        <div class="box">
            <h2>Reports & Admin</h2>
            <ul>
                <li><a href="{url_for('report1')}">Report 1 – Manufacturer’s Product Report</a></li>
                <li><a href="{url_for('report2')}">Report 2 – Category Report</a></li>
                <li><a href="{url_for('report3')}">Report 3 – Actual versus Predicted Revenue for Speaker units</a></li>
                <li><a href="{url_for('report4')}">Report 4 – Store Revenue by Year by State</a></li>
                <li><a href="{url_for('report5')}">Report 5 – Air Conditioners on Groundhog Day?</a></li>
                <li><a href="{url_for('report6')}">Report 6 – State with Highest Volume for each Category</a></li>
                <li><a href="{url_for('report7')}">Report 7 – Revenue by Population</a></li>
                <li><a href="{url_for('report8')}">Report 8 – Membership Trends</a></li>
            </ul>

            <ul>
                <li><a href="{url_for('holiday_list')}">Holiday List / Add Holiday</a></li>
                <li><a href="{url_for('population_form')}">Update City Population</a></li>
            </ul>
        </div>
        """
        return render_template_string(page_wrapper("Main Menu", body))
