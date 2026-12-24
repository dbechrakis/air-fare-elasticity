# Air Fare Elasticity

[![Checks](https://github.com/dbechrakis/air-fare-elasticity/actions/workflows/checks.yml/badge.svg)](https://github.com/dbechrakis/air-fare-elasticity/actions/workflows/checks.yml)

**How many passengers does an air route lose when its fare goes up?** Thirty years of public US data, three ways to answer, and predictions about Spirit Airlines that were written before the result was read.

**[Open the interactive page](https://dbechrakis.github.io/air-fare-elasticity/)** · [Predictions](PREDICTIONS.md) · [Method and limits](DETAILS.md)

[![Fares and passengers on Spirit's routes, before and after it stopped flying](docs/page.png)](https://dbechrakis.github.io/air-fare-elasticity/)

## The answer

Spirit stopped flying on 2 May 2026. On the 91 routes it still led or undercut, fares rose **10%** and passengers fell **7%** that quarter, against other routes from the same cities.

Percent of passengers lost for a 1% higher fare, with 95% intervals:

| Why the fare changed | 1997 to 2019 | 2023 to 2026 |
|---|---:|---:|
| An airline changes its fares across its network | 0.63 (0.54 to 0.72) | 0.30 (0.20 to 0.39) |
| A low-cost airline arrives | 1.93 (1.84 to 2.03) | 1.51 (1.38 to 1.64) |
| A low-cost airline shuts down | 1.99 (1.73 to 2.25) | 0.99 (0.80 to 1.19) |

- **Why the fare changed matters most.** An airline that arrives or leaves also moves seats and flights, so those rows are not a pure price effect.
- **It decides the direction of the money.** Today a 5% higher fare brings the route 3.5% more with the first row, and 2.5% less with the second.
- **Travellers react less than before 2020,** by every method. The last row rests on a single event so far.

## The predictions

Five low-cost airlines shut down between 1997 and 2008. I predicted that Spirit's routes would react the same way. **Three passed and one failed:** in the quarter of the shutdown the loss was about half of what the past suggested. Spirit still flew for one month of that quarter, so this is not the last word. Six more predictions, for the second half of 2026, are already written and wait for the data.

## How it works

- **Data:** average fare and passengers for every US city pair with at least 10 passengers a day, from the [Department of Transportation](https://data.transportation.gov/d/yj5y-b2ir).
- **Comparison:** each route against itself a year before, and against other routes from the same two cities in the same quarter.
- **Cause and effect:** strong demand raises fares, so a plain comparison misleads. Only fare changes that come from outside the route are used.

## Run it

```bash
python -m pip install -r requirements.txt
python -m airfare.history --check    # past shutdowns and the prediction
python -m airfare.spirit --check     # scores the predictions
python scripts/build_site.py         # the page, in _site/
```

## Limits

- **This is a whole route, not one company.** An airline or an agency loses more, because its customers can switch.
- **The first row is probably too low.** Airlines raise fares where demand is strong, and that hides part of the loss.
- **Passengers moved by up to 6% between seasons** before the shutdown, so the jump in fares is the clearer signal.

The rest are in [DETAILS.md](DETAILS.md#limits). Related: [Missed-connection pricing](https://github.com/dbechrakis/missed-connection-pricing) asks what an agency should charge for a risk.

Built by [Dimitris Bechrakis](https://github.com/dbechrakis) · [MIT licence](LICENSE)
