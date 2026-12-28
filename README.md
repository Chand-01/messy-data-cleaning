# Messy data cleaning

**Sample project - fictional data**

![Cover](images/cover.png)

An order export with repeated rows, six date formats, mixed spellings and numbers stored as text, turned into a clean table. The cleaning script uses only the Python standard library.

| | Rows |
|---|---|
| Received | 468 |
| Empty or repeated rows removed | 48 |
| Clean | 407 |
| Sent back for a decision | 13 |

The rule: fix what has one certain answer, never guess the rest, and log every change.

- [Short written report](output/REPORT.md)
- [Workbook with before, after and change log](Data_Cleaning_Before_After.xlsx)
- [Cleaned file](output/cleaned_orders.csv), [rows to review](output/needs_review.csv), [change log](output/change_log.csv)

## Clean a file
```
python clean_orders.py data/messy_orders.csv output
```

## How it was checked
The messy file was made by damaging a clean one. `verify.py` compares the result with the original values: all 4,070 cleaned cells match, and the 13 rows sent for review are exactly the damaged ones.

## Screenshots
![Before](images/2_before.png)

![After](images/3_after.png)

![Summary](images/1_summary.png)

![Needs review](images/4_needs_review.png)

## Run it yourself
Requires Python 3.10 or newer.

```
pip install -r requirements.txt
python generate_data.py
python build_workbook.py
```

Open the new workbook once in Excel and save it, so the formulas are calculated. Then run `python verify.py`: it recomputes the results from the CSV files without using the workbook formulas and compares them.

`sheet_kit.py` holds the shared layout, `generate_data.py` makes the fictional data, `build_workbook.py` writes the workbook, `verify.py` checks it.

---
Made by Mahmudul Alam, Data, Excel & Automation Specialist | Web Developer. More samples: [portfolio](https://github.com/Chand-01/portfolio)
