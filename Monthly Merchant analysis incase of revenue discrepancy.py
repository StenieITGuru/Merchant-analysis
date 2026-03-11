#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np


# In[2]:


df=pd.read_csv('2026-02-01-2026-02-25-all_transactions-report.csv')
df2=pd.read_csv('2026-02-25-2026-02-28-all_transactions-report.csv')


# In[3]:


df=pd.concat([df,df2],ignore_index=True)


# In[4]:


df['Created Date'] = df['Created Date']


# In[5]:


df['Created Date'] = pd.to_datetime(df['Created Date'], errors='coerce')


# In[6]:


df['Created Date']=df['Created Date'].dt.tz_convert('Africa/Nairobi')
df['Created Date']=df['Created Date'].dt.tz_localize(None)


# In[7]:


start_date= "2026-02-01 00:00:00"
end_date="2026-02-28 23:59:59"


# In[8]:


df=df[(df['Created Date'] >= start_date) & (df['Created Date'] <=end_date)]


# In[9]:


df.tail()


# In[10]:


df.columns


# In[11]:


df.columns=df.columns.str.strip()


# In[12]:


df.columns=df.columns.str.lower()


# In[13]:


df.columns=df.columns.str.replace(" ", "_")


# In[14]:


df.columns


# In[15]:


df.duplicated().sum()


# In[16]:


df = df.drop_duplicates()


# In[17]:


df['year_month'] = df['created_date'].dt.to_period('M')


# In[18]:


total_b2c_revenue=df['b2c/b2b_charge_amount'].sum()
print("total b2c/b2b revenue:", total_b2c_revenue)


# In[19]:


b2c_df = df[df['b2c/b2b_charge_amount'] > 0]


# In[20]:


b2c_df = b2c_df[~(
    (b2c_df['b2c/b2b_charge_amount'] > 0) &              
    (b2c_df['third_party_transaction_code'].isna()) &      
    (b2c_df['acc_name'] == 'Kokotech Limited') &          
    (b2c_df['created_date'] == '2026-02-25 16:36:36')     
)]


# In[21]:


b2c_df['b2c/b2b_charge_amount'].sum()


# In[22]:


total_collection_fee=df['collection_charge'].sum()
print("Total collection:", total_collection_fee)


# In[23]:


numeric_cols = ['amount', 'b2c/b2b_charge_amount', 'collection_charge']

print(df[numeric_cols].describe())


# In[24]:


merchant_products = [
    'capital provider account', 'usd-wallet','dealer', 'matatu', 'paybill-businessoption', 
    'paybill-customeroption', 'sandbox', 'till', 'till-customeroption', 
    'viewtech control', 'wallet as a service'
]

user_products = [
    'wallet-personal', 'personal sub wallet', 'limited personal wallet',
    'chama account', 'biashara wallet', 'escrow'
]

agency_products = [
    'agency aggregated shop', 'agency hq', 'agencyshop'
]


# In[25]:


df['product_name_clean'] = df['product_name'].str.lower().str.replace(r'\s+', ' ', regex=True).str.strip()
b2c_df['product_name_clean'] = b2c_df['product_name'].str.lower().str.replace(r'\s+', ' ', regex=True).str.strip()


merchant_products_clean = [p.lower().replace(r'\s+', ' ') for p in merchant_products]
user_products_clean = [p.lower().replace(r'\s+', ' ') for p in user_products]
agency_products_clean = [p.lower().replace(r'\s+', ' ') for p in agency_products]

def classify_account(product_name_clean):
    if product_name_clean in merchant_products_clean:
        return 'Merchant'
    elif product_name_clean in user_products_clean:
        return 'User'
    elif product_name_clean in agency_products_clean:
        return 'Agency'
    else:
        return 'Other'

df['account_type'] = df['product_name_clean'].apply(classify_account)
b2c_df['account_type'] = b2c_df['product_name_clean'].apply(classify_account)

df[df['account_type'] == 'Other']['product_name'].unique()


# In[26]:


df['account_type'].value_counts()


# In[27]:


b2c_df['b2c/b2b_charge_amount'].sum()


# In[28]:


print("Total collection:", total_collection_fee)


# In[29]:


merchant_df = df[df['account_type'] == 'Merchant']
user_df = df[df['account_type'] == 'User']
agency_df = df[df['account_type'] == 'Agency']


# In[30]:


summary = pd.DataFrame({
    'Category': ['Merchant', 'User', 'Agency'],
    'Number of Accounts': [
        df[df['account_type'] == 'Merchant']['acc_name'].nunique(),
        df[df['account_type'] == 'User']['acc_name'].nunique(),
        df[df['account_type'] == 'Agency']['acc_name'].nunique()
    ],
    'Number of Transactions': [
        df[df['account_type'] == 'Merchant'].shape[0],
        df[df['account_type'] == 'User'].shape[0],
        df[df['account_type'] == 'Agency'].shape[0]
    ],
    'Total B2C': [
        b2c_df[b2c_df['account_type'] == 'Merchant']['b2c/b2b_charge_amount'].sum(),
        b2c_df[b2c_df['account_type'] == 'User']['b2c/b2b_charge_amount'].sum(),
        b2c_df[b2c_df['account_type'] == 'Agency']['b2c/b2b_charge_amount'].sum()
    ],
    'Total Collection': [
        df[df['account_type'] == 'Merchant']['collection_charge'].sum(),
        df[df['account_type'] == 'User']['collection_charge'].sum(),
        df[df['account_type'] == 'Agency']['collection_charge'].sum()
    ]
})

summary['Total Revenue'] = summary['Total B2C'] + summary['Total Collection']

print(summary)


# In[31]:


merchant_df = df[df['account_type'] == 'Merchant']
b2c_merchant_df = b2c_df[b2c_df['account_type'] == 'Merchant']

merchant_summary = pd.DataFrame({
    'B2C Revenue': b2c_merchant_df.groupby('acc_name')['b2c/b2b_charge_amount'].sum(),
    'Collection Revenue': merchant_df.groupby('acc_name')['collection_charge'].sum(),
    'Number of Transactions': merchant_df.groupby('acc_name').size()
})

merchant_summary['Total Revenue'] = merchant_summary['B2C Revenue'] + merchant_summary['Collection Revenue']

merchant_summary = merchant_summary.sort_values(by='Total Revenue', ascending=False)

merchant_summary.to_excel('merchant_total_revenue_626.xlsx', index=True)
print("Exported 626-row merchant summary to 'merchant_total_revenue_626.xlsx'")


# In[32]:


total_revenue_all_merchants = merchant_summary['Total Revenue'].sum()
merchant_summary['% of Total Revenue'] = (merchant_summary['Total Revenue'] / total_revenue_all_merchants) * 100

top_10_merchants = merchant_summary.head(10)

print(top_10_merchants)


# In[33]:


merchant_summary.to_excel('merchant_total_revenue_626_with_percentage.xlsx', index=True)
print("Exported merchant summary with % contribution to Excel")


# In[35]:


merchant_lifecycle = merchant_df.groupby('acc_name').agg(
    months_active=('year_month','nunique'),
    first_active_month=('year_month','min'),
    last_active_month=('year_month','max')
)


# In[36]:


merchant_summary = pd.DataFrame({
    'B2C Revenue': b2c_merchant_df.groupby('acc_name')['b2c/b2b_charge_amount'].sum(),
    'Collection Revenue': merchant_df.groupby('acc_name')['collection_charge'].sum(),
    'Number of Transactions': merchant_df.groupby('acc_name').size()
})


# In[37]:


merchant_summary = merchant_summary.join(merchant_lifecycle)
merchant_summary['Total Revenue'] = merchant_summary['B2C Revenue'] + merchant_summary['Collection Revenue']
total_revenue_all_merchants = merchant_summary['Total Revenue'].sum()

merchant_summary['% of Total Revenue'] = (
    merchant_summary['Total Revenue'] / total_revenue_all_merchants
) * 100
merchant_summary = merchant_summary.sort_values(by='Total Revenue', ascending=False)
merchant_summary.to_excel('merchant_total_revenue_626.xlsx')

print("Exported enhanced merchant summary")


# In[ ]:




