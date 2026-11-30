# Hotel booking analysis: what drives cancellations?

Two hotels in Portugal, a city hotel in Lisbon and a resort in the Algarve, lose **37% of their bookings to cancellation**. This analysis measures how big the problem is, finds which booking characteristics predict a cancellation, and turns that into recommendations the hotels can act on.

**Notebook:** [`hotel_booking_analysis.ipynb`](hotel_booking_analysis.ipynb) · **Tools:** Python, pandas, matplotlib, seaborn

![Cancellation rate by lead time](images/03-rate-by-lead-time.png)

## Key findings

1. **37.1% of bookings are cancelled** (44,198 of 119,208): 41.8% at the city hotel and 27.8% at the resort.
2. **Lead time is the strongest driver.** 9.6% of bookings made within a week are cancelled, rising to 55.5% at 6–12 months and 67.7% beyond a year.
3. **Channel matters.**
   - Groups cancel 61.1% of the time.
   - Online travel agents cancel 36.8%, but as the largest segment they account for 47% of all cancellations.
   - Direct (15.4%) and corporate (18.8%) bookings are the most reliable.
4. **The near-100% cancellation of non-refundable bookings is a recording pattern, not deposit behaviour.** 97% of them come from groups or tour operators, 97% from Portugal, and they are booked 213 days ahead on average.
5. **Price is not the driver.** Cancelled bookings average €104.9 a night against €100.2 for kept ones, and in July to September the kept bookings are the pricier ones.
6. **Domestic bookings cancel most:** 56.7% for Portugal, against 17–37% for the next nine source countries. Cancellation is also highest for spring and summer arrivals.
7. **Commitment signals work.**
   - Repeat guests cancel 14.7% of the time, against 37.8% for first-timers.
   - Guests with at least one special request cancel 21.8%, against 47.8% for those with none.

| By market segment | By arrival month |
|---|---|
| ![Cancellation rate by segment](images/04-rate-by-segment.png) | ![Seasonality](images/05-seasonality.png) |

| Price: kept vs cancelled | Largest source countries |
|---|---|
| ![ADR by arrival month](images/06-adr-by-month.png) | ![Rate by country](images/07-rate-by-country.png) |

## Recommendations

- **Long-lead bookings:** reconfirm them about 30 days before arrival, and stage deposits for bookings made more than 90 days out.
- **Groups and tour operators:** put release dates and attrition terms into their contracts, and audit how non-refundable group blocks are recorded.
- **Overbooking:** set levels by lead time and segment rather than one hotel-wide figure.
- **Direct and repeat business:** grow it with loyalty offers and direct-booking benefits, and invite special requests at booking as a low-cost commitment nudge.

## Method

1. **Clean:**
   - drop `company` (94% missing) and `agent` (IDs only)
   - treat missing children as 0 and missing country as *Unknown*
   - remove one negative and one 5,400 average daily rate (ADR), plus 180 bookings with no guests
   - 182 rows removed in total
2. **Measure:** cancellation *rates* rather than counts, so large segments and countries don't dominate the picture.
3. **Seasonality and price:** analysed by **arrival month**, the month guests were due to stay, not the date a booking's status changed.

### Refined in 2026

This is a reworked version of my 2023 analysis. Three conclusions changed once the method was fixed:
- **Months:** the original grouped bookings by the date their status changed, not the arrival month.
- **Price:** it summed ADR rather than averaging it, which made price look like a driver. It isn't.
- **Countries:** it counted cancellations instead of rating them, so Portugal simply dominated the pie.

The refresh also adds lead time, deposit type and guest signals, and takes the fictional personal-data columns out of the published data.

## Run it

```
pip install -r requirements.txt
jupyter notebook hotel_booking_analysis.ipynb
```

The data is in `data/hotel_bookings.csv.gz` (1.1 MB) and pandas reads it directly.

## Data and licence

**Data:** Antonio, N., de Almeida, A. and Nunes, L. (2019). *Hotel booking demand datasets.* Data in Brief, 22, 41–49. [doi:10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126). Licensed CC BY 4.0. The copy here leaves out four fictional personal-data columns (name, email, phone number, card) that a public Kaggle version adds.

**Code:** MIT.
