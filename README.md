# Diesel prices

Standard diesel (B7) prices at filling stations inside a set search area, cheapest first. Premium diesel is not included.

An n8n workflow on the home server refreshes the list every morning at 07:03 (UK time). Each day's list is kept in [`prices/history/`](prices/history/), and the latest is in [`prices/latest.csv`](prices/latest.csv).

The prices come from the UK Government Fuel Finder feed (The Motor Fuel Price (Open Data) Regulations 2025), read through [fuel-finder.uk](https://www.fuel-finder.uk/). "Price reported" is when the station last sent its price. Prices change often, so check at the pump.

## Latest prices

![Map of the diesel prices, each station numbered from cheapest](maps/diesel-map.jpg)

<!-- PRICES:START -->
_Last checked: 2026-12-30. 30 stations._

**Cheapest inside the M60:** 172.9p at MFG Morrisons Eccles, M30 0FH (the other stations inside the M60 aren't listed here).

| Station | Postcode | Diesel (p/litre) | Brand | Address | Price reported |
|---|---|---|---|---|---|
| Asda Stockport Express Petrol | SK2 7NR | 174.9p | Asda | 297-309 Buxton Road, Stockport | 2026-12-27 |
| Sainsburys Hazel Grove | SK7 4AW | 175.9p | Sainsburys | London Road, Hazel Grove, Stockport | 2026-12-28 |
| MFG Morrisons Cheadle Heath | SK3 0RL | 176.7p | Morrisons | Edgeley Road, Edgeley | 2026-12-22 |
| Hazel Grove Esso Express | SK7 6DT | 178.9p | Esso | 99 Macclesfield Road, Stockport | 2026-12-23 |
| MFG Bramhall | SK7 2BE | 178.9p | Shell | Ack Lane, Bramhall, Stockport | 2026-12-24 |
| MFG Civic Centre | M22 5RG | 178.9p | BP | Rowlands Way, Manchester | 2026-12-23 |
| MFG Hall Street | SK1 4DA | 178.9p | Shell | Hall Street, Offerton, Stockport | 2026-12-22 |
| MFG Red Lion | SK8 2AJ | 178.9p | Esso | 83A Stockport Road, Cheadle | 2026-12-23 |
| Tgc - Styal Road | M22 5WX | 178.9p | Shell | Styal Road, Manchester | 2026-12-24 |
| BP Offerton green service station | SK2 5AU | 179.9p | BP | Offerton green service station, Marple road, Stockport | 2026-12-21 |
| Bramhall Esso Express | SK7 1JR | 179.9p | Esso | 37-41 Woodford Rd, Stockport | 2026-12-22 |
| Cheadle Hulme SF Connect | SK8 7JL | 179.9p | BP | Church Road, Cheadle Hulme | 2026-12-17 |
| Rontec St Hildas | M22 4FW | 179.9p | Esso | Palatine Road, Manchester | 2026-12-17 |
| Sainsburys Cheadle | SK8 3BB | 179.9p | Sainsburys | Wilmslow Road, Cheadle | 2026-12-17 |
| Wilmslow Handforth Extra - Petrol Filling Station | SK9 3PA | 180.9p | Tesco | Tesco Stores Ltd, Kiln Croft Lane, Handforth, Wilmslow | 2026-12-21 |
| Airport City SF Connect | WA15 0AF | 181.9p | BP | 2B Sunbank Lane, Manchester | 2026-12-23 |
| Asda Altrincham Road Express Petrol | SK9 5NN | 181.9p | Texaco | Altrincham Road, Wilmslow | 2026-12-23 |
| Asda Grosvenor Express Petrol | SK1 3UA | 182.9p | Esso | Wellington New Road, Stockport | 2026-12-23 |
| Asda Great Moor Express Petrol | SK2 6HA | 183.9p | Esso | 172-6 Buxton Road, Stockport | 2026-12-23 |
| Asda Hazel Grove Express Petrol | SK7 6AF | 183.9p | BP | Buxton Road, Stockport | 2026-12-23 |
| Asda Royle Green Express Petrol | M22 4SY | 184.9p | BP | Longley Lane, Manchester | 2026-12-23 |
| Macclesfield Hibel Rd Superstore - Petrol Filling Station | SK10 2AB | 184.9p | Tesco | Hibel Rd, Macclesfield | 2026-12-23 |
| Shell Dean Row | SK9 2LN | 184.9p | Shell | Adlington Road, Wilmslow | 2026-12-22 |
| The Tower Garage Ltd | SK9 7QB | 184.9p | The Tower Garage Ltd | Highams, Tower Buildings, Wilmslow Road, Alderley Edge, Sk9 7Qb, Alderley Edge | 2026-12-07 |
| Asda Macclesfield Express Petrol | SK11 9JR | 185.9p | Esso | Churchill Way, Macclesfield | 2026-12-29 |
| Shell Little Waitrose Tytherington | SK10 2JJ | 185.9p | Shell | Manchester Road, Macclesfield | 2026-12-24 |
| Wilmslow SF Connect | SK9 1HT | 185.9p | BP | Alderley Road, Wilmslow | 2026-12-15 |
| Shell Broken Cross | SK11 8TU | 186.9p | Shell | 147 147 Broken Cross, Macclesfield | 2026-12-29 |
| Asda Wilmslow Express Petrol | SK9 5EH | 187.9p | Asda | Hawthorne Street, Wilmslow | 2026-12-29 |
| Pexall service station Ltd | SK11 9PG | 190.9p | Gulf | Pexall Service Station, Chelford Road,  Henbury, Macclesfield | 2026-12-21 |
<!-- PRICES:END -->

## How it works

- `scripts/fetch_prices.py` asks fuel-finder.uk for the stations around the search area, keeps only those inside it, and writes the CSV files and the table above.
- The daily update runs in n8n on the home server at 07:03 UK time: it does the same as `scripts/fetch_prices.py` and commits the CSV files and the table in one commit, skipping the commit if nothing changed. A copy of the workflow is in [`n8n/daily-diesel-prices.json`](n8n/daily-diesel-prices.json).
- `.github/workflows/weekly-prices.yml` no longer runs on a schedule. It's kept as a backup: run it by hand from the Actions tab ("Run workflow") if n8n is down.
- Stations inside the M60 are searched separately and kept out of the main list. They're saved in [`prices/inside-m60.csv`](prices/inside-m60.csv), so the website can show the cheapest one in its own box. The ring is [`m60.geojson`](m60.geojson), traced from OpenStreetMap by `scripts/build_m60.py` (Actions tab: "Build M60 area").
- `scripts/draw_map.py` redraws [`maps/diesel-map.jpg`](maps/diesel-map.jpg) whenever new prices arrive (Actions tab: "Draw diesel map"). Its background is made once from OpenStreetMap and kept as `maps/basemap.png`. Map data © OpenStreetMap contributors.
- Stations that need a membership (such as Costco) are left out.
- The search area is the polygon in [`area.geojson`](area.geojson). Its motorway edges were traced along the M56 and M60 by `scripts/build_area.py`, which you run from the Actions tab ("Build search area") if the corners ever change.
