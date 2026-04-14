from fredapi import Fred
import pandas as pd
from statsmodels.tsa.vector_ar.var_model import VAR
from statsmodels.tsa.stattools import adfuller

# Testing how Palm Oil Prices affect Indonesia's GDP Per Capita
# Using a VAR model to see if palm oil Granger-causes GDP, and vice versa
# Sample Period: 1992-2024


# Data Collection

# Palm oil price from FRED, monthly averaged to annual
fred = Fred(api_key='YOUR_API_KEY_HERE')
palm_oil = fred.get_series('PPOILUSDM').resample('YE').mean()
palm_oil = pd.DataFrame(palm_oil)
palm_oil.index = palm_oil.index.year
palm_oil.columns = ['Palm Oil Price Yearly']

# Indonesia GDP per capita from World Bank, filter for IDN only
gdp = pd.read_csv('data/API_NY.GDP.PCAP.CD_DS2_en_csv_v2_46.csv', skiprows=4)
idn = gdp[gdp['Country Code'] == 'IDN']
idn = idn.drop(columns=['Country Name', 'Indicator Name', 'Indicator Code', 'Unnamed: 70'])
idn = pd.melt(idn, id_vars=['Country Code'], var_name='Year', value_name='GDP Per Capita')
idn['Year'] = idn['Year'].astype(int)
idn = idn.dropna()

# Palm oil data only goes back to 1992, so filter both to 1992-2024
idn = idn[(idn['Year'] >= 1992) & (idn['Year'] <= 2024)]
palm_oil = palm_oil[(palm_oil.index >= 1992) & (palm_oil.index <= 2024)]


# ADF Test - checking if both series are stationary before running the VAR
# Reject if p < 0.05

adf_gdp = adfuller(idn['GDP Per Capita'].dropna())
adf_palm = adfuller(palm_oil['Palm Oil Price Yearly'].dropna())

print(f'GDP Per Capita | ADF: {adf_gdp[0]:.4f} | p-value: {adf_gdp[1]:.4f}')
print(f'Palm Oil Price | ADF: {adf_palm[0]:.4f} | p-value: {adf_palm[1]:.4f}')

# GDP p = 0.9821, Palm Oil p = 0.6948 - both non-stationary, need to difference


# First difference both series to make them stationary

idn['GDP Per Capita'] = idn['GDP Per Capita'].diff()
palm_oil['Palm Oil Price Yearly'] = palm_oil['Palm Oil Price Yearly'].diff()


# Merge and clean up

data = pd.merge(idn, palm_oil, left_on='Year', right_index=True)
data = data.set_index('Year').drop(columns=['Country Code'])
data = data.dropna()


# Lag order selection - letting the model tell us the optimal lag

model = VAR(data)
lag_selection = model.select_order(maxlags=5)
print(lag_selection.summary())

# All 4 criteria (AIC, BIC, FPE, HQIC) agree on lag 0
# Meaning no dynamic relationship between the two variables
# Still fitting at lag 1 to run the Granger tests


# Fit VAR(1) and print results

result = model.fit(maxlags=1)
print(result.summary())


# Granger Causality Tests
# H0: X does not Granger-cause Y
# If p > 0.05, fail to reject - meaning X doesn't help predict Y

print(result.test_causality('GDP Per Capita', ['Palm Oil Price Yearly'], kind='f'))
# p = 0.453 - palm oil does not predict GDP

print(result.test_causality('Palm Oil Price Yearly', ['GDP Per Capita'], kind='f'))
# p = 0.868 - GDP does not predict palm oil

# Neither variable Granger-causes the other
# Residual correlation of 0.34 suggests both are being driven by the same outside forces
# Likely global demand shocks or commodity cycles