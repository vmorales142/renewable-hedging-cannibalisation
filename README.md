# Hedging under joint price and quantity risk: the cannibalisation effect in Spanish wind power

How much of its output should a renewable producer sell forward when its production is uncertain and moves against the price?

This project extends the classical theory of the competitive firm under uncertainty (Sandmo, 1971; Holthausen, 1979) to **stochastic output**. It then tests the key assumption, a negative price–quantity correlation, on Spanish power-market data from 2023 to 2026.

MSc in Economic Research (UNED), course *Risk and Uncertainty*. Full report: [English](docs/report_en.pdf) · [Spanish, original](docs/report_es.pdf).

## Theory

- **With price risk only:** Holthausen's separation theorem holds, so the production decision is independent of risk preferences.
- **With random output q:** the separation theorem breaks (Losq, 1982). The optimal hedge h\* then depends on risk aversion, on prudence (u‴ > 0) and on Cov(p, q).
- **With Cov(p, q) < 0:** a prudent, risk-averse producer should hedge **less than its expected output** (h\* < E[q]). Over-hedging forces it to buy back power on the spot market exactly when it produces nothing and prices are highest, which is profile risk.

## Empirical test

Daily data:
- Spanish day-ahead prices from [OMIE](https://www.omie.es);
- peninsular wind generation from the [Red Eléctrica (REE) API](https://www.ree.es/en/apidatos).

| Year | Correlation wind output vs price (ρ) | Average price (€/MWh) |
|---|---|---|
| 2023 | −0.605 | 87.10 |
| 2024 | −0.435 | 63.03 |
| 2025 | −0.189 | 65.17 |
| 2026 (YTD) | −0.200 | 44.61 |

**What the results show**
- **The cannibalisation effect is strong.** High wind output pushes down its own selling price (ρ = −0.61 in 2023).
- **The weaker correlation since then is not good news.** It reflects a 48% collapse in the price level, which leaves less room for further falls on windy days.

![Cannibalisation scatter](results/figures/scatter_canibalizacion_diario.png)
![Multi-year evolution](results/figures/evolucion_canibalizacion_multianual.png)

## How to run

```bash
pip install -r requirements.txt
cd src
python download.py   # downloads daily OMIE marginal price files (2023 to today)
python join.py       # merges them into datos_mercado_omie.csv
python analysis.py   # pulls wind generation from the REE API and computes correlations and figures
```

## Structure

```
src/        download.py, join.py, analysis.py
results/    figures used in the report
docs/       full report in English (report_en.pdf) and the original in Spanish (report_es.pdf)
```

Raw OMIE files are not included (about 200 MB); `download.py` regenerates them. Code comments are in Spanish, as submitted for the course.
