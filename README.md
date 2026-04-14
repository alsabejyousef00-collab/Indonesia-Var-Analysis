# Indonesia VAR Analysis: Palm Oil Prices & GDP Per Capita

## Overview

Indonesia is the world's largest palm oil producer. This project tests whether global palm oil prices have a statistically significant predictive relationship with Indonesia's GDP per capita using a bivariate VAR model over the period 1992–2024.

The short answer is no — palm oil prices do not Granger-cause Indonesian GDP, and GDP does not Granger-cause palm oil prices. There is moderate contemporaneous correlation between the two (0.34), which likely reflects shared exposure to global commodity cycles rather than any direct relationship.

## Data

| Variable | Source | Coverage |
|---|---|---|
| GDP Per Capita (current USD) | World Bank | 1967–2024 |
| Palm Oil Price | FRED (PPOILUSDM), monthly averaged to annual | 1992–2024 |

Sample period is constrained to 1992–2024 by palm oil data availability. Place the World Bank CSV in a `data/` folder before running.

## Results

Both series were non-stationary (ADF p = 0.982 and p = 0.695) and were first-differenced before modeling. Lag order selection via AIC, BIC, FPE, and HQIC all pointed to lag 0, but VAR(1) was fit to formally run Granger causality tests.

| Test | p-value | Decision |
|---|---|---|
| Palm Oil → GDP Per Capita | 0.453 | Fail to reject H₀ |
| GDP Per Capita → Palm Oil | 0.868 | Fail to reject H₀ |

Neither variable predicts the other. The residual correlation suggests both series respond to the same external shocks — likely global demand conditions — rather than each other.

## Requirements

pandas
fredapi
statsmodels

Requires a free FRED API key. Replace `YOUR_API_KEY_HERE` in the script.


## Related Work 

[Kuwait Time Series & VAR Analysis](https://github.com/yousefalsabej/kuwait-time-series)