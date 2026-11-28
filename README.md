# Rent vs Buy Calculator

A break-even calculator: over how many years does buying beat renting — and does it, for you?

![Rent vs buy break-even](charts/breakeven.png)

## What it does

1. Reads your numbers from `data/inputs.csv` (rent, home price, rates).
2. Simulates buying and renting **month by month** over a horizon you set.
3. Each month, tracks the buyer's equity and the renter's invested savings.
4. Prints the year buying overtakes renting — the **break-even point** — and saves a chart.

## The finding

Buying is not automatically better. The buyer pays closing costs and 6% to sell, and the first years of a mortgage are mostly interest. In the sample inputs (a $400,000 home, 6.5% mortgage, $2,000 rent) **buying does not pull ahead of renting until year 8.** Sell before then and you usually lose money versus renting — even if the house went up.

That break-even year is the whole decision. If you might move in three years, renting is often correct. If you are staying fifteen, buying usually is.

## How to run it

Standard library only:

```bash
python main.py
```

Set the horizon at the top of `main.py` (`YEARS = 15`). A chart saves if `matplotlib` is installed.

## File format

`data/inputs.csv` — one `key,value` row per input:

```
key,value
home_price,400000
monthly_rent,2000
down_payment_pct,10
mortgage_rate_pct,6.5
```

| Key | Meaning |
|---|---|
| `home_price` | purchase price |
| `monthly_rent` | what you'd pay to rent instead |
| `down_payment_pct` | down payment as a % of price |
| `mortgage_rate_pct` | annual mortgage rate |

## What this model ignores

- **Taxes and insurance** on the home (they push break-even later)
- **Maintenance** (roughly 1% of value a year — also pushes it later)
- **Rent increases** (which pull the other way)
- **Local market variation** — your city is not the average

So treat the break-even year as a **floor**, not an exact answer. The model is honest about being simplified; the README says so on purpose.

## Files

```
rent-vs-buy-calculator/
├── README.md
├── main.py
├── charts/
│   └── breakeven.png
└── data/
    └── inputs.csv
```
