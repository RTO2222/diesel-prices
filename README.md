# Diesel prices

Standard diesel (B7) prices at filling stations inside a set search area, cheapest first. Premium diesel is not included.

A GitHub Action refreshes the list every night. Each day's list is kept in [`prices/history/`](prices/history/), and the latest is in [`prices/latest.csv`](prices/latest.csv).

The prices come from the UK Government Fuel Finder feed (The Motor Fuel Price (Open Data) Regulations 2025), read through [fuel-finder.uk](https://www.fuel-finder.uk/). "Price reported" is when the station last sent its price. Prices change often, so check at the pump.

## Latest prices

<!-- PRICES:START -->
_Last checked: 2026-12-09. 30 stations._

| Station | Postcode | Diesel (p/litre) | Brand | Address | Price reported |
|---|---|---|---|---|---|
| Hazel Grove Esso Express | SK7 6DT | 182.9p | Esso | 99 Macclesfield Road, Stockport | 2026-12-08 |
| MFG Morrisons Cheadle Heath | SK3 0RL | 182.9p | Morrisons | Edgeley Road, Edgeley | 2026-12-07 |
| Asda Grosvenor Express Petrol | SK1 3UA | 183.9p | Esso | Wellington New Road, Stockport | 2026-12-01 |
| Asda Hazel Grove Express Petrol | SK7 6AF | 183.9p | BP | Buxton Road, Stockport | 2026-12-07 |
| Asda Stockport Express Petrol | SK2 7NR | 183.9p | Asda | 297-309 Buxton Road, Stockport | 2026-12-07 |
| Sainsburys Hazel Grove | SK7 4AW | 183.9p | Sainsburys | London Road, Hazel Grove, Stockport | 2026-12-05 |
| Asda Great Moor Express Petrol | SK2 6HA | 184.9p | Esso | 172-6 Buxton Road, Stockport | 2026-12-01 |
| MFG Civic Centre | M22 5RG | 184.9p | BP | Rowlands Way, Manchester | 2026-12-08 |
| MFG Hall Street | SK1 4DA | 184.9p | Shell | Hall Street, Offerton, Stockport | 2026-12-08 |
| MFG Red Lion | SK8 2AJ | 184.9p | Esso | 83A Stockport Road, Cheadle | 2026-12-07 |
| Rontec St Hildas | M22 4FW | 184.9p | Esso | Palatine Road, Manchester | 2026-12-08 |
| The Tower Garage Ltd | SK9 7QB | 184.9p | The Tower Garage Ltd | Highams, Tower Buildings, Wilmslow Road, Alderley Edge, Sk9 7Qb, Alderley Edge | 2026-12-07 |
| Asda Altrincham Road Express Petrol | SK9 5NN | 185.9p | Texaco | Altrincham Road, Wilmslow | 2026-12-04 |
| MFG Bramhall | SK7 2BE | 185.9p | Shell | Ack Lane, Bramhall, Stockport | 2026-12-07 |
| Sainsburys Cheadle | SK8 3BB | 185.9p | Sainsburys | Wilmslow Road, Cheadle | 2026-12-05 |
| Airport City SF Connect | WA15 0AF | 186.9p | BP | 2B Sunbank Lane, Manchester | 2026-12-05 |
| Asda Royle Green Express Petrol | M22 4SY | 186.9p | BP | Longley Lane, Manchester | 2026-12-03 |
| Asda Wilmslow Express Petrol | SK9 5EH | 186.9p | Asda | Hawthorne Street, Wilmslow | 2026-12-01 |
| BP Offerton green service station | SK2 5AU | 186.9p | BP | Offerton green service station, Marple road, Stockport | 2026-12-01 |
| Bramhall Esso Express | SK7 1JR | 186.9p | Esso | 37-41 Woodford Rd, Stockport | 2026-12-07 |
| Cheadle Hulme SF Connect | SK8 7JL | 186.9p | BP | Church Road, Cheadle Hulme | 2026-12-08 |
| Tgc - Styal Road | M22 5WX | 186.9p | Shell | Styal Road, Manchester | 2026-12-02 |
| Wilmslow Handforth Extra - Petrol Filling Station | SK9 3PA | 186.9p | Tesco | Tesco Stores Ltd, Kiln Croft Lane, Handforth, Wilmslow | 2026-11-30 |
| Wilmslow SF Connect | SK9 1HT | 186.9p | BP | Alderley Road, Wilmslow | 2026-12-01 |
| Shell Dean Row | SK9 2LN | 187.9p | Shell | Adlington Road, Wilmslow | 2026-12-04 |
| Macclesfield Hibel Rd Superstore - Petrol Filling Station | SK10 2AB | 189.9p | Tesco | Hibel Rd, Macclesfield | 2026-12-07 |
| Shell Little Waitrose Tytherington | SK10 2JJ | 190.9p | Shell | Manchester Road, Macclesfield | 2026-12-05 |
| Shell Broken Cross | SK11 8TU | 193.9p | Shell | 147 147 Broken Cross, Macclesfield | 2026-12-08 |
| Asda Macclesfield Express Petrol | SK11 9JR | 194.9p | Esso | Churchill Way, Macclesfield | 2026-11-25 |
| Pexall service station Ltd | SK11 9PG | 199.9p | Gulf | Pexall Service Station, Chelford Road,  Henbury, Macclesfield | 2026-11-23 |
<!-- PRICES:END -->

## How it works

- `scripts/fetch_prices.py` asks fuel-finder.uk for the stations around the search area, keeps only those inside it, and writes the CSV files and the table above.
- `.github/workflows/weekly-prices.yml` runs it every day at 23:17 UTC and commits any changes. You can also run it by hand from the Actions tab ("Run workflow").
- The search area is the polygon in [`area.geojson`](area.geojson). Its motorway edges were traced along the M56 and M60 by `scripts/build_area.py`, which you run from the Actions tab ("Build search area") if the corners ever change.
