# 🚗 Car API EDA — 2015 to 2020

An end-to-end Exploratory Data Analysis project on the CarAPI Legacy Datafeed, covering 17,707 vehicle trims across 56 makes — analysing pricing, engine performance, fuel efficiency, and market trends from 2015 to 2020.

## 🚀 Live Demo
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)

---

## 📊 Dataset Overview

| Feature | Details |
|---|---|
| Records | 17,707 vehicle trims |
| Features | 57 columns |
| Years | 2015 – 2020 |
| Makes | 56 brands |
| Body Types | 12 types |

### Feature Groups
| Group | Columns |
|---|---|
| Identity | Make, Model, Trim, Year, MSRP, Invoice |
| Engine | Type, Fuel, Cylinders, Size, HP, Torque, Valves, Cam, Drive, Transmission |
| Body | Type, Doors, Seats, Length, Width, Height, Wheelbase, Curb Weight |
| Mileage | Tank Capacity, Combined MPG, City MPG, Highway MPG, Range, EV metrics |

---

## 🗂️ Project Structure

```
├── v1-legacy-carapi-datafeed-sample.csv   # Dataset
├── Car_API_EDA.ipynb                       # Jupyter Notebook (12 sections)
├── app.py                                  # Streamlit Dashboard (7 tabs)
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 📓 Notebook Sections

1. Import Libraries
2. Load & Preview Dataset
3. Dataset Overview
4. Data Cleaning & Feature Engineering
5. Univariate Analysis
6. Bivariate Analysis
7. Multivariate Analysis
8. Brand & Model Analysis
9. Engine & Performance Analysis
10. Fuel Efficiency Analysis
11. Correlation Heatmap
12. Key Insights & Conclusions

---

## 🖥️ Streamlit Dashboard Tabs

| Tab | Content |
|---|---|
| 📊 Overview | Body type, fuel, drive, year, cylinders, transmission distributions |
| 🏭 Brand Analysis | Top makes by count, MSRP, HP, MPG; top models |
| ⚙️ Engine & Performance | HP distribution, cylinder configs, engine size vs HP, sunburst |
| 💰 Pricing Analysis | MSRP histogram, price bands, body/fuel price boxes, HP vs MSRP |
| ⛽ Fuel Efficiency | City vs Highway MPG, drive type MPG, HP trade-off, top models |
| 🔥 Correlations | Heatmap, MSRP feature correlation, parallel coordinates |
| 💡 Insights | 10 key findings + full filtered vehicle table |

### Sidebar Filters
- 🏭 Make
- 📅 Year
- 🚙 Body Type
- ⛽ Fuel Type
- ⚙️ Drive Type
- 💰 MSRP Range

---

## 💡 Key Findings

- **Ford** has the most vehicle trims; luxury brands dominate on MSRP
- **SUVs** dominate at over 27% of all listings
- **Horsepower & Engine Size** are the strongest positive predictors of MSRP
- **MPG has a strong negative correlation** with MSRP — power vs efficiency trade-off
- **V8 engines** command ~40% higher MSRP than I4 on average
- **Rear-wheel drive** vehicles carry higher MSRP and HP vs front-wheel drive
- Median MSRP shows a consistent **upward trend** from 2015 to 2020
- Only **228 electric trims** in dataset — EVs were still emerging in 2015–2020

---

## 🛠️ Tech Stack

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-latest-red)
![Pandas](https://img.shields.io/badge/Pandas-latest-green)
![Plotly](https://img.shields.io/badge/Plotly-latest-purple)

---

## ⚙️ Run Locally

```bash
git clone https://github.com/bala2chandru/car-api-eda
cd car-api-eda
pip install -r requirements.txt
streamlit run app.py
```

---

## 📌 Deploy on Streamlit Cloud

1. Push repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → set `app.py` as main file → Deploy

---

## 👤 Author

**Bala Chandru**
[LinkedIn](https://linkedin.com/in/yourprofile) | [GitHub](https://github.com/bala2chandru)
