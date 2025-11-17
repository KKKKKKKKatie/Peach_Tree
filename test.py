import argparse
import json
import pandas as pd
import os

from demo_data.convert_demo_data import state_map

DEMO_DIR = "demo_data"

def load_demo_data():
    dfs = {}
    for fname in os.listdir(DEMO_DIR):
        if fname.endswith('.tsv'):
            key = fname.replace('.tsv', '')
            dfs[key] = pd.read_csv(os.path.join(DEMO_DIR, fname), sep='\t')
    return dfs

def report_1(dfs, manufacturer_id=None, **kwargs):
    # Manufacturer’s Product Report
    products = dfs['products']
    manufacturers = dfs['manufacturers']
    # Merge to get manufacturer info for each product
    merged = manufacturers.merge(
        products.groupby(
            ['product_id', 'manufacturer_id', 'retail_price', 'product_name'],
            as_index=False
            )['category_name'].apply(lambda x: '/'.join(sorted(x.unique()))).reset_index(),
        left_on='manufacturer_id', right_on='manufacturer_id'
    )

    # Group by manufacturer
    result = merged.groupby(['manufacturer_id', 'manufacturer_name']).agg(
        NumProductsByManu=('product_id', 'count'),
        AvgRetailPrice=('retail_price', 'mean'),
        MinRetailPrice=('retail_price', 'min'),
        MaxRetailPrice=('retail_price', 'max')
    ).reset_index()
    result['RetailPriceRange'] = result['MaxRetailPrice'] - result['MinRetailPrice']
    result = result.sort_values('AvgRetailPrice', ascending=False).head(10)
    
    if manufacturer_id:
        manu_products = merged[merged['manufacturer_id'] == manufacturer_id]
        manu_products = manu_products[['product_id', 'product_name', 'category_name', 'retail_price']]
        manu_products = manu_products.sort_values(by=['retail_price', 'product_id'], ascending=[False, True])
        print(f"\nProducts for Manufacturer ID {manufacturer_id}:")
        print(manu_products.head(10))
    else:
        print(result.head(10))


def report_2(dfs, params=None, **kwargs):
    # Category Report
    products = dfs['products']
    manufacturers = dfs['manufacturers']
    sales = dfs['sales']
    promotions = dfs['promotions']

    category_report = manufacturers.merge(
        products,
        left_on='manufacturer_id', right_on='manufacturer_id'
    ).merge(
        sales,
        left_on='product_id', right_on='product_id',
        how='left'
    ).merge(
        promotions,
        left_on=['product_id', 'date'],
        right_on=['product_id', 'date'],
        how='left'
    )

    category_report['actual_price'] = category_report.apply(
        lambda row: row['retail_price'] * (1 - row['discount_percent'] / 100) 
            if not pd.isna(row['discount_percent']) else row['retail_price'],
        axis=1
    )

    summary = category_report.groupby('category_name').agg(
        ProductCount=('product_id', 'nunique'),
        ManufacturerCount=('manufacturer_id', 'nunique'),
        AvgRetailPrice=('retail_price', 'mean'),
        TotalRevenue=('actual_price', lambda x: (x * category_report.loc[x.index, 'quantity']).sum())
    ).reset_index().sort_values('category_name', ascending=True)
    
    print(summary.head(10))


def report_3(dfs, **kwargs):
    product = dfs['products']
    sales = dfs['sales']
    promotions = dfs['promotions']

    speaker = product[product['category_name'] == 'Speaker']
    merged = speaker.merge(
        sales,
        left_on='product_id', right_on='product_id',
        how='left'
    ).merge(
        promotions,
        left_on=['product_id', 'date'],
        right_on=['product_id', 'date'],
        how='left'
    )
    merged['actual_price'] = merged.apply(
        lambda row: row['retail_price'] * (1 - row['discount_percent'] / 100) 
            if not pd.isna(row['discount_percent']) else row['retail_price'],
        axis=1
    )

    summary = merged.groupby(['product_id', 'product_name', 'retail_price']).agg(
        TotalUnitsSold=('quantity', 'sum'),
        UnitsSoldAtDiscount=('quantity', lambda x: x[~merged.loc[x.index, 'discount_percent'].isna()].sum()),
        UnitsSoldAtRetail=('quantity', lambda x: x[merged.loc[x.index, 'discount_percent'].isna()].sum()),
        ActualRevenue=('actual_price', lambda x: (x * merged.loc[x.index, 'quantity']).sum()),
        PredictedRevenue=('quantity', lambda x: (
            (0.75 * x[~merged.loc[x.index, 'discount_percent'].isna()].sum() + 
             x[merged.loc[x.index, 'discount_percent'].isna()].sum()) * 
            merged.loc[x.index, 'retail_price'].iloc[0]
        ))
    ).reset_index()
    
    summary['RevenueDifference'] = summary['ActualRevenue'] - summary['PredictedRevenue']
    filtered = summary[summary['RevenueDifference'].abs() > 5000]
    filtered = filtered.sort_values('RevenueDifference', ascending=False)
    print(filtered.head(10))


def report_4(dfs, state, **kwargs):
    store = dfs['stores']
    sales = dfs['sales']
    promotions = dfs['promotions']
    product = dfs['products'][['product_id', 'retail_price']].drop_duplicates()

    store['state'] = store['city_state'].map(state_map)
    selected_store = store[store['state'] == state]

    merged = selected_store.merge(
        sales,
        left_on='store_number', right_on='store_number',
        how='left'
    ).merge(
        promotions,
        left_on=['product_id', 'date'],
        right_on=['product_id', 'date'],
        how='left'
    ).merge(
        product,
        left_on='product_id', right_on='product_id',
        how='left'
    )

    merged['actual_price'] = merged.apply(
        lambda row: row['retail_price'] * (1 - row['discount_percent'] / 100) 
            if not pd.isna(row['discount_percent']) else row['retail_price'],
        axis=1
    )

    merged['sales_year'] = pd.to_datetime(merged['date']).dt.year

    summary = merged.groupby(
        ['sales_year', 'store_number', 'street_address', 'zip_code', 'city_name']
    ).agg(
        TotalRevenue=('actual_price', lambda x: (x * merged.loc[x.index, 'quantity']).sum()),
        RevenueAtRetail=('actual_price', lambda x: (
            (x * merged.loc[x.index, 'quantity'])[merged.loc[x.index, 'discount_percent'].isna()].sum()
        )),
        RevenueAtDiscount=('actual_price', lambda x: (
            (x * merged.loc[x.index, 'quantity'])[~merged.loc[x.index, 'discount_percent'].isna()].sum()
        ))
    ).reset_index()

    summary = summary.sort_values(by=['sales_year', 'TotalRevenue'], ascending=[False, False])
    # Round numeric columns to 2 decimal places for consistency with UI
    summary[['TotalRevenue', 'RevenueAtRetail', 'RevenueAtDiscount']] = summary[['TotalRevenue', 'RevenueAtRetail', 'RevenueAtDiscount']].round(2)
    print(summary.head(10))


def report_5(dfs, **kwargs):
    # Report 5 – Air Conditioners on Groundhog Day
    sales = dfs['sales']
    product = dfs['products']
    selected_products = product[product['category_name'] == 'Air Conditioning']

    daily_sales = sales.merge(
        selected_products,
        left_on='product_id', right_on='product_id'
    )

    daily_sales['date'] = pd.to_datetime(daily_sales['date'])
    daily_sales['year'] = daily_sales['date'].dt.year
    daily_sales['month'] = daily_sales['date'].dt.month
    daily_sales['day'] = daily_sales['date'].dt.day

    summary = daily_sales.groupby('year').agg(
        TotalUnitsSold=('quantity', 'sum'),
        AvgUnitsPerDay=('quantity', lambda x: x.sum() / 365),
        UnitsSoldOnGroundhogDay=('quantity', lambda x: x[
            (daily_sales.loc[x.index, 'month'] == 2) & (daily_sales.loc[x.index, 'day'] == 2)
        ].sum())
    ).reset_index().sort_values('year', ascending=True)

    print(summary.head(10))


def report_6(dfs, year, month, **kwargs):
    product = dfs['products']
    sales = dfs['sales']
    store = dfs['stores']

    merged = product.merge(
        sales,
        left_on='product_id', right_on='product_id',
        how='left'
    ).merge(
        store,
        left_on='store_number', right_on='store_number',
        how='left'
    )
    merged['sales_year'] = pd.to_datetime(merged['date']).dt.year
    merged['sales_month'] = pd.to_datetime(merged['date']).dt.month
    merged['state'] = merged['city_state'].map(state_map)
    merged = merged[(merged['sales_year'] == year) & (merged['sales_month'] == month)]

    summary = merged.groupby(
        ['sales_year', 'sales_month', 'category_name', 'state']
    ).agg(
        TotalUnitsSold=('quantity', 'sum')
    ).reset_index()

    def get_top_states(df):
        idx = df.groupby('category_name')['TotalUnitsSold'].idxmax()
        return df.loc[idx]
    
    top_states = summary.groupby(['sales_year', 'sales_month']).apply(get_top_states).reset_index(drop=True)
    top_states = top_states.sort_values(by=['category_name'], ascending=True)

    print(top_states.head(10))


def report_7(dfs, **kwargs):
    store = dfs['stores']
    sales = dfs['sales']
    promotions = dfs['promotions']
    product = dfs['products'][['product_id', 'retail_price']].drop_duplicates()

    merged = store.merge(
        sales,
        left_on='store_number', right_on='store_number',
        how='left'
    ).merge(
        promotions,
        left_on=['product_id', 'date'],
        right_on=['product_id', 'date'],
        how='left'
    ).merge(
        product,
        left_on='product_id', right_on='product_id',
        how='left'
    )

    merged['actual_price'] = merged.apply(
        lambda row: row['retail_price'] * (1 - row['discount_percent'] / 100) 
            if not pd.isna(row['discount_percent']) else row['retail_price'],
        axis=1
    )
    merged['year'] = pd.to_datetime(merged['date']).dt.year
    merged['population_bucket'] = merged['city_population'].apply(
        lambda x: 'Small' if x < 3700000 else
                  'Medium' if x < 6700000 else
                  'Large' if x < 9000000 else
                  'Extra Large'
    )

    summary = merged.groupby(['year', 'population_bucket']).agg(
        AvgRevenue=('actual_price', lambda x: (x * merged.loc[x.index, 'quantity']).sum() / 
                    merged.loc[x.index, ['city_name', 'city_state']].drop_duplicates().shape[0])
    ).reset_index()
    summary = summary.sort_values(by=['year'], ascending=True)
    summary = summary.pivot(index='year', columns='population_bucket', values='AvgRevenue').reset_index()

    print(summary.head(10))


def report_8(dfs, year=None, city=None, state=None, **kwargs):
    store = dfs['stores']
    membership = dfs['memberships']

    store['state'] = store['city_state'].map(state_map) 

    merged = store.merge(
        membership,
        left_on='store_number', right_on='store_number',
        how='left'
    )
    merged['year'] = pd.to_datetime(merged['date']).dt.year

    if year is None:
        summary = merged.groupby('year').agg(
            TotalMemberships=('membership_id', 'count')
        ).reset_index().sort_values('year', ascending=False)
        print(summary.head(10))
    else:
        if city is None and state is None:
            year_data = merged[merged['year'] == year]
            city_summary = year_data.groupby(['city_name', 'state']).agg(
                TotalMemberships=('membership_id', 'count'),
            ).reset_index()
            top_rows = city_summary.sort_values('TotalMemberships', ascending=False).head(25)
            bottom_rows = city_summary.sort_values('TotalMemberships', ascending=True).head(25)

            print(f"\nTop 25 Cities for Year {year}:")
            print(top_rows.head(10))
            print(f"\nBottom 25 Cities for Year {year}:")
            print(bottom_rows.head(10))

        else:
            city_data = merged[
                (merged['year'] == year) & 
                (merged['city_name'] == city) &
                (merged['state'] == state)
            ]
            store_summary = city_data.groupby(['store_number', 'street_address', 'zip_code']).agg(
                TotalMemberships=('membership_id', 'count')
            ).reset_index().sort_values('TotalMemberships', ascending=False)

            print(f"\nStores in {city}, {state} for Year {year}:")
            print(store_summary.head(10))


def main():
    parser = argparse.ArgumentParser(description="Test Peachtree Reports with demo data")
    parser.add_argument('--report', type=int, required=True, help='Report number (1-8)')
    parser.add_argument('--manufacturer_id', type=int, default=None, help='Manufacturer ID for report 1')
    parser.add_argument('--state', type=str, default=None, help='State for report 4 or 8')
    parser.add_argument('--year', type=int, default=None, help='Year for report 6 or 8')
    parser.add_argument('--month', type=int, default=None, help='Month for report 6')
    parser.add_argument('--city', type=str, default=None, help='City for report 8')
    args = parser.parse_args()

    params = {
        'manufacturer_id': args.manufacturer_id,
        'state': args.state,
        'year': args.year,
        'month': args.month,
        'city': args.city
    }

    dfs = load_demo_data()

    report_funcs = {
        1: report_1,
        2: report_2,
        3: report_3,
        4: report_4,
        5: report_5,
        6: report_6,
        7: report_7,
        8: report_8,
    }

    if args.report not in report_funcs:
        print(f"Report {args.report} not implemented in test script.")
        return

    report_funcs[args.report](dfs, **params)

if __name__ == "__main__":
    main()