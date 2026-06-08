import pandas as pd
import numpy as np

print(">>> Starting the data engine... generating 1,000,000 rows now!")
num_rows = 1000000

df = pd.DataFrame({
    'Transaction_ID': np.arange(1000001, 1000001 + num_rows),
    'User_ID': np.random.randint(10000, 90000, size=num_rows),
    'Amount_Spent': np.round(np.random.uniform(10.50, 1500.00, size=num_rows), 2),
    'Product_Category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books', 'Furniture'], size=num_rows),
    'Is_Premium_User': np.random.choice(['No', 'Yes'], size=num_rows, p=[0.70, 0.30])
})

print("Saving all data into 'transactions.csv'...")
df.to_csv('transactions.csv', index=False)
print("SUCCESS >> File is fully saved and ready to use!")

