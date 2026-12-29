# Pandas Data Cleaning

# Note: Missing payment methods are retained because their original values cannot be determined from the available data.

# Approach - Understand the data -> Inspect the data -> Identify problems -> decide what to do -> modify -> validate.

import pandas as pd

# 1. Load the dataset
data = pd.read_csv('orders_messy.csv')

# 2. Remove exact duplicate records
data_sorted = data.drop_duplicates().reset_index(drop=True)

# 3. Sort records by order_id
data_sorted = data_sorted.sort_values(
    by='order_id',
    ascending=True,
    ignore_index=True
)

# 4. Standardize order_date to YYYY-MM-DD
date_mask = data_sorted['order_date'].str.fullmatch(
    r'\d{4}-\d{2}-\d{2}',
    na=False
)

converted_dates = pd.to_datetime(
    data_sorted.loc[~date_mask, 'order_date'],
    format='%d %b %Y',
    errors='raise'
).dt.strftime('%Y-%m-%d')

data_sorted.loc[~date_mask, 'order_date'] = converted_dates

# 5. Standardize category values
data_sorted['category'] = (
    data_sorted['category']
    .str.strip()
    .str.capitalize()
)

# 6. Convert total into numeric format
data_sorted['total'] = pd.to_numeric(
    data_sorted['total']
    .str.replace(r'[$,]', '', regex=True)
    .str.strip(),
    errors='raise'
)

# 7. Correct suspicious quantities
# Corrections supported by the total calculation
data_sorted.loc[
    data_sorted['order_id'] == 5077, 'quantity'
] = 5

data_sorted.loc[
    data_sorted['order_id'] == 5083, 'quantity'
] = 1

# 8. Calculate and fill missing discount percentages
missing_discount = data_sorted['discount_pct'].isna()

calculated_discount = (
    1 - (
        data_sorted.loc[missing_discount, 'total'] /
        (
            data_sorted.loc[missing_discount, 'quantity'] *
            data_sorted.loc[missing_discount, 'unit_price']
        )
    )
) * 100

data_sorted.loc[missing_discount, 'discount_pct'] = (
    calculated_discount.round()
)

# Convert discount percentages to whole numbers
data_sorted['discount_pct'] = (
    data_sorted['discount_pct'].astype(int)
)

# 9. Standardize payment_method values
data_sorted['payment_method'] = (
    data_sorted['payment_method']
    .str.strip()
    .str.lower()
    .replace({
        'card': 'Card',
        'upi': 'UPI',
        'paypal': 'PayPal',
        'cash': 'Cash'
    })
)

# 10. Standardize order status
data_sorted['status'] = (
    data_sorted['status']
    .str.strip()
    .str.capitalize()
)

# 11. Validate the cleaned dataset

expected_total = (
    data_sorted['quantity'] *
    data_sorted['unit_price'] *
    (1 - data_sorted['discount_pct'] / 100)
)

total_issues = data_sorted[
    ~data_sorted['total'].round(2).eq(expected_total.round(2))
]

print("Final dataset shape:", data_sorted.shape)

print("\nDuplicate rows:", data_sorted.duplicated().sum())

print("\nMissing values:")
print(data_sorted.isna().sum())

print("\nData types:")
print(data_sorted.dtypes)

print("\nTotal calculation issues:")
print(total_issues[['order_id', 'total']])

print("\nPayment method distribution:")
print(data_sorted['payment_method'].value_counts(dropna=False))

print("\nOrder status distribution:")
print(data_sorted['status'].value_counts())

# 12. Export the cleaned dataset
data_sorted.to_csv('orders_cleaned_final.csv', index=False)

print("\nCleaned dataset exported successfully!")

print(data_sorted.to_string())
