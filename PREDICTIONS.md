# What should happen on the routes Spirit left

Written on 23 December 2026 and pushed before `airfare/spirit.py` was run for the first time. The first two windows are already published, so for them the order rests on the commit history. The last two are the stronger test: the US Department of Transportation had not published any quarter after 2026Q2 when this was written.

## What had been seen

- All estimates on 1997 to 2019, in `results/history.json`.
- In early trials, three estimates over all routes for 2023 to 2026: the plain one (-0.91), the one from network prices (-0.26) and a first version of the one from low-cost entries (-1.61). They contain Spirit's routes but do not separate them.
- On how many routes Spirit was the largest or the cheapest airline in each quarter. Not the fares or passengers on them.

## The question

Two numbers from history disagree. When an airline changes its fares across its network, a 1% higher fare goes with **0.63%** fewer passengers. When a low-cost airline shuts down, passengers fall by **1.93%** for each 1% the fare rises, because seats and flights disappear too. Spirit stopped flying on 2 May 2026. Which number describes its routes?

## Definitions

- **Spirit's routes:** city pairs where it was the largest or the cheapest airline in the same quarter a year before. The table names only those two.
- **Change:** against the same quarter a year before, compared with other routes that touch the same cities in the same quarter.
- **Midpoint:** -1.28, halfway between -0.63 and -1.93. Below it, the outcome is nearer to the shutdowns.

## Predictions

The intervals are for one new event, at 90%. They come from the four past shutdowns with at least 50 affected route-quarters.

| | Window | Prediction | Passes when |
|---|---|---|---|
| A1 | Routes Spirit left while still flying, 2023Q1 to 2026Q1 | The fare rose | Relative fare change above 0 |
| A2 | Same | The shutdown number fits better | Elasticity below -1.28 |
| B1 | 2026Q2, one month of three still flown | The fare rose | Relative fare change above 0 |
| B2 | Same | The shutdown number fits better | Elasticity below -1.28 |
| C1 | **2026Q3, not published yet** | The fare rose by about 0.12 in logs | Between -0.02 and 0.26, and above 0 |
| C2 | Same | Passengers fell by about 0.23 in logs | Between -0.45 and 0.00 |
| C3 | Same | The shutdown number fits better | Elasticity below -1.28 |
| D1 to D3 | **2026Q4, not published yet** | As C1 to C3 | As C1 to C3 |

## What I expect to be hard

- **A2 is the weakest.** Spirit chose which routes to leave, and it may have left those where demand was already falling. That would push the number further from zero for a reason that has nothing to do with fares.
- **B1 and B2 are diluted.** Spirit still flew in April.
- **The intervals of C1 and C2 are wide,** because four past events say little about how much events differ. C3 is the test that can fail.
- Spirit had been cutting routes since 2024, so on some of the routes in windows C and D it had already left before May.

## Not allowed after the read

Changing the routes, the windows, the comparison or the rules. If a bug is found, the numbers before and after the fix are both reported here.

---

# Scores

Added after the first run, on the same day. Everything above this line is as it was pushed.

| | Outcome | |
|---|---|---|
| A1 | Fare change +0.036 | Passed |
| A2 | Elasticity -1.46, interval -1.77 to -1.15 | Passed |
| B1 | Fare change +0.090 | Passed |
| B2 | Elasticity -0.99, interval -1.19 to -0.80 | **Failed** |
| C, D | Not published yet | Open |

The interval of A2 crosses the midpoint, so that pass is not a clear one. The first run stopped with an error while saving, before it showed any number. The fix turned a NumPy true or false into a plain one and changed no calculation.
