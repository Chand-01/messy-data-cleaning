# Data cleaning report

**Sample project - fictional data**

## Result
| | Rows |
|---|---|
| Received | 468 |
| Empty rows removed | 9 |
| Duplicates removed | 39 |
| Clean and ready to use | 407 |
| Need a decision from the owner | 13 |

1348 cells were corrected. Every correction is listed in `change_log.csv` with the old and new value.
Total value of the clean orders: $62,038.00.

## Cells corrected per column
| Column | Cells |
|---|---|
| Order date | 257 |
| Customer | 166 |
| Email | 109 |
| Country | 191 |
| Product | 98 |
| Quantity | 49 |
| Unit price | 153 |
| Total | 131 |
| Status | 194 |

## What was done
- Dates in six formats, including Excel serial numbers, became YYYY-MM-DD. Dates with slashes were read as day/month/year.
- Names, countries, products and statuses now have one spelling each.
- Currency signs and words were removed from prices, so the columns can be summed.
- Missing totals were calculated from quantity x price.
- Repeated orders were removed only when every cleaned value was the same.

## What needs a decision
- 6 x email missing or invalid
- 4 x date missing or impossible
- 3 x quantity missing or not positive

These rows were not guessed. They are in `needs_review.csv` with the reason.
