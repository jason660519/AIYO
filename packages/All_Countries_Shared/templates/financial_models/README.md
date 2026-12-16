# Shared Financial Model Templates (Cross-Country)

Reusable `.xlsx` financial feasibility and cash flow templates shared across all countries and jurisdictions. During **G2–G3**, AI selects the matching template by property type and exit strategy, populates planning controls and baseline assumptions, and hands the live workbook to the user for interactive tuning.

## File Naming Rule

```text
{PropertyType}_{ExitStrategy}_{ModelType}.xlsx
```

- **`PropertyType`**: `Apartments`, `Multifamily`, `ShopTop`, `Office`, `Childcare`, `Hotel`, `Townhouse`, `MixedUse`, `BoardingHouse`, `CoLiving`
- **`ExitStrategy`**:
  - `BuildToSell` — Develop and sell strata/individual units
  - `BuildToRent` — Develop and hold for residential rental income
  - `BuildToHold` — Develop, lease, refinance, and hold commercial/investment asset
  - `BuildToOperate` — Develop and operate business (e.g., childcare, hotel)
  - `SellAndHold` — Hybrid exit (e.g., sell residential apartments, retain ground-floor retail)
  - `JointVenture` — Joint venture / land-contribution unit split (合建分房) with partner return waterfall
- **`ModelType`**: `Feasibility_CashFlow_Model`, `Quick_Screening_Model`, `DCF_Valuation_Model`
- **Formatting**: English ASCII only, `_` separator, no spaces, and **no site-specific address or city name** in template filenames.

## Available Templates

| Template File | Property Type | Exit Strategy | Key Sheets |
| --- | --- | --- | --- |
| [`Apartments_BuildToSell_Feasibility_CashFlow_Model.xlsx`](./Apartments_BuildToSell_Feasibility_CashFlow_Model.xlsx) | Apartments | BuildToSell | Executive Summary, Assumptions & Budget, Sales & GST Schedule, Quarterly Cash Flow, Sensitivity & Funding |
| [`Apartments_JointVenture_Feasibility_CashFlow_Model.xlsx`](./Apartments_JointVenture_Feasibility_CashFlow_Model.xlsx) | Apartments | JointVenture | Executive Summary, Assumptions & Budget, Unit Split & Sales, Dev Cash Flow (Quarterly), JV Partner Returns, Sensitivity & Returns |
| [`Multifamily_BuildToRent_Feasibility_CashFlow_Model.xlsx`](./Multifamily_BuildToRent_Feasibility_CashFlow_Model.xlsx) | Multifamily | BuildToRent | Summary Comparison, Data Input Assumptions, Income Rent Roll, Operating Expenses, Cash Flow Analysis, Sale Reversion |
| [`Office_BuildToHold_Feasibility_CashFlow_Model.xlsx`](./Office_BuildToHold_Feasibility_CashFlow_Model.xlsx) | Office | BuildToHold | Executive Summary, Assumptions & Budget, Rent Roll & OpEx, Dev Cash Flow (Quarterly), Hold & Refi Cash Flow, Sensitivity & Returns |
| [`Childcare_BuildToOperate_Feasibility_CashFlow_Model.xlsx`](./Childcare_BuildToOperate_Feasibility_CashFlow_Model.xlsx) | Childcare | BuildToOperate | Executive Summary, Assumptions & Budget, Operations & Staffing, Dev Cash Flow (Quarterly), Hold Refi & Exit, Sensitivity & Returns |
| [`ShopTop_SellAndHold_Feasibility_CashFlow_Model.xlsx`](./ShopTop_SellAndHold_Feasibility_CashFlow_Model.xlsx) | ShopTop | SellAndHold | Executive Summary, Assumptions & Budget, Sales & Retail Schedule, Dev Cash Flow (Quarterly), Retail Hold & Exit, Sensitivity & Returns |

## Standard Parameter Sync (Planned)

To let downstream 3D preview (`Sculta`) and CAD pipelines read user-tuned parameters safely without fragile cell coordinates, new or upgraded templates should expose a standardized key-value input table (`parameter_key | value | unit`) covering land/design parameters (`site_area_sqm`, `fsr`, `site_coverage_pct`, `landscaping_pct`, `storeys`, `floor_height_m`, `total_height_m`, `basement_levels`, `parking_spaces`, `dwellings`) and financial assumptions (`design_fee_pct`, `agent_fee_pct`, `interest_rate_pct`, `discount_rate_pct`).
