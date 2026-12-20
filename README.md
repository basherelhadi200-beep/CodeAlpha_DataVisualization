# CodeAlpha Data Analytics Internship - Task 3: Data Visualization

## Overview
An interactive dashboard that presents the main findings from the 1,000-book dataset collected in Task 1 and explored in Task 2. The dashboard has 6 headline indicators and 6 charts, all built with Python.

![Dashboard](dashboard.png)

## Files
| File | Description |
|------|-------------|
| `dashboard.py` | Script that builds the dashboard (pandas, plotly, matplotlib) |
| `dashboard.html` | Interactive dashboard. Download it and open it in a browser, then hover over the charts to see exact values |
| `dashboard.png` | Static picture of the dashboard |
| `books_dataset.csv` | Dataset from Task 1 |

## What the dashboard shows
**Headline indicators:** 1,000 books, average price 35.07 GBP, median price 35.98 GBP, average rating 2.92 / 5, 50 categories, 100% in stock.

**Charts**
1. **Price distribution** - prices range from 10.00 to 59.99 GBP and are spread fairly evenly.
2. **Books per star rating** - the five rating groups are close in size (179 to 226 books each).
3. **Top 10 categories by number of books** - Nonfiction (110), Sequential Art (75) and Fiction (65) lead. The generic categories "Default" and "Add a comment" are excluded because they are site placeholders, not genres.
4. **Average price by category** - categories with at least 10 books, compared with the average of all books. Travel (39.79 GBP) and Fantasy (39.59 GBP) are among the most expensive.
5. **Price by star rating** - price and rating are practically unrelated (Spearman correlation = 0.03).
6. **Books by price band and rating** - a heatmap showing how many books fall in each price band and rating.

## Design choices
- One main color for magnitudes (bars), so the eye is not distracted by decoration.
- Value labels on the bars, and a reference line for the overall average price.
- Hover tooltips for exact values.

## How to Run
```bash
pip install pandas plotly matplotlib scipy
python dashboard.py
```
Keep `books_dataset.csv` in the same folder. The script creates `dashboard.html` and `dashboard.png`.

## Tools Used
Python, pandas, Plotly, Matplotlib, SciPy

---
Built as part of the CodeAlpha Data Analytics Internship.
