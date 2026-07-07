# 📦 Inventory Management Dashboard

An interactive Inventory Management Dashboard built with **Streamlit**, **Plotly**,
and **TextBlob** (for supplier feedback sentiment analysis).

## Features

- KPI cards: total products, total units, total stock value, low stock, out of stock
- Plotly charts: stock by category, stock value share, price vs quantity, stock status
- Reorder alert table for low/out-of-stock items
- Supplier feedback sentiment analysis using TextBlob (polarity + subjectivity)
- Sidebar filters: category, supplier, stock status, product search
- Expandable full data table

## Project Structure

```
inventory_dashboard/
│
├── app.py                     # Main Streamlit application
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── data/
│   └── inventory_data.csv     # Sample inventory dataset
│
└── utils/
    ├── __init__.py
    └── sentiment.py           # TextBlob sentiment analysis helper functions
```

## Prerequisites

- Python 3.9 or higher installed
- VS Code (with the Python extension installed)

## Step-by-Step Setup (VS Code)

1. **Unzip** the downloaded project and open the `inventory_dashboard` folder in VS Code:
   `File > Open Folder... > inventory_dashboard`

2. **Open a terminal in VS Code**: `Terminal > New Terminal`

3. **Create a virtual environment** (recommended):

   ```bash
   python -m venv venv
   ```

   Activate it:

   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

5. **Download the TextBlob corpora** (required once, for tokenization/POS data):

   ```bash
   python -m textblob.download_corpora
   ```

6. **Run the Streamlit app**:

   ```bash
   streamlit run app.py
   ```

7. **View the dashboard**: Streamlit will automatically open your default browser at:

   ```
   http://localhost:8501
   ```

   If it doesn't open automatically, copy that URL into your browser manually.

8. To **stop the app**, go back to the terminal and press `Ctrl + C`.

## Using Your Own Data

Replace `data/inventory_data.csv` with your own file, keeping the same column names:

| Column             | Description                                  |
|--------------------|-----------------------------------------------|
| product_id         | Unique product identifier                     |
| product_name       | Name of the product                           |
| category           | Product category                              |
| supplier           | Supplier name                                 |
| stock_quantity     | Current quantity in stock                     |
| reorder_level      | Threshold below which stock is "Low Stock"    |
| unit_price         | Price per unit                                |
| last_restocked     | Date last restocked (YYYY-MM-DD)              |
| supplier_feedback  | Free-text feedback about the supplier         |

The app will automatically recompute stock value, stock status, and sentiment scores.

## Troubleshooting

- **`streamlit: command not found`** → Make sure your virtual environment is activated
  and dependencies installed correctly.
- **Port 8501 already in use** → Run `streamlit run app.py --server.port 8502` and open
  `http://localhost:8502` instead.
- **TextBlob errors about missing corpora** → Re-run
  `python -m textblob.download_corpora`.
