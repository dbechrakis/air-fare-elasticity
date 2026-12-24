# Air Fare Elasticity: method, limits and how to run it

The short version is in the [README](README.md). The predictions are in [PREDICTIONS.md](PREDICTIONS.md).

## What the numbers mean

- **The reason for the change matters more than the statistics.** A rival that arrives or leaves also moves seats and flights, so its number is not a pure price effect.
- **For a fare change on flights that keep running, use the first row, and treat it as a low guess.** Airlines raise fares where demand is strong, and that hides part of the loss.
- **It decides the direction of the money.** At today's numbers, a 5% higher fare changes what the route takes in by +3.5% with the first row and -2.5% with the second.
- **Every method gives a smaller loss today than before 2020.** The last one rests on a single event so far.

This is the response of a whole route. One airline or one travel agency loses more, because its customers can switch.

## The predictions

Five low-cost airlines shut down between 1997 and 2008, and their routes agree: passengers fell by 1.8% to 2.4% for each 1% on the fare. I predicted that Spirit's routes would do the same.

**Three passed and one failed.** Fares rose as expected, and the routes Spirit left earlier, with a loss of 1.46% for each 1%, were nearer to the past shutdowns than to a pure price change. The quarter of the shutdown did not: the loss was 0.99% for each 1%, about half. Spirit still flew for one month of that quarter, so it is not the last word. Six more predictions are about the third and fourth quarter of 2026, which had not been published when they were written.

## How it works

- **Data:** average fare and passengers for every US city pair with at least 10 passengers a day, from the [Department of Transportation](https://data.transportation.gov/d/yj5y-b2ir). It is public domain, and the snapshot used is in `data/`.
- **Comparison:** each route against itself a year before, and against other routes that touch the same two cities in the same quarter. That takes out the season, the pandemic recovery and local demand.
- **Source of the change:** a plain comparison mixes cause and effect, because strong demand raises fares. So the fare change must come from outside the route: the airline's fares on routes that share neither city, a low-cost airline arriving, or one going out of business.
- **What did not work:** fuel price times distance, the usual choice. In first trials it had the wrong sign over long periods and almost no effect on fares between 2004 and 2009, so it is not used.

## Run it

```bash
python -m pip install -r requirements.txt
python -m airfare.history    # estimates on 1997 to 2019, and the prediction
python -m airfare.spirit     # scores the predictions
python -m airfare.explore    # periods, distance and timing
python -m unittest discover -s tests -t .
python scripts/build_site.py # the page, in _site/
```

Add `--check` to the first three to compare with the committed results instead of writing them. `python -m airfare.data` downloads a fresh snapshot.

## Limits

- The table names only the largest and the cheapest airline of a route. A smaller presence is not seen.
- Routes that fall under 10 passengers a day drop out, so the loss after a shutdown is understated.
- The fare is an average over all tickets and does not include bag fees. If a low-cost airline is replaced by one with free bags, the true rise is smaller.
- Passengers on Spirit's routes moved by up to 6% between seasons before the shutdown, so the jump in fares is a clearer signal than the fall in passengers.
- The estimates describe one year. Travellers may adjust more over longer periods.
- Published studies give similar ranges. A review for the airline association IATA uses [1.4 for a single route and 0.8 for a whole country](https://www.iata.org/en/iata-repository/publications/economic-reports/estimating-air-travel-demand-elasticities---by-intervistas).
