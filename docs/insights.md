# Insights: what the Skytrax reviews say about British Airways

This page lists the main findings from the project's data. It answers one question: **why do passengers recommend British Airways (BA) about half as often as the best airlines, and what should BA fix first?**

- Full reasoning, with every table and the decisions for leadership: [british-airways-report.pdf](british-airways-report.pdf).
- To explore the numbers with your own filters, run the [Streamlit dashboard](../dashboard/).

**About the data.** Skytrax is a public site where passengers review airlines. This project loads about 149,000 airline reviews, cleans them with dbt, and models them as a star schema. Each review has a yes/no "would recommend", a cabin, a traveller type, the date flown, and 1 to 5 star ratings for up to six service areas. Reviewers choose to write, so the results show where to look, not exact truth. All figures below are for flights from 2023 onwards.

**Groups compared.** *BA*; *European peers* (Aer Lingus, Air France, Finnair, Iberia, KLM, Lufthansa, Swiss, Virgin Atlantic); *Global leaders* (Qatar, Singapore, Cathay).

---

## 1. BA's recommend rate is 28%, against 59% for the global leaders

![Recommend rate: BA vs European peers vs Global leaders](images/insight_1_position.png)

| Group | Reviews | Would recommend |
|---|---|---|
| Global leaders | 1,024 | 59.1% |
| British Airways | 561 | 27.8% |
| European peers | 1,637 | 25.2% |

- **So what:** the problem belongs to the traditional European group, not to BA alone. BA is level with its peers (a 2.6-point difference is within noise) and 31 points behind the leaders.
- **Caveat:** the benchmark is three airlines chosen by the analyst. The size of the gap depends on that choice.
- **Where to see it:** dashboard *Overview*; table `rpt_recommend_cube`.

## 2. The gap is in every cabin and is not caused by who flies BA

![Recommend rate by cabin](images/insight_2_cabins.png)

BA trails the leaders by 34 points in Economy (18% vs 52%), by 38 in Premium Economy and by 27 in Business. Giving the leaders BA's cabin mix would move their rate from 59.1% to 59.5%.

- **So what:** fixing one cabin will not close the gap. Economy is 57% of BA's reviews and has the lowest score, so it carries the most weight.
- **Caveat:** BA has only 43 Premium Economy and 14 First Class reviews, so read those two cabins loosely.
- **Where to see it:** dashboard *Cabins*.

## 3. Ground service decides whether passengers say yes; entertainment barely does

![Which service area decides the recommendation](images/insight_3_drivers.png)

Passengers who rate ground service 1 star recommend the airline 4% of the time, and at 5 stars 78%. For in-flight entertainment the move is 31% to 38%. In a regression across 26,646 reviews, ground service explains about **46%** of BA's 31-point gap, food and drink 20%, wifi 13%, seats 12%, cabin staff 9%, entertainment 0%. Entertainment has the second-largest star gap (BA 2.66 vs leaders 3.87), which is why star gaps alone mislead.

- **So what:** fix ground service first, review food and drink second, and do not fund entertainment to raise recommendations.
- **Caveat:** this is association, not proven cause. Delays and cancellations could lower both the ground-service stars and willingness to recommend. Check operational data (baggage, punctuality, connections) before spending.
- **Where to see it:** dashboard *Drivers* heatmap; table `rpt_driver_cube`. The regression is computed outside the dashboard.

## 4. The ground-service gap is system-wide, so it cannot be fixed by targeting one group

![BA vs leaders on each service area](images/insight_4_services.png)

BA scores 1 to 1.5 stars below the leaders on ground service in every cabin and every traveller type with enough reviews (Economy -1.27, Business class -1.10, business travellers -1.49, family -1.15, couples -1.02, solo -0.97). Ground service also fell after Covid at BA (2.84 to 2.35 stars) and at European peers (3.00 to 2.32) while the leaders held (3.73 to 3.49).

- **So what:** the investigation should cover BA's whole ground operation.
- **Caveat:** airline reviews carry no airport or route detail, so they cannot show *where* the problem happens. BA's airport reviews are the natural next layer.
- **Where to see it:** dashboard *Services*, with the Cabin and Traveller filters; table `rpt_service_cube`.

---

## What to do with this

1. Investigate ground service using BA's internal operational data (upper-bound gain if half the gap closes: about +7 points of recommend rate).
2. Review food and drink, including lounge catering (about +3 points).
3. Do not spend on entertainment to raise recommendations.
4. Re-run the analysis when 2026 is a full year of reviews. BA has only 90 reviews for 2025, which is too few to confirm any recovery.

These gains are upper bounds, not forecasts. See the PDF report for the assumptions.

## Limits of the data

- Reviewers are self-selected and may not represent all passengers.
- Only 31% of BA reviews rate all six service areas (wifi: 39%, entertainment: 52%).
- Dates use the date flown; reviews without one are excluded.
- The analysis compares airlines, not routes or airports.
