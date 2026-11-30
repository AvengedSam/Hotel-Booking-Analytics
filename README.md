# Hotel bookings: what makes guests cancel?

Two hotels in Portugal, a city hotel in Lisbon and a resort in the Algarve, lose 37% of their bookings to cancellations. I wanted to see how big the problem really is, which kinds of bookings cancel, and what the hotels could do about it.

Notebook: [`hotel_booking_analysis.ipynb`](hotel_booking_analysis.ipynb). Power BI: [`powerbi/Hotel Bookings.pbip`](powerbi/). Built with Python, pandas, matplotlib and Power BI (TMDL, PBIR).

![Power BI report: overview scorecard](images/08-report-overview.png)

## What I found

1. 37.1% of bookings are cancelled (44,198 of 119,208): 41.8% at the city hotel and 27.8% at the resort.
2. Lead time matters most. 9.6% of bookings made within a week are cancelled. That rises to 55.5% for bookings made 6 to 12 months ahead and 67.7% beyond a year.
3. The channel matters too. Groups cancel 61.1% of the time. Online travel agents cancel 36.8%, but because they are the biggest segment they account for 47% of all cancellations. Direct (15.4%) and corporate (18.8%) bookings are the most reliable.
4. Non-refundable bookings cancel almost 100% of the time, which makes no sense as guest behaviour. It looks like a recording pattern: 97% of them come from groups or tour operators, 97% from Portugal, and they're booked 213 days ahead on average.
5. Price doesn't drive it. Cancelled bookings average €104.9 a night against €100.2 for kept ones, and from July to September the kept bookings are actually the pricier ones.
6. Domestic bookings cancel most: 56.7% for Portugal against 17 to 37% for the next nine source countries. Spring and summer arrivals cancel more than winter ones.
7. Guests who commit in small ways come. Repeat guests cancel 14.7% of the time against 37.8% for first-timers, and guests who make at least one special request cancel 21.8% against 47.8% for those who make none.

| By lead time | By market segment |
|---|---|
| ![Cancellation rate by lead time](images/03-rate-by-lead-time.png) | ![Cancellation rate by segment](images/04-rate-by-segment.png) |

| By arrival month | Price: kept vs cancelled |
|---|---|
| ![Seasonality](images/05-seasonality.png) | ![ADR by arrival month](images/06-adr-by-month.png) |

| Largest source countries | By hotel |
|---|---|
| ![Rate by country](images/07-rate-by-country.png) | ![Rate by hotel](images/02-rate-by-hotel.png) |

## What I'd recommend

- Reconfirm long-lead bookings about 30 days before arrival, and take deposits in stages for bookings made more than 90 days out.
- Put release dates and attrition terms into group and tour operator contracts, and check how non-refundable group blocks are being recorded.
- Set overbooking by lead time and segment rather than one figure for the whole hotel.
- Grow direct and repeat business with loyalty offers and direct-booking perks, and invite special requests at booking. It costs nothing and those guests turn up.

## Power BI report

[`powerbi/Hotel Bookings.pbip`](powerbi/) is a Power BI project (TMDL model, PBIR report) with four pages: Overview scorecard, Cancellation drivers, Seasonality and price, and Guests and markets.

[`scripts/build_star.py`](scripts/build_star.py) applies the same cleaning as the notebook and writes one booking fact and 11 dimensions to `star/`, joined on whole-number keys. Tests check that every key resolves and that the totals match the notebook.

The data runs from July 2015 to August 2017, so the change chips on the overview compare January to August 2017 with the same months of 2016. That's the only like-for-like window in the data. In the tables, each market segment or country is compared with the average of everything shown (`ALLSELECTED`), so the chips stay right under any slicer.

The layout has a dark teal sidebar with a page navigator, a live bookings count and slicers in the header, KPI cards with coloured top rules, and white cards with thin borders. A `DataRoot` parameter points at `star/` on GitHub and Power Query unzips the fact file, so the report refreshes with no gateway.

| Cancellation drivers | Seasonality and price | Guests and markets |
|---|---|---|
| ![Cancellation drivers page](images/09-report-drivers.png) | ![Seasonality and price page](images/10-report-season.png) | ![Guests and markets page](images/11-report-guests.png) |

Every push runs the star-schema tests and Microsoft's Best Practice Analyzer rules on the model in GitHub Actions.

## How I cleaned the data

- Dropped `company` (94% missing) and `agent` (just IDs).
- Treated missing children as 0 and missing country as Unknown.
- Removed one negative and one 5,400 average daily rate, plus 180 bookings with no guests at all. 182 rows in total.
- Measured cancellation rates rather than counts, so big segments and countries don't drown out everything else.
- Looked at seasonality and price by arrival month (when guests were due to stay), not by the date a booking's status changed.

## What I changed in 2026

This is a rework of my 2023 analysis. Three conclusions changed once I fixed the method:

- The old version grouped bookings by the date their status changed, not the arrival month, so the seasonality was wrong.
- It summed the daily rate instead of averaging it, which made price look like a driver. It isn't.
- It counted cancellations by country instead of rating them, so Portugal simply dominated the pie.

I also added lead time, deposit type and the guest signals, took the made-up personal-data columns out of the published data, and added the star schema and Power BI report.

## Run it

```
pip install -r requirements.txt
jupyter notebook hotel_booking_analysis.ipynb
```

The data is in `data/hotel_bookings.csv.gz` (1.1 MB) and pandas reads it as it is. To rebuild the star schema for Power BI, run `python scripts/build_star.py`, then open `powerbi/Hotel Bookings.pbip` in Power BI Desktop. To work offline, run `python -m http.server 8766 --directory star` and set the `DataRoot` parameter to `http://localhost:8766/`.

## Data and licence

Data: Antonio, N., de Almeida, A. and Nunes, L. (2019). *Hotel booking demand datasets.* Data in Brief, 22, 41-49. [doi:10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126). Licensed CC BY 4.0. My copy leaves out four made-up personal-data columns (name, email, phone number, card) that a public Kaggle version adds.

Country names come from the operating system's ISO 3166 region list, with five codes named by hand (`data/country_names.csv`).

Code: MIT.
