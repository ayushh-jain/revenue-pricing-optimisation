# Grocery pricing and brand choice

## Project Overview

A 5% Yoplait discount raises the brand’s modelled sales value by **7.62%** while reducing sales value across the four brands by **0.79%** at fixed purchase volume. This analysis uses 2,412 US grocery purchases to explore why a promotion can help a brand while costing the retailer revenue.

[Dashboard preview](#dashboard) · [Pricing scenarios](results/scenarios.csv) · [Running the analysis](#running-the-analysis)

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

Dannon accounts for 40.22% of purchases. Yoplait has the largest estimated response to a price rise. Its predicted share increases from 33.91% to 37.98% under a 5% discount.

After evaluation, the model is refitted on all purchases. Each scenario changes one brand's price across the panel and holds the other prices and advertising fixed. Indices compare total expected price multiplied by choice probability against the unchanged case (100), assuming one unit per purchase.

| Brand | Purchases | Share | Own-price elasticity | Share after 5% cut |
|---|---:|---:|---:|---:|
| Dannon | 970 | 40.22% | −1.66 | 43.60% |
| Yoplait | 818 | 33.91% | −2.32 | 37.98% |
| Weight Watchers | 553 | 22.93% | −2.15 | 25.49% |
| Hiland | 71 | 2.94% | −1.77 | 3.22% |

Elasticity is the local percentage response of total predicted brand volume to a 1% proportional price increase. For each brand, average β_price × price × (1 − probability) across occasions using predicted choice probabilities as weights. For larger changes the script recomputes each probability directly.

## Dashboard

Open [dashboard.html](dashboard.html) on GitHub, choose **Download raw file** and open the saved file in a browser. It works offline with no installation. Use the full-screen button and the left and right arrow keys to switch views. Export CSV saves the current view's underlying numbers, including all five price points for the selected brand in the simulator.

![Dashboard overview with observed brand shares and modelled price sensitivity](results/overview.png)

### Explore the results

1. [Overview](results/overview.png) · Dannon leads by observed purchases. Yoplait has the largest estimated percentage response to a price change. A brand's size alone is a poor guide to its price sensitivity.
2. [Price simulator](results/simulator.png) · Select Yoplait and −5%. Its predicted share gains 4.07 percentage points, partly at Dannon's expense. Check the 0% baseline, then compare the effect of the same discount on Dannon. Each simulation changes one brand's prices while holding advertising and competing prices fixed.
3. [Model checks](results/validation.png) · The model improves log loss across all five held-out groups and correctly predicts half the purchases. Without a no-purchase option, the model cannot measure new demand.

The three linked images are 16:9 snapshots ready for presentations. The simulator shows five tested points per brand. Lines connect these points for readability. The break-even percentage uses 100 × (100 / category sales index − 1), assuming the new average sales value per purchase holds.

## Business Recommendations

Test the discount in a small group of stores against comparable control stores before extending it. Under the model, a 5% Yoplait discount would need about 0.79% more category purchases at the new average price to recover the loss in sales value. A store-level pilot should measure category units, gross margin after supplier funding, switching and sales after the promotion. The panel alone cannot establish the incremental impact.

## Limitations

The model assumes a common response to price and proportional switching among unchanged alternatives (independence of irrelevant alternatives). The [scenario table](results/scenarios.csv) flags the fraction of changed prices outside each brand's observed range. Interpret the scenarios as sensitivity checks. They do not estimate causal uplift, total demand growth or profit, and the results should not be transferred directly to a different retail market.

## Technology Stack

Python 3.12, pandas and NumPy for data preparation, SciPy for estimation, Matplotlib for the comparison chart, and HTML, CSS and JavaScript for the offline dashboard.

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
python dashboard.py
```

The last command bundles the model outputs into a standalone dashboard using [template.html](template.html). The PNG snapshots capture this release and can be refreshed by taking full-screen screenshots of each view at a 16:9 resolution.

On Windows PowerShell, replace the `source` command with `.\.venv\Scripts\Activate.ps1`. Optionally run `python prepare.py` to download the original wide panel, verify its SHA-256 checksum and rebuild the long CSV.

[Coefficients and intervals](results/coefficients.csv) · [Fold metrics](results/validation.csv) · [Observed and held-out shares](results/shares.csv) · [20 pricing scenarios](results/scenarios.csv)
