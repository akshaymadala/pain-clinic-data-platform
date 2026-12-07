# Power BI design kit

A consistent look for the four report pages: a theme file, page background images and a labelled layout guide.

## Apply it (10 minutes)

1. **Theme:** View → Themes → *Browse for themes* → `theme.json`. Sets colors, fonts, transparent flat visuals.
2. **Page size:** Format page → Canvas settings → Type **16:9** (1280 × 720).
3. **Background:** Format page → Canvas background → Image → pick the page's PNG from `backgrounds/`, **Image fit: Fit**, **Transparency: 0%**. Set Wallpaper to `#F4F6F9`.
4. **Title:** Insert → Text box at x 14, y 10, w 540, h 48. Page name in Segoe UI Semibold 20, subtitle in Segoe UI 11 grey (`#666666`).
5. **Navigation:** Insert → Buttons → Navigator → **Page navigator** at x 760, y 14, w 504, h 36.
6. **Visuals:** place each visual in its panel using Format → General → Properties → Size and position (tables below). Open `layout-guide/` beside Power BI as a reference.
7. **Lock it:** View → Lock objects once the layout is final.

Colors are a colorblind-checked categorical order (blue, orange, aqua, yellow, magenta, green, violet, red). Keep one color per region on every page so a region never changes color.

## Executive summary

For CEO and board: is the network healthy this month. Background: `backgrounds/01_executive_summary.png` · Guide: `layout-guide/01_executive_summary.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Completed Visits | Card | 16 | 80 | 198 | 92 | [Completed Visits] measure |
| No-Show Rate | Card | 226 | 80 | 198 | 92 | [No-Show Rate] measure |
| Gross Charges | Card | 436 | 80 | 198 | 92 | [Gross Charges] measure |
| Collections | Card | 646 | 80 | 198 | 92 | [Collections] measure |
| Denial Rate | Card | 856 | 80 | 198 | 92 | [Denial Rate] measure |
| Referral Conversion | Card | 1066 | 80 | 198 | 92 | [Referral Conversion] measure |
| Completed visits per week by region | Line chart | 16 | 184 | 772 | 264 | X: Date[Week Start] · Y: [Completed Visits] · Legend: dim_practice[region] |
| No-show rate by practice | Clustered bar | 800 | 184 | 464 | 264 | Y: dim_practice[practice_name] · X: [No-Show Rate] |
| Practice scorecard | Matrix | 16 | 460 | 1248 | 244 | Rows: practice_name · Values: Visits, No-Show Rate, Gross Charges, Collections, Denial Rate, Referral Conversion |

## Operations

For Regional Business Managers: scheduling and access. Background: `backgrounds/02_operations.png` · Guide: `layout-guide/02_operations.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Filters | Slicers | 16 | 80 | 200 | 624 | Date range · Region · Practice · Provider · Visit type |
| Scheduled | Card | 228 | 80 | 250 | 92 | [Scheduled] measure |
| Completed Visits | Card | 490 | 80 | 250 | 92 | [Completed Visits] measure |
| No-Show Rate | Card | 752 | 80 | 250 | 92 | [No-Show Rate] measure |
| Avg Booking Lead Days | Card | 1014 | 80 | 250 | 92 | [Avg Booking Lead Days] measure |
| No-show rate by practice | Clustered bar | 228 | 184 | 512 | 252 | Y: practice_name · X: [No-Show Rate] |
| Booking lead time by visit type | Clustered column | 752 | 184 | 512 | 252 | X: visit_type · Y: [Avg Booking Lead Days] |
| Visits by provider | Table | 228 | 448 | 512 | 256 | provider_name · practice · Completed Visits · No-Show Rate · Procedure Visit Mix |
| Open orders by category | Clustered bar | 752 | 448 | 512 | 256 | Y: order_category · X: [Open Orders] · Tooltip: [Avg Order Turnaround Days] |

## Revenue cycle

For Finance and billing: charges, collections, denials, A/R. Background: `backgrounds/03_revenue_cycle.png` · Guide: `layout-guide/03_revenue_cycle.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Gross Charges | Card | 16 | 80 | 240 | 92 | [Gross Charges] measure |
| Collections | Card | 268 | 80 | 240 | 92 | [Collections] measure |
| Net Collection Rate | Card | 520 | 80 | 240 | 92 | [Net Collection Rate] measure |
| Denial Rate | Card | 772 | 80 | 240 | 92 | [Denial Rate] measure |
| Open A/R | Card | 1024 | 80 | 240 | 92 | [Open A/R] measure |
| Charges vs collections by month | Clustered column | 16 | 184 | 772 | 260 | X: Date[Month] · Y: [Gross Charges], [Collections] (one shared $ axis) |
| Open A/R by age and practice | Stacked bar | 800 | 184 | 464 | 260 | Y: practice_name · X: [Open AR] · Legend: ar_aging_bucket (blue ramp) |
| Denied lines by reason | Clustered bar | 16 | 456 | 616 | 248 | Y: denial_reason · X: [Denied Lines] |
| Denial rate by payer | Clustered bar | 644 | 456 | 620 | 248 | Y: payer_name · X: [Denial Rate] |

## Referrals

For Patient Access: referral funnel and speed to schedule. Background: `backgrounds/04_referrals.png` · Guide: `layout-guide/04_referrals.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Referrals Received | Card | 16 | 80 | 303 | 92 | [Referrals Received] measure |
| Referral Conversion | Card | 331 | 80 | 303 | 92 | [Referral Conversion] measure |
| Referral to Visit Rate | Card | 646 | 80 | 303 | 92 | [Referral to Visit Rate] measure |
| Avg Days to Schedule | Card | 961 | 80 | 303 | 92 | [Avg Days to Schedule] measure |
| Referral funnel | Funnel | 16 | 184 | 504 | 520 | Received → Scheduled → Seen (three measures) |
| Conversion by referral source | Clustered bar | 532 | 184 | 732 | 254 | Y: referral_source · X: [Referral Conversion] |
| Days to schedule, weekly trend | Line chart | 532 | 450 | 732 | 254 | X: Date[Week Start] · Y: [Avg Days to Schedule] |

## Design rules used

- 16 px outer margin, 12 px gap between panels, 64 px header.
- KPI cards on top (the answer first), trends in the middle, detail tables at the bottom.
- One accent color for emphasis; status colors (green/amber/red) only for good/bad thresholds, always with a label.
- No 3D, no pie charts with more than 3 slices, never two y-axes on one chart.
- Every page filters through `dim_practice`, so the row-level security role applies everywhere.

## Positions for a 1920 × 1080 page

Newer Power BI Desktop versions create 16:9 pages at 1920 × 1080. Use `theme_1920.json` (fonts scaled 1.5×) and these positions instead. Header: title text box x 21, y 15, w 810, h 72 (title 28 pt, subtitle 15 pt); Page navigator x 1140, y 21, w 756, h 54.

### Executive summary

| Visual | Type | X | Y | W | H |
| --- | --- | --- | --- | --- | --- |
| Completed Visits | Card | 24 | 120 | 297 | 138 |
| No-Show Rate | Card | 339 | 120 | 297 | 138 |
| Gross Charges | Card | 654 | 120 | 297 | 138 |
| Collections | Card | 969 | 120 | 297 | 138 |
| Denial Rate | Card | 1284 | 120 | 297 | 138 |
| Referral Conversion | Card | 1599 | 120 | 297 | 138 |
| Completed visits per week by region | Line chart | 24 | 276 | 1158 | 396 |
| No-show rate by practice | Clustered bar | 1200 | 276 | 696 | 396 |
| Practice scorecard | Matrix | 24 | 690 | 1872 | 366 |
### Operations

| Visual | Type | X | Y | W | H |
| --- | --- | --- | --- | --- | --- |
| Filters | Slicers | 24 | 120 | 300 | 936 |
| Scheduled | Card | 342 | 120 | 375 | 138 |
| Completed Visits | Card | 735 | 120 | 375 | 138 |
| No-Show Rate | Card | 1128 | 120 | 375 | 138 |
| Avg Booking Lead Days | Card | 1521 | 120 | 375 | 138 |
| No-show rate by practice | Clustered bar | 342 | 276 | 768 | 378 |
| Booking lead time by visit type | Clustered column | 1128 | 276 | 768 | 378 |
| Visits by provider | Table | 342 | 672 | 768 | 384 |
| Open orders by category | Clustered bar | 1128 | 672 | 768 | 384 |
### Revenue cycle

| Visual | Type | X | Y | W | H |
| --- | --- | --- | --- | --- | --- |
| Gross Charges | Card | 24 | 120 | 360 | 138 |
| Collections | Card | 402 | 120 | 360 | 138 |
| Net Collection Rate | Card | 780 | 120 | 360 | 138 |
| Denial Rate | Card | 1158 | 120 | 360 | 138 |
| Open A/R | Card | 1536 | 120 | 360 | 138 |
| Charges vs collections by month | Clustered column | 24 | 276 | 1158 | 390 |
| Open A/R by age and practice | Stacked bar | 1200 | 276 | 696 | 390 |
| Denied lines by reason | Clustered bar | 24 | 684 | 924 | 372 |
| Denial rate by payer | Clustered bar | 966 | 684 | 930 | 372 |
### Referrals

| Visual | Type | X | Y | W | H |
| --- | --- | --- | --- | --- | --- |
| Referrals Received | Card | 24 | 120 | 454 | 138 |
| Referral Conversion | Card | 496 | 120 | 454 | 138 |
| Referral to Visit Rate | Card | 969 | 120 | 454 | 138 |
| Avg Days to Schedule | Card | 1442 | 120 | 454 | 138 |
| Referral funnel | Funnel | 24 | 276 | 756 | 780 |
| Conversion by referral source | Clustered bar | 798 | 276 | 1098 | 381 |
| Days to schedule, weekly trend | Line chart | 798 | 675 | 1098 | 381 |
