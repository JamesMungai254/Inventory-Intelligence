# Inventory Intelligence Dashboard

An interactive inventory analytics application built with **Python, Streamlit, Pandas, and Plotly**. The application helps businesses monitor stock levels, evaluate warehouse performance, analyse product categories, assess supplier inventory, and identify restocking needs using inventory data.

## 1. Project Overview

Managing inventory effectively requires understanding how products move, where stock is held, which items need replenishment, and how inventory is distributed across warehouses.

The Inventory Intelligence Dashboard transforms raw inventory data into interactive visualisations and actionable business insights.

Users can upload their own inventory CSV files, filter records, explore key performance indicators (KPIs), and export filtered datasets for further analysis.

## 2. Key Features

### Inventory Overview
- Total number of products.
- Total inventory quantity.
- Total inventory value.
- Number of out-of-stock products.
- Number of low-stock products.
- Inventory status distribution.

### Warehouse Analytics
- Inventory distribution across warehouses.
- Stock quantities by warehouse.
- Inventory value by warehouse.
- Identification of warehouses with potential stock shortages.

### Product and Category Analysis
- Product distribution by category.
- Inventory quantities across product categories.
- Product inventory valuation.
- Identification of products with low or zero stock.

### Supplier Analysis
- Inventory distribution by supplier.
- Number of products associated with each supplier.
- Inventory quantities and values by supplier.
- Identification of suppliers associated with significant inventory holdings.

### Restocking Analytics
- Analysis of last restocking dates.
- Identification of products that have not been restocked recently.
- Restocking age analysis.
- Filtering products based on restocking periods.

### Business Insights
- Automated observations based on inventory data.
- Identification of low-stock and out-of-stock products.
- Inventory concentration across warehouses and suppliers.
- Highlights of potential inventory management issues.

### Data Explorer
- View uploaded inventory records.
- Search and filter inventory data.
- Inspect data quality issues.
- Export filtered records as CSV files.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development and data processing |
| Streamlit | Interactive dashboard and web interface |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive charts and visualisations |

## 4. Project Structure

```text
inventory_intelligence/
│
├── app.py
├── requirements.txt
├── README.md
│
├── sample_inventory.csv
│
└── venv/
```

## 5. Dataset Requirements

The application accepts inventory datasets in CSV format.

The uploaded dataset should contain the following columns:

| Column | Description |
|---|---|
| Product ID | Unique product identifier |
| Product Name | Name of the product |
| Category | Product category |
| Warehouse | Warehouse where the product is stored |
| Location | Physical or geographical location |
| Quantity | Available stock quantity |
| Price | Product price or valuation amount |
| Supplier | Supplier associated with the product |
| Status | Current inventory status |
| Last Restocked | Date the product was last restocked |

### Inventory Status Categories

The application uses the existing `Status` column in the dataset.

The expected categories are:

- `In Stock`
- `Out of Stock`
- `Low Stock`

Status values are standardised by removing unnecessary spaces and normalising capitalisation.

### Data Preparation

Before uploading your dataset:

1. Ensure the required columns are present.
2. Check that `Quantity` and `Price` contain valid numerical values.
3. Ensure `Last Restocked` contains valid dates.
4. Check for missing values.
5. Confirm that inventory status values are consistent.

## 6. Installation and Setup

### Prerequisites

Install the following:

- Python 3.9 or later.
- Visual Studio Code or another Python IDE.
- Git (optional).

### Step 1: Clone or Download the Project

If using Git:

```bash
git clone <repository-url>
cd inventory_intelligence
```

Alternatively, download and extract the project ZIP file.

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

For Linux and macOS:

```bash
source venv/bin/activate
```

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## 7. Requirements

The application's dependencies are listed in `requirements.txt`:

```text
streamlit
pandas
plotly
numpy
```

Install all dependencies using:

```bash
pip install -r requirements.txt
```

## 8. How to Use the Application

1. Start the Streamlit application.
2. Open the dashboard in your browser.
3. Upload your inventory CSV file using the sidebar.
4. Apply filters to explore specific products, categories, warehouses, or suppliers.
5. Navigate through the dashboard sections.
6. Review inventory KPIs, charts, and automated insights.
7. Export filtered inventory records when required.

## 9. Key Business Metrics

The dashboard uses several inventory performance metrics.

**Total Inventory Quantity**

The sum of available stock quantities across inventory records.

**Inventory Value**

Calculated as:

```python
Inventory Value = Quantity * Price
```

This calculation assumes that `Price` represents the appropriate unit valuation. If it represents selling price, the result is estimated retail inventory value rather than accounting inventory cost.

**Out-of-Stock Products**

Products whose recorded status is `Out of Stock`.

**Low-Stock Products**

Products whose recorded status is `Low Stock`.

**Restocking Age**

The number of days between the last restocking date and the current date.

## 10. Limitations and Future Improvements

The current application focuses on descriptive and diagnostic inventory analytics using uploaded inventory records.

Because it relies on the available dataset, it does not independently establish:

- Actual sales revenue or profit.
- Supplier delivery reliability.
- Product demand trends over time.
- Future stock requirements.
- Actual return on investment (ROI).

These capabilities would require additional data, such as historical sales, purchase orders, supplier lead times, inventory costs, and historical stock records.

### Potential Future Enhancements

- Inventory demand forecasting.
- Predictive stockout detection.
- Automated reorder recommendations.
- Supplier performance evaluation.
- Historical inventory trend analysis.
- Database integration.
- Automated inventory reporting.
- Role-based access and authentication.

## 11. Author

**James Mungai Muhia**

Data Science and Analytics Graduate

GitHub: [JamesMungai254](https://github.com/jamesmungai254)

---

*Inventory Intelligence Dashboard – Turning inventory data into actionable business insights.*