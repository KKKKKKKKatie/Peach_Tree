import pandas as pd
import mysql.connector as connector
from config import DB_CONFIG

state_map = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA',
    'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE', 'Florida': 'FL', 'Georgia': 'GA',  
    'Hawaii': 'HI', 'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA',
    'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
    'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS', 'Missouri': 'MO',
    'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV', 'New Hampshire': 'NH',  'New Jersey': 'NJ',
    'New Mexico': 'NM',  'New York': 'NY',  'North Carolina': 'NC',  'North Dakota': 'ND',
    'Ohio': 'OH',  'Oklahoma': 'OK',  'Oregon': 'OR',  'Pennsylvania': 'PA',  'Rhode Island': 'RI',
    'South Carolina': 'SC',  'South Dakota': 'SD',  'Tennessee': 'TN',  'Texas': 'TX',
    'Utah': 'UT',  'Vermont': 'VT',  'Virginia': 'VA',  'Washington': 'WA',
    'West Virginia': 'WV',  'Wisconsin': 'WI',  'Wyoming': 'WY', 'District of Columbia': 'DC'
}


def df_to_insert_sql(df, table_name):

    cols = df.columns.tolist()
    sql = f"INSERT INTO {table_name} ({', '.join(cols)})\nVALUES\n"
    values = []
    for _, row in df.iterrows():
        row_str = []
        for v in row:
            if pd.isnull(v):
                row_str.append("NULL")
            elif isinstance(v, str):
                row_str.append(f"'{v.replace('\'', '\\\'')}'")
            elif isinstance(v, pd.Timestamp):
                row_str.append(f"'{v.strftime('%Y-%m-%d')}'")
            else:
                row_str.append(str(v))
        values.append(f"({', '.join(row_str)})")
    sql += ",\n".join(values) + ";"
    return sql


def convert_demo_data(split=False):

    # Load demo data from TSV files
    demo_holidays = pd.read_csv("demo_data/holidays.tsv", sep="\t")
    demo_manufacuturers = pd.read_csv("demo_data/manufacturers.tsv", sep="\t")
    demo_memberships = pd.read_csv("demo_data/memberships.tsv", sep="\t")
    demo_products = pd.read_csv("demo_data/products.tsv", sep="\t")
    demo_promotions = pd.read_csv("demo_data/promotions.tsv", sep="\t")
    demo_sales = pd.read_csv("demo_data/sales.tsv", sep="\t")
    demo_stores = pd.read_csv("demo_data/stores.tsv", sep="\t")

    # Convert full state to state abbreviation
    demo_stores['city_state'] = demo_stores['city_state'].map(state_map)

    # Convert to desired table schema
    City = demo_stores[['city_name', 'city_state', 'city_population']].drop_duplicates().reset_index(drop=True)
    City = City.rename(columns={'city_name': 'Name', 'city_state': 'State', 'city_population': 'Population'})

    Store = demo_stores[['store_number', 'phone', 'street_address', 'city_name', 'city_state', 'zip_code']].reset_index(drop=True)
    Store = Store.rename(columns={
        'store_number': 'StoreNumber', 'phone': 'PhoneNumber', 'street_address': 'StreetAddress', 
        'city_name': 'CityName', 'city_state': 'State', 'zip_code': 'Zipcode'
        })
    
    Date = pd.date_range(
        start=min(demo_holidays['date'].min(), demo_sales['date'].min(), demo_promotions['date'].min()), 
        end=max(demo_holidays['date'].max(), demo_sales['date'].max(), demo_promotions['date'].max())
        ).to_frame(index=False, name='CalendarDate')
    
    MembershipType = demo_memberships[['membership_type']].drop_duplicates().reset_index(drop=True)
    MembershipType = MembershipType.rename(columns={'membership_type': 'Type'})

    Membership = demo_memberships[['membership_id', 'membership_type', 'store_number', 'date']].reset_index(drop=True)
    Membership = Membership.rename(columns={
        'membership_id': 'MemberID', 'membership_type': 'Type', 'store_number': 'SignupStoreNumber', 'date': 'SignupDate'
    })
    
    Holiday = demo_holidays[['date', 'holiday_name']].reset_index(drop=True)
    Holiday = Holiday.rename(columns={'date': 'CalendarDate', 'holiday_name': 'Name'})

    Manufacturer = demo_manufacuturers[['manufacturer_id', 'manufacturer_name', 'manufacturer_max_discount']].reset_index(drop=True)
    Manufacturer = Manufacturer.rename(columns={
        'manufacturer_id': 'ID', 'manufacturer_name': 'Name', 'manufacturer_max_discount': 'MaxDiscount'
    })
    
    Product = demo_products[['product_id', 'product_name', 'retail_price', 'manufacturer_id']].drop_duplicates().reset_index(drop=True)
    Product = Product.rename(columns={
        'product_id': 'PID', 'product_name': 'Name', 'retail_price': 'RetailPrice', 'manufacturer_id': 'ManufacturerID'
    })

    Category = demo_products[['category_name']].drop_duplicates().reset_index(drop=True)
    Category = Category.rename(columns={'category_name': 'Name'})

    ProductCategory = demo_products[['product_id', 'category_name']].reset_index(drop=True)
    ProductCategory = ProductCategory.rename(columns={'product_id': 'PID', 'category_name': 'CategoryName'})

    Promotion = demo_promotions[['date', 'product_id', 'discount_percent']].merge(Product[['PID', 'RetailPrice']], left_on='product_id', right_on='PID')
    Promotion['sale_price'] = Promotion['RetailPrice'] * (1 - Promotion['discount_percent'] / 100)
    Promotion = Promotion[['date', 'product_id', 'sale_price']].reset_index(drop=True)
    Promotion = Promotion.rename(columns={'date': 'CalendarDate', 'product_id': 'ProductPID', 'sale_price': 'SalePrice'})

    DailySales = demo_sales[['store_number', 'product_id', 'date', 'quantity']].reset_index(drop=True)
    DailySales = DailySales.rename(columns={
        'store_number': 'StoreNumber', 'product_id': 'ProductPID', 'date': 'CalendarDate', 'quantity': 'Quantity'
    })



    # City
    City['Name'] = City['Name'].astype(str)
    City['State'] = City['State'].astype(str)
    City['Population'] = City['Population'].astype(int)

    # Store
    Store['StoreNumber'] = Store['StoreNumber'].astype(str)
    Store['PhoneNumber'] = Store['PhoneNumber'].astype(str)
    Store['StreetAddress'] = Store['StreetAddress'].astype(str)
    Store['CityName'] = Store['CityName'].astype(str)
    Store['State'] = Store['State'].astype(str)
    Store['Zipcode'] = Store['Zipcode'].astype(str)

    # Date
    Date['CalendarDate'] = pd.to_datetime(Date['CalendarDate'])

    # MembershipType
    MembershipType['Type'] = MembershipType['Type'].astype(str)

    # Membership
    Membership['MemberID'] = Membership['MemberID'].astype(str)
    Membership['Type'] = Membership['Type'].astype(str)
    Membership['SignupStoreNumber'] = Membership['SignupStoreNumber'].astype(str)
    Membership['SignupDate'] = pd.to_datetime(Membership['SignupDate'])

    # Holiday
    Holiday['CalendarDate'] = pd.to_datetime(Holiday['CalendarDate'])
    Holiday['Name'] = Holiday['Name'].astype(str)

    # Manufacturer
    Manufacturer['ID'] = Manufacturer['ID'].astype(str)
    Manufacturer['Name'] = Manufacturer['Name'].astype(str)
    Manufacturer['MaxDiscount'] = Manufacturer['MaxDiscount'].astype(float)

    # Product
    Product['PID'] = Product['PID'].astype(str)
    Product['Name'] = Product['Name'].astype(str)
    Product['RetailPrice'] = Product['RetailPrice'].astype(float)
    Product['ManufacturerID'] = Product['ManufacturerID'].astype(str)

    # Category
    Category['Name'] = Category['Name'].astype(str)

    # ProductCategory
    ProductCategory['PID'] = ProductCategory['PID'].astype(str)
    ProductCategory['CategoryName'] = ProductCategory['CategoryName'].astype(str)

    # Promotion
    Promotion['CalendarDate'] = pd.to_datetime(Promotion['CalendarDate'])
    Promotion['ProductPID'] = Promotion['ProductPID'].astype(str)
    Promotion['SalePrice'] = Promotion['SalePrice'].astype(float)

    # DailySales
    DailySales['StoreNumber'] = DailySales['StoreNumber'].astype(str)
    DailySales['ProductPID'] = DailySales['ProductPID'].astype(str)
    DailySales['CalendarDate'] = pd.to_datetime(DailySales['CalendarDate'])
    DailySales['Quantity'] = DailySales['Quantity'].astype(int)

    demo_sql_statements = {
        "City": df_to_insert_sql(City, "City"),
        "Store": df_to_insert_sql(Store, "Store"),
        "Date": df_to_insert_sql(Date, "Date"),
        "MembershipType": df_to_insert_sql(MembershipType, "MembershipType"),
        "Membership": df_to_insert_sql(Membership, "Membership"),
        "Holiday": df_to_insert_sql(Holiday, "Holiday"),
        "Manufacturer": df_to_insert_sql(Manufacturer, "Manufacturer"),
        "Product": df_to_insert_sql(Product, "Product"),
        "Category": df_to_insert_sql(Category, "Category"),
        "ProductCategory": df_to_insert_sql(ProductCategory, "ProductCategory"),
        "Promotion": df_to_insert_sql(Promotion, "Promotion"),
        "DailySales": df_to_insert_sql(DailySales, "DailySales"),
    }
    
    open("demo_data/converted_demo_data.sql", "w").write(
        "\n\n".join(demo_sql_statements[table] for table in [
            "City", "Store", "Date", "MembershipType", "Membership", "Holiday",
            "Manufacturer", "Product", "Category", "ProductCategory", "Promotion", "DailySales"
        ]) 
    )
    print("Converted demo data SQL statements written to demo_data/converted_demo_data.sql")


def execute_sql_file_in_batches(cursor, sql_file, batch_size=1000):
    with open(sql_file, "r", encoding="utf-8") as f:
        sql = f.read()
    statements = [s.strip() for s in sql.split(';') if s.strip()]
    
    for statement in statements:
        rows = statement.split('\n')
        header = ' '.join(rows[:2]) + '\n'
        print(f"{header} ...")
        for i in range(2, len(rows), batch_size):
            batch = rows[i:i+batch_size]
            batch_sql = header + '\n'.join(batch)
            if batch_sql[-1] == ',':
                batch_sql = batch_sql[:-1] + ';'
            try:
                cursor.execute(batch_sql)
                cursor._connection.commit()
            except Exception as e:
                print(f"Error executing batch: {e}")
                print(batch_sql)
                raise e


if __name__ == "__main__":

    # Before run 

    import argparse
    parser = argparse.ArgumentParser(description="Convert demo data TSV files to SQL insert statements.")
    parser.add_argument("--load_file", action="store_true", help="Load the converted SQL file into the database.")
    args = parser.parse_args()
        
    # convert_demo_data()
    
    if args.load_file:
        connection = connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        execute_sql_file_in_batches(cursor, "demo_data/converted_demo_data.sql", batch_size=1000)
        cursor.close()
        connection.close()

