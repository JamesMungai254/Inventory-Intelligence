# Inventory Intelligence – Streamlit BI App

## Features
- Inventory overview KPIs
- Warehouse analytics
- Product and category analysis
- Supplier analysis
- Restocking analysis
- Rule-based business insights
- Interactive filters and charts
- CSV upload, data quality checks and filtered CSV export

## 1. Prepare your data
Save your inventory data as a CSV file with these columns:

`Product ID, Product Name, Category, Warehouse, Location, Quantity, Price, Supplier, Status, Last Restocked`

Use dates such as `2026-12-01` for `Last Restocked`.

## 2. Install
Create and activate a virtual environment, then run:

```bash
python -m venv venv
```

Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/macOS:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## 3. Run
```bash
streamlit run app.py
```

Upload your CSV using the sidebar.

## Notes on interpretation
- Inventory Value is calculated as `Quantity × Price`. This assumes `Price` is the appropriate unit valuation. If it is selling price rather than purchase cost, label the metric accordingly.
- Low-stock and moderate-stock thresholds are adjustable in the sidebar and are examples. Real thresholds should be based on product-specific reorder levels and demand.
- The app counts distinct Product IDs for product counts. If the same Product ID is repeated across warehouses, the product count remains distinct while quantities are summed.
- Supplier inventory analysis is not a supplier reliability score.
- Restocking age is not the same as demand or stock turnover.
- This dataset is a current inventory snapshot. It is suitable for descriptive and diagnostic BI, but not enough by itself for reliable sales, profit, ROI, demand forecasting or stockout prediction.

## Recommended data additions for forecasting
Add transaction date, units sold, opening/closing stock, purchase orders, purchase cost, supplier lead time, reorder point and stockout history. Keep regular dated snapshots or sales transactions so that a model can learn patterns over time.
