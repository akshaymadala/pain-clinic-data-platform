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
| Practice scorecard | Matrix | 16 | 460 | 1248 | 244 | Rows: region, practice_name · Values: Visits, No-Show Rate, Gross Charges, Collections, Denial Rate, Referral Conversion Rate |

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
| No-show rate by visit type | Clustered column | 752 | 184 | 512 | 252 | X: visit_type · Y: [No-Show Rate] · orange if >= 10% |
| Visits by provider | Table | 228 | 448 | 512 | 256 | provider_name · practice · Completed Visits · No-Show Rate · Procedure Visit Mix |
| Open orders by category | Clustered bar | 752 | 448 | 512 | 256 | Y: order_category · X: [Open Orders] · Tooltip: [Avg Order Turnaround Days] |

## Revenue cycle

For Finance and billing: charges, collections, denials, A/R. Background: `backgrounds/03_revenue_cycle.png` · Guide: `layout-guide/03_revenue_cycle.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Gross Charges | Card | 16 | 80 | 240 | 92 | [Gross Charges] measure |
| Collections | Card | 268 | 80 | 240 | 92 | [Collections] measure |
| Avg Days to Payment | Card | 520 | 80 | 240 | 92 | [Avg Days to Payment] measure |
| Denial Rate | Card | 772 | 80 | 240 | 92 | [Denial Rate] measure |
| Open A/R | Card | 1024 | 80 | 240 | 92 | [Open A/R] measure |
| Charges vs collections by month | Clustered column | 16 | 184 | 772 | 260 | X: Date[Month] · Y: [Gross Charges], [Collections] (one shared $ axis) |
| Open A/R by age and practice | Stacked bar | 800 | 184 | 464 | 260 | Y: practice_name · X: [Open AR] · Legend: ar_aging_bucket (blue ramp) |
| Denied lines by reason | Clustered bar | 16 | 456 | 616 | 248 | Y: denial_reason · X: [Denied Lines] |
| Denial rate by service (CPT) | Clustered bar | 644 | 456 | 620 | 248 | Y: CPT Label · X: [Denial Rate] · orange if >= 10% |

## Referrals

For Patient Access: referral funnel and follow-up. Background: `backgrounds/04_referrals.png` · Guide: `layout-guide/04_referrals.png`

| Visual | Type | X | Y | W | H | Fields |
| --- | --- | --- | --- | --- | --- | --- |
| Referrals Received | Card | 16 | 80 | 303 | 92 | [Referrals Received] measure |
| Referral Conversion Rate | Card | 331 | 80 | 303 | 92 | [Referral Conversion Rate] measure |
| Referral to Visit Rate | Card | 646 | 80 | 303 | 92 | [Referral to Visit Rate] measure |
| Avg Days to Schedule | Card | 961 | 80 | 303 | 92 | [Avg Days to Schedule] measure |
| Referral funnel | Funnel | 16 | 184 | 504 | 284 | Received → Scheduled → Seen (three measures) |
| Conversion by practice | Table | 16 | 480 | 504 | 224 | Practice · Received · Conversion · Days to schedule |
| Conversion by referral source | Clustered bar | 532 | 184 | 732 | 254 | Y: referral_source · X: [Referral Conversion Rate] · constant line 0.65 |
| Referrals not scheduled, by status | Clustered bar | 532 | 450 | 732 | 254 | Y: referral_status (excl. Scheduled) · X: [Referrals Received] |

## Design rules used

- 16 px outer margin, 12 px gap between panels, 64 px header.
- KPI cards on top (the answer first), trends in the middle, detail tables at the bottom.
- One accent color for emphasis; status colors (green/amber/red) only for good/bad thresholds, always with a label.
- No 3D, no pie charts with more than 3 slices, never two y-axes on one chart.
- Every page filters through `dim_practice`, so the row-level security role applies everywhere.

## Positions for a 1920 × 1080 page

Newer Power BI Desktop versions create 16:9 pages at 1920 × 1080. Use `theme_1920.json` (fonts scaled 1.5×) and these positions instead. Header: title text box x 21, y 15, w 810, h 72 (title 28 pt, subtitle 15 pt); Page navigator x 1140, y 21, w 756, h 54. Mockups of each page with real numbers are in `mockups/`.

### Executive summary

| Visual | Type | Height | Width | Horizontal | Vertical |
| --- | --- | --- | --- | --- | --- |
| Completed Visits | Card | 138 | 297 | 24 | 120 |
| No-Show Rate | Card | 138 | 297 | 339 | 120 |
| Gross Charges | Card | 138 | 297 | 654 | 120 |
| Collections | Card | 138 | 297 | 969 | 120 |
| Denial Rate | Card | 138 | 297 | 1284 | 120 |
| Referral Conversion | Card | 138 | 297 | 1599 | 120 |
| Completed visits per week by region | Line chart | 396 | 1158 | 24 | 276 |
| No-show rate by practice | Clustered bar | 396 | 696 | 1200 | 276 |
| Practice scorecard | Matrix | 366 | 1872 | 24 | 690 |
### Operations

| Visual | Type | Height | Width | Horizontal | Vertical |
| --- | --- | --- | --- | --- | --- |
| Filters | Slicers | 936 | 300 | 24 | 120 |
| Scheduled | Card | 138 | 375 | 342 | 120 |
| Completed Visits | Card | 138 | 375 | 735 | 120 |
| No-Show Rate | Card | 138 | 375 | 1128 | 120 |
| Avg Booking Lead Days | Card | 138 | 375 | 1521 | 120 |
| No-show rate by practice | Clustered bar | 378 | 768 | 342 | 276 |
| No-show rate by visit type | Clustered column | 378 | 768 | 1128 | 276 |
| Visits by provider | Table | 384 | 768 | 342 | 672 |
| Open orders by category | Clustered bar | 384 | 768 | 1128 | 672 |
### Revenue cycle

| Visual | Type | Height | Width | Horizontal | Vertical |
| --- | --- | --- | --- | --- | --- |
| Gross Charges | Card | 138 | 360 | 24 | 120 |
| Collections | Card | 138 | 360 | 402 | 120 |
| Avg Days to Payment | Card | 138 | 360 | 780 | 120 |
| Denial Rate | Card | 138 | 360 | 1158 | 120 |
| Open A/R | Card | 138 | 360 | 1536 | 120 |
| Charges vs collections by month | Clustered column | 390 | 1158 | 24 | 276 |
| Open A/R by age and practice | Stacked bar | 390 | 696 | 1200 | 276 |
| Denied lines by reason | Clustered bar | 372 | 924 | 24 | 684 |
| Denial rate by service (CPT) | Clustered bar | 372 | 930 | 966 | 684 |
### Referrals

| Visual | Type | Height | Width | Horizontal | Vertical |
| --- | --- | --- | --- | --- | --- |
| Referrals Received | Card | 138 | 454 | 24 | 120 |
| Referral Conversion Rate | Card | 138 | 454 | 496 | 120 |
| Referral to Visit Rate | Card | 138 | 454 | 969 | 120 |
| Avg Days to Schedule | Card | 138 | 454 | 1442 | 120 |
| Referral funnel | Funnel | 426 | 756 | 24 | 276 |
| Conversion by practice | Table | 336 | 756 | 24 | 720 |
| Conversion by referral source | Clustered bar | 381 | 1098 | 798 | 276 |
| Referrals not scheduled, by status | Clustered bar | 381 | 1098 | 798 | 675 |
