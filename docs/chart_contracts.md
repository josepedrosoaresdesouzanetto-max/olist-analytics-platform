# Static analytical figures

Delivery: Matplotlib PNG/SVG assets embedded in the GitHub README, plus an executed EDA notebook. These are actual calculated figures, not Power BI screenshots.

| Figure | Question / takeaway | Grain / fields / sufficiency | Encoding | QA |
|---|---|---|---|---|
| Monthly delivered GMV | How did comparable observed GMV evolve? Peaks are descriptive, not proven seasonality. | mart_executive, month / gmv; Feb 2017–Jul 2018, 18 points | Line with point markers; BRL millions, axis starts at 0 | Monthly ordering, source, partial-period exclusions and no causal caption |
| Delivery and review | Are reported reviews different between on-time and late deliveries? | analysis_cx_groups, mean score and reviewed n; two large observed groups | Two zero-based bars, direct labels and n; score axis 0–5 | Same latest-review rule as headline, eligible delivered population, association caveat |
| Seller concentration | What seller share covers 80% of delivered GMV? | analysis_pareto, cumulative share / seller position; all active sellers | Cumulative line, dashed neutral 80% reference, crossing label | Include crossing seller, 0–100% axes, whole-history scope |

Palette: muted blue #2764B5 and warm ochre #D08039, with dark ink #183153 and neutral grid. Labels, ordering and line styles carry meaning without requiring color discrimination. Figures use no arbitrary scoring or implied causal benchmark. Export width 1800 px, font sizes readable on a GitHub desktop page; examine saved PNG before delivery. The exploratory notebook may use a separate simple trend view with the same source contract.
