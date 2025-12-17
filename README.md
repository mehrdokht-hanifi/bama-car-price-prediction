# 🚗 Bama.ir Car Price Prediction (Iran Market)

An end-to-end data project that scrapes real car listings from **bama.ir**, stores them in a database, and trains a machine learning model to predict car prices in the Iranian used-car market.

---

## 🔹 Features
- Web scraping with Playwright
- SQLite database with duplicate handling
- Data cleaning & feature engineering
- Machine learning price prediction (Random Forest)
- CLI-based prediction tool
- Robust handling of missing / unknown inputs

---

## 🔹 Tech Stack
- Python
- Playwright
- SQLite
- Pandas
- Scikit-learn

---

## 🔹 Project Structure

crawler/    # Web scraping (Playwright-based)
database/   # Database schema & creation scripts
ml/         # ML pipeline, training & prediction

---

## 🔹 Example Prediction

python ml/predict_safe.py --brand تویوتا --year 2018 --mileage 85000

Output:
Predicted base price: 2,822,050,000 Toman

---

## 🔹 Disclaimer
Prices are based on scraped listings and should be considered approximate market estimates, not official valuations.
