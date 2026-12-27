# Grocery pricing and brand choice

## Project Overview

A 5% Yoplait discount raises the brand’s modelled sales value by **7.62%** while reducing sales value across the four brands by **0.79%** at fixed purchase volume. This analysis uses 2,412 US grocery purchases to explore why a promotion can help a brand while costing the retailer revenue.

[Power BI report](PricingScenarios.pbit) · [SQL reporting views](report.sql) · [Pricing scenarios](results/scenarios.csv) · [Running the analysis](#running-the-analysis)

![Modelled changes in brand and category sales value for four single-brand discounts](results/pricing.png)

## Business Problem

Should a supermarket discount one brand of yoghurt? A category manager needs to know how many customers would switch brands and how many additional purchases would cover the price cut. The model estimates switching and calculates the break-even volume needed for the promotion.

## Dataset

This independent project uses the US grocery scanner panel from [Jain, Vilcassim and Chintagunta (1994)](https://doi.org/10.1080/07350015.1994.10524547), available as [Ecdat Yogurt](https://vincentarelbundock.github.io/Rdatasets/csv/Ecdat/Yogurt.csv). The [logitr documentation](https://jhelvy.github.io/logitr/reference/yogurt.html) describes approximately two years of shopping by 100 households in Springfield, Missouri.

[choices.csv](choices.csv) contains **2,412 purchase occasions**. Each occasion has four rows, one per brand, including the three alternatives the shopper did not select. The model compares alternatives within each purchase. Treating 9,648 rows as independent purchases would inflate the sample size.

| Field | Definition |
|---|---|
| id, obsID | Anonymous panel household and purchase occasion identifiers |
| alt, brand | Alternative number and brand. The code `weight` denotes Weight Watchers. |
| choice | 1 for the purchased brand, 0 for the other offers |
| price | Brand price in the source's numeric scale, without conversion |
| feat | Newspaper advertising indicator. This is separate from price. |

All 2,412 sets have one selected brand, four positive prices and no missing values. The data record brand choice among these alternatives, with no observation of customers who opted out. Delivery time, stock status, cost and basket size are unavailable.

## Methodology

[model.py](model.py) fits multinomial logit by maximum likelihood using a common price coefficient, a common advertising coefficient and brand constants. Dannon is the reference. Within each occasion, the probability of brand j is proportional to exp(utility_j), where utility_j = brand constant + price coefficient × price + feature coefficient × feat.

| Full-panel estimate | Coefficient | Household-clustered 95% interval |
|---|---:|---:|
| Price | −0.367 | −0.474 to −0.259 |
| Newspaper feature | +0.491 | +0.107 to +0.876 |

Higher prices are associated with lower choice probability. The coefficient is per source price unit. An advertised brand has about 1.63 times its unadvertised odds relative to an unchanged alternative, holding other inputs fixed. Observed prices and advertising were not randomised.

The full-panel log likelihood is −2,656.888. [Tests](test_model.py) compare all five coefficients and log likelihood with the [published logitr fit](https://jhelvy.github.io/logitr/articles/mnl_models.html). The uncertainty calculation here clusters scores by household, uses a 100/99 correction and a t critical value with 99 degrees of freedom.

Validation uses five disjoint groups of 20 households, shuffled with seed 42. Each fold fits on the other 80 households. Predictions are pooled across all held-out occasions. The baseline assigns each brand its purchase share in that fold's training data.

| Method | Log loss ↓ | Top-choice accuracy |
|---|---:|---:|
| Training shares | 1.2116 | 30.97% |
| Multinomial logit | 1.1363 | 50.00% |

Log loss improved by 6.22% and was lower in all five folds. The most common training brand changes by fold, which explains why baseline accuracy differs from the most common brand's full-panel share. Individual household tastes remain difficult to predict.

## Key Findings

### Predicted purchase shares after a 5% price cut

**Read across each row.** Only the named brand cuts its price by 5%. The other three prices, advertising and total purchase volume stay fixed. Bold values show the discounted brand’s share in each separate scenario.

| Brand cutting its price | Dannon | Yoplait | Weight Watchers | Hiland | Total |
|---|---:|---:|---:|---:|---:|
| None (baseline) | 40.22% | 33.91% | 22.93% | 2.94% | 100.00% |
| Dannon | **43.60%** | 32.10% | 21.54% | 2.76% | 100.00% |
| Yoplait | 37.78% | **37.98%** | 21.48% | 2.76% | 100.00% |
| Weight Watchers | 38.84% | 32.84% | **25.49%** | 2.84% | 100.00% |
| Hiland | 40.10% | 33.82% | 22.86% | **3.22%** | 100.00% |

Each row totals 100% before rounding. The displayed shares in the Weight Watchers row add to 100.01% because each value is rounded separately.

When Yoplait alone cuts its price, its predicted share rises from 33.91% to 37.98%. Dannon loses the most share, falling from 40.22% to 37.78%.

[Full scenario results](results/scenarios.csv) include the predicted shares of all four brands for each price change. The model uses all 2,412 purchases after validation. Sales indices compare expected sales value (price × choice probability, summed across purchases) with the unchanged case (100), assuming one unit per purchase.

### Observed purchases and price sensitivity

| Brand | Purchases | Observed share | Own-price elasticity |
|---|---:|---:|---:|
| Dannon | 970 | 40.22% | −1.66 |
| Yoplait | 818 | 33.91% | −2.32 |
| Weight Watchers | 553 | 22.93% | −2.15 |
| Hiland | 71 | 2.94% | −1.77 |

Elasticity is the local percentage response of total predicted brand volume to a 1% proportional price increase. For each brand, average β_price × price × (1 − probability) across occasions using predicted choice probabilities as weights. For larger changes the script recomputes each probability directly.

## Power BI report

Download [PricingScenarios.pbit](PricingScenarios.pbit) using **Download raw file** and open it in Power BI Desktop on Windows. Load the report, then save a local copy as a PBIX. The template includes the query definitions and a snapshot of the SQL results. No database credentials are needed.

1. **Brand choice** compares observed and held-out shares across 2,412 purchases. The elasticity chart shows how the model responds to a small price change at observed prices.
2. **Price scenarios** covers five price shifts per brand. Choose one brand and a shift in percent. The cards default to Yoplait at −5% with cleared filters. Clear the shift to compare all five points on the curves. The table gives the individual scenarios. Advertising, rival prices and purchase volume stay fixed.
3. **Validation** pairs the multinomial model with the training-share baseline for each held-out household group. The cards use the pooled results. The five folds and pooled row overlap, so their purchase counts must never be added together.

For the Yoplait discount, check a **4.07 percentage point** gain in predicted share, **7.62%** growth in brand sales value and a **0.79%** decline in category value. The break-even volume change is 100 × (100 / category sales index − 1) percent. It assumes the scenario's average sales value per purchase holds as volume changes.

## Business Recommendations

Test the discount in a small group of stores against comparable control stores before extending it. Under the model, a 5% Yoplait discount would need about 0.79% more category purchases at the new average price to recover the loss in sales value. A store-level pilot should measure category units, gross margin after supplier funding, switching and sales after the promotion. The panel alone cannot establish the incremental impact.

## Limitations

The model assumes a common response to price and proportional switching among unchanged alternatives (independence of irrelevant alternatives). The [scenario table](results/scenarios.csv) flags the fraction of changed prices outside each brand's observed range. Interpret the scenarios as sensitivity checks. They do not estimate causal uplift, total demand growth or profit, and the results should not be transferred directly to a different retail market.

## Technology Stack

Python 3.12, pandas and NumPy for data preparation, SciPy for estimation, Matplotlib for the comparison chart, SQLite for scenario and holdout comparisons, and Power BI for reporting.

## Running the Analysis

Use Python 3.12. If you already downloaded the ZIP, open a terminal in the extracted project folder and start at the virtual environment step. The bundled data allows offline analysis after dependency installation.

```bash
git clone https://github.com/ayushh-jain/revenue-pricing-optimisation.git
cd revenue-pricing-optimisation
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python model.py
python -m unittest -v
python chart.py
python build_report.py --check
```

[build_report.py](build_report.py) loads the analytical CSVs into SQLite, runs [report.sql](report.sql) and packages the results in Power Query. Desktop refresh reloads this snapshot. To update the report after changing the analysis, install [pbi-tools Core 1.2.0](https://pbi.tools/) and run `python build_report.py` with `pbi-tools.core` on PATH or specify its path with `--compiler`.

`python build_report.py --check` compares the template data with the SQL views and checks the page order, layout bounds and visual field references. These checks run without Power BI Desktop. Rendering and DAX results still need verification in Desktop.

On Windows PowerShell, replace the `source` command with `.\.venv\Scripts\Activate.ps1`. Optionally run `python prepare.py` to download the original wide panel, verify its SHA-256 checksum and rebuild the long CSV.

[Coefficients and intervals](results/coefficients.csv) · [Fold metrics](results/validation.csv) · [Observed and held-out shares](results/shares.csv) · [20 pricing scenarios](results/scenarios.csv)
