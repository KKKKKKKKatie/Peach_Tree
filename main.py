from flask import Flask
from config import SECRET_KEY
from db import get_db
from routes.main_routes import register_main_routes
from routes.population_routes import register_population_routes
from routes.holiday_routes import register_holiday_routes
from routes.report1_routes import register_report1_routes
from routes.report2_routes import register_report2_routes
from routes.report3_routes import register_report3_routes
from routes.report4_routes import register_report4_routes
from routes.report5_routes import register_report5_routes
from routes.report6_routes import register_report6_routes
from routes.report7_routes import register_report7_routes
from routes.report8_routes import register_report8_routes

app = Flask(__name__)
app.secret_key = SECRET_KEY

# register routes from modules
register_main_routes(app)
register_population_routes(app)
register_holiday_routes(app)
register_report1_routes(app)
register_report2_routes(app)
register_report3_routes(app)
register_report4_routes(app)
register_report5_routes(app)
register_report6_routes(app)
register_report7_routes(app)
register_report8_routes(app)


if __name__ == "__main__":
    # Run the Flask dev server locally
    app.run(debug=True)
