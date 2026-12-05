# ISM2411 Capstone - Shipping & Delivery Analysis 
# Author: Camdyn Schatz
# Date: December 5th, 2026

# M15 Business Questions
# 1. What product has the highest total order value and how does the freight cost compare to it?
# 2. Which carrier is usually the most delayed/late, and is it worth it to go with the cheaper carrier option?
# 3. If there is a late delivery, how much money will be refunded to the customer and which carrier has the most refunds?

# AI Disclosure: I used AI on this project to help walk me though what each step was and what I needed to do next. I 
# also had it help me with some parts of the assingment like figuring out the code, ideas for business questions, and
# how to word my PDF.


# Cleaning Plan Checklist: 
# For the shape there is 5,000 rows and 10 different columns
# Make sure everything is capitialized and spaced according to its name
# Check each different date and the categories are correct with the correct formats 
# Make sure no variables are missing and check for duplicates that were incorrectly added


 #import pandas as pd

 #df = pd.read_csv("data/capstone_retail.csv")   # your dataset's file name
#print(df.shape)
#print(df.head())
#df.info()
#print(df.isnull().sum())
#print(df.describe())

# M13 Deliverable 
# Issues:
# There are many different missing values like Ship Date, Frieght Cost, and Carrier that have missing entries
# Some of the columns like Order Value have the $ symbol infront of the number, which causes panda to use them as
# text instead of numbers/prices
# Some areas arent properly formatted like the area Ship Date with how it says the date

from pathlib import Path
import pandas as pd

csv_path = Path(__file__).resolve().parent / "data" / "capstone_shipments.csv"
df = pd.read_csv(csv_path)

print("Shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())

print("\nInfo:")
print(df.info())

print("\nMissing values per column:")
print(df.isnull().sum())

print("\nSummary statistics:")
print(df.describe(include="all"))

# M14 Deliverable
# Make a clean copy of the DataFrame
# Make everything lowercase and add underscores between them
# Example: Order Value to order_value
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Get rid of rows that are duplicates
df = df.drop_duplicates()

# Clean up the columns that have things like "$" and chnage it into real numbers
df["order_value"] = pd.to_numeric(df["order_value"].str.replace("$", "", regex=False).str.replace(",", "", regex=False))
df["freight_cost"] = pd.to_numeric(df["freight_cost"].str.replace("$", "", regex=False).str.replace(",", "", regex=False))

# Keep the negative values like freight_cost because the data cards says the represent the carriet refunds
# It is not a error

# Turn the messy dates into formats that are cleaner like "TBD" or "NaT"
df["ship_date"] = pd.to_datetime(df["ship_date"], format="mixed", errors="coerce")

# Fix all of the capitilzation, typos, and any misspelling
# Exampple: Coastal is spelled incorrectly 
df["warehouse"] = df["warehouse"].str.strip().str.title()
df["carrier"] = df["carrier"].str.strip().str.title()
df["product_category"] = df["product_category"].str.strip().str.title()
df["carrier"] = df["carrier"].replace({"Costal Express": "Coastal Express", "Gulf  Parcel": "Gulf Parcel"})

# Fill in missing text with according values and if it is unknown write it as "Unkown"
# Leave blank the actual_days as Nan because if it is not recored NaN means "not recorded"
df["warehouse"] = df["warehouse"].fillna("Unknown")

# Fix all the impossible values that are found in .describe()
df = df[(df["units"] > 0) & (df["units"] < 9999)]

# Last check the new clean data
print(df.info())
print(df.describe())

# M16
import os
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)
df["is_late"] = df["actual_days"] > df["promised_days"]

#1. What product has the highest total order value and how does the freight cost compare to it?
q1 = df.groupby("product_category") [["order_value", "freight_cost"]].sum()
print(q1)
q1["order_value"].plot(kind="bar", title="Order Value by Category")
plt.savefig("charts/q1.png", bbox_inches="tight")
plt.close()

# 2. Which carrier is usually the most delayed/late, and is it worth it to go with the cheaper carrier option?
q2 = df.dropna(subset=["actual_days"]).groupby("carrier")[["is_late", "freight_cost"]].mean()
print(q2)
q2["is_late"].plot(kind="bar", title="Late Rate by Carrier")
plt.savefig("charts/q2.png", bbox_inches="tight")
plt.close()

# 3. If there is a late delivery, how much money will be refunded to the customer and which carrier has the most refunds?
refunds = df[df["freight_cost"] < 0]
print("Total refunded:", refunds["freight_cost"].sum())
q3 = refunds.groupby("carrier")["freight_cost"].sum().abs()
print(q3)
q3.plot(kind="bar", title="Refunds by Carrier")
plt.savefig("charts/q3.png", bbox_inches="tight")
plt.close()
