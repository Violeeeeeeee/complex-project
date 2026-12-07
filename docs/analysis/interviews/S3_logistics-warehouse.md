# Interview notes: S-3 Logistics and Warehouse Manager

| | |
|---|---|
| **Role played by** | AI simulation, Google Gemini (model: [exact model name][check]) |
| **Role / persona** | Logistics and Warehouse Manager, Katarzyna Zielinska |
| **Interviewer / note-taker / operator** | [name] / Abdullayev Dinmukhammed / [name] |
| **Transcript** | [transcripts/S3_logistics-warehouse.md](../transcripts/S3_logistics-warehouse.md) |
| **Prompt used** | [ai-simulation/prompts/05-logistics-warehouse-manager.md](../ai-simulation/prompts/05-logistics-warehouse-manager.md) |

> Note: three answers in the transcript are cut off ([TRUNCATED]). Points that rely on them are marked [check]. Numbers in the answers (120 units, 30 orders, 50 units, 98% SLA) are illustrations from the simulation, not real company data.

## Key answers
- There are **two warehouses**: Warehouse A is the main hub, Warehouse B handles overflow and B2B orders (Q1).
- The WMS produces **one CSV with stock levels for both warehouses every morning**; there are **no intraday updates** (Q1).
- **Purchase prices are not in the WMS export**; they exist only in the ERP (Q1).
- Stock can show as "in stock" overall while it sits in Warehouse B and the order must be packed in Warehouse A (Q1).
- **Stockouts are found manually**, usually when staff cannot pack an order; **overstock is found by walking the floor** (Q2).
- **Slow-moving stock = no customer order in the last 90 days** (Q3).
- The WMS stores **"last movement", not "last sale"**: a transfer between A and B resets the date and hides dead stock (Q3).
- Shipping uses **two courier companies and one parcel-locker network**; statuses are visible only in **three separate carrier portals** (Q4).
- **One courier updates statuses late** (hours up to a day) (Q4).
- **"On time" means the delivery date promised to the customer at checkout**, not the carrier SLA (Q5).
- For **split orders** the shop platform keeps **only the first tracking number** and marks the whole order "Delivered" when the first parcel arrives (Q4, Q6, follow-up 2).
- Last stockout example: a power bank on a **flash promotion on Allegro** that Marketing did not announce; Warehouse A ran out by 11 AM while backup units were in Warehouse B (follow-up 1).
- Wanted every morning: **one printed list** with items that have **less than 3 days of stock** (based on sales velocity) and items with **no customer order for 90+ days** (ignoring internal transfers), for both warehouses (follow-up 3).

## Pain points
- Stock data arrives **once a day**; by noon the team works "blind", especially during promotions.
- **Stock (WMS) and purchase prices (ERP) are separated**, so stock value and margin cannot be assessed.
- **Marketing launches promotions without telling logistics**, which causes stockouts.
- **The slow-moving rule is broken** by the WMS "last movement" date.
- **Multi-parcel orders are tracked wrongly**: customers complain, staff search for the second tracking number by hand.
- **Carrier performance is checked in three portals**, one carrier is late with statuses, carriers report their own SLA instead of the promised date.
- **Lost sales from stockouts are not measured**.

## Business questions (new or changed)
- Which products will run out of stock in the next 1–3 days based on real sales velocity, in each warehouse?
- Which SKUs had zero customer orders in all channels in the last 90+ days, excluding internal transfers?
- Do carriers deliver all parcels on or before the delivery date promised at checkout?
- What is the real status of every parcel of one multi-parcel order (is the complete order delivered)?
- How much revenue is lost because of stockouts?

## Candidate requirements
| Candidate requirement | Catalog ID | Signal strength |
|---|---|---|
| Load the daily WMS stock CSV per warehouse (A and B) | FR-05 (existing) | strong |
| Join stock with purchase prices from the ERP to get stock value | FR-05 (existing) | medium |
| Daily inventory report: days of stock, stockout risk (< 3 days), slow-moving (no orders 90+ days, based on sales, not on WMS movement) | FR-21 (existing) | strong |
| Logistics report: delivery on time against the promised checkout date | FR-22 (existing) | strong |
| Load carrier statuses and link every parcel to one order ID (multi-parcel orders) | FR-27 (existing) | strong |
| Cost of split shipments | FR-38 (existing) | weak |
| Promotion calendar from Marketing, so logistics sees promotions in advance | FR-24 (existing) [check] | medium |
| Estimate of lost sales caused by stockouts | new FR [check] | weak |
| Stock and sales figures must reconcile with source systems | NFR-02 (existing) | medium |

## Priority signals (must / nice to have)
- **Must** (top priorities named by the persona):
  1. Daily actionable inventory report for both warehouses (days of stock and true 90+ day dead stock).
  2. Order-level tracking of multi-parcel orders.
  3. Carrier delivery performance measured against the promised checkout date.
- **Nice to have**: stock value from ERP prices, lost-sales estimate, split-shipment cost.

## Open questions and follow-ups
- Paste the three [TRUNCATED] answers from the Gemini chat into the transcript | owner [name] | due [date]
- Do carrier status files or APIs exist for all three carriers, and in what format? | owner [name] | due [date]
- Does the shop platform or the WMS store all tracking numbers of a split order anywhere? | owner [name] | due [date]
- Is the promised delivery date stored in the order data from the shop platform? | owner [name] | due [date]
- Is "days of stock" counted per warehouse or for both warehouses together? | owner [name] | due [date]
- Should the 90-day rule count orders from all channels (own store, marketplaces, B2B)? | owner [name] | due [date]
- Can Marketing provide a promotion calendar, and who owns it? | owner [name] | due [date]

## Changes to the stakeholder map
- Add a dependency **Marketing → Logistics**: promotions must be visible to logistics in advance.
- Add **carriers (2 couriers + 1 parcel-locker network)** as external data providers.
- Logistics manager needs a **daily printed report** for floor supervisors (new consumer of the data).

## Review
- Notes checked against the transcript by: [name]