# RetailIQ

![RetailIQ Banner](static/images/logo.svg)

**RetailIQ** is a full-featured **Retail Sales Analytics Dashboard** built with Django, Pandas, and Plotly. It ingests transaction data from CSV, runs a 4-phase analytical pipeline, and renders interactive visualizations directly in the browser — no external BI tools required.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-6.8-3F4F75?logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.0-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

### Dashboard (`/`)
- **KPI Cards** — Total Revenue, Total Transactions, Avg Order Value, Top Product
- **Monthly Revenue Trend** — Interactive line chart
- **Revenue by Country** — Interactive pie chart
- **Top 5 Products** — Bar chart

### Phase 1 — Data Collection (`/phase1/`)
- Data overview stats (total records, distinct countries/products, date range)
- Transactions by country (horizontal bar chart)
- Latest 20 transactions (sortable table)

### Phase 2 — Data Cleaning (`/phase2/`)
- IQR outlier detection (boxplot)
- Cost-per-item distribution (histogram)
- Null value audit
- Cleaned data preview

### Phase 3 — Data Analysis (`/phase3/`)
- Top 10 products by revenue
- Monthly revenue by top 4 countries (multi-line time-series)
- Sales heatmap (top items × hour of day)
- Hourly transaction volume

### Phase 4 — Reporting (`/phase4/`)
- Product profitability scatter plot
- Day-of-week sales distribution
- Country summary table
- Full product report table

### API
```
GET /api/filter/?country=United+Kingdom&item=Laptop
```
Returns JSON: `{ "total_revenue": 12345.67, "count": 42 }`

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | Django 5.2 |
| Data Processing | Pandas 3.0, NumPy 2.4 |
| Visualization | Plotly 6.8 |
| Database | SQLite |
| Frontend | Plotly.js (CDN), inline CSS |
| Language | Python 3.11 |

---

## Getting Started

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/retail_analytics.git
cd retail_analytics

# (Optional) Create and activate virtual environment
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows

# Install dependencies
pip install django pandas plotly numpy

# Run migrations
python manage.py migrate

# Load data from CSV
python manage.py load_data

# Start the development server
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

---

## Project Structure

```
retail_analytics/
├── core/
│   ├── management/commands/
│   │   └── load_data.py          # CSV data loader
│   ├── migrations/
│   ├── models.py                 # Transaction model
│   ├── views.py                  # All views + Plotly charts
│   └── admin.py
├── retail_analytics/
│   ├── settings.py
│   ├── urls.py                   # URL configuration
│   └── wsgi.py / asgi.py
├── templates/core/
│   ├── base.html                 # Base layout (sidebar nav)
│   ├── dashboard.html
│   ├── phase1.html               # Data Collection
│   ├── phase2.html               # Data Cleaning
│   ├── phase3.html               # Data Analysis
│   └── phase4.html               # Reporting
├── static/images/
│   └── logo.svg                  # RetailIQ logo
├── media/
├── retail_data.csv               # 1500+ transaction records
├── db.sqlite3                    # Pre-populated database
└── manage.py
```

---

## Data Model

| Field | Type | Description |
|-------|------|-------------|
| `transaction_id` | Integer | Unique transaction ID |
| `transaction_time` | DateTime | Timestamp of purchase |
| `item_code` | Char(20) | Product code (e.g. IT009) |
| `item_description` | Char(200) | Product name |
| `number_of_items_purchased` | Integer | Quantity |
| `cost_per_item` | Float | Unit price |
| `country` | Char(100) | Country of sale |

Derived property: `total_sales_value = number_of_items_purchased × cost_per_item`

---

## Screenshots

> *Screenshots coming soon — run the project locally to explore the interactive dashboards.*

---

## License

This project is licensed under the MIT License.

---

<p align="center">
  Made with ❤️ using Django & Plotly
</p>
