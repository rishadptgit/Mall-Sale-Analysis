# 🛍️ LuLu Mall Sales Dashboard

An interactive web dashboard built from my Colab EDA project on LuLu Mall transaction data (simulated, 6,000+ transactions, 2024–2025).

**🔗 Live app:** https://lulu-mall-sales.streamlit.app

## What it shows
- Revenue trends, festival vs normal-day spending, category-wise revenue
- Customer profile: age, gender, payment method, ratings, high-spender share by income band
- Traffic heatmap by weekday and hour
- Branch and store-category performance
- Auto-generated insights and business recommendations
- Sidebar filters (date, branch, category, income) and CSV download

## Tech stack
Python · Pandas · NumPy · Plotly · Streamlit

## Run locally
```bash
git clone https://github.com/rishadptgit/Mall-Sale-Analysis.git
cd Mall-Sale-Analysis
pip install -r requirements.txt
streamlit run app.py
```

## Project structure
```
app.py                  # dashboard code (cleaning + charts)
data/                   # dataset CSV
.streamlit/config.toml  # theme
requirements.txt
```

## Author
**Rishad PT** · [LinkedIn](https://linkedin.com/in/rishadpt) · [GitHub](https://github.com/rishadptgit)



