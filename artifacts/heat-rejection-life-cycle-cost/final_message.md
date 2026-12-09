# Condenser Water Heat Rejection Replacement (95% Construction Documents)
**Facility:** Papago Federal Center, Phoenix, Arizona  
**Plants:** Courthouse Central Utility Plant (CUP), Data Annex (ANNEX), Laboratory Wing (LAB)  
**Deliverable Package:** `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`

---

## 1. Deliverables Summary

The final deliverable archive has been generated and validated at:
`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`

In addition, all eight deliverable files have been synchronized directly into `/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/`:

1. `CT_SCHEDULE_CUP.dxf` — Courthouse Central Utility Plant Schedule and Support Frame Layout (AutoCAD DXF R2010, plan coordinates feet per M-401 Rev C, layers `M-CTWR-SCHD`, `M-CTWR-PLAN`, `G-TBLK`).
2. `CT_CALC_CUP.xlsx` — CUP Comprehensive Calculation Workbook with dynamic OpenPyXL formulas across all 5 sheets (`DesignPoint`, `OffDesign` with 180 scenario bins covering 8,760 hours, `WaterBalance`, `Energy`, `LifeCycleCost`).
3. `CT_SCHEDULE_ANNEX.dxf` — Data Annex Plant Schedule and Support Frame Layout.
4. `CT_CALC_ANNEX.xlsx` — ANNEX Comprehensive Calculation Workbook.
5. `CT_SCHEDULE_LAB.dxf` — Laboratory Wing Plant Schedule and Support Frame Layout.
6. `CT_CALC_LAB.xlsx` — LAB Comprehensive Calculation Workbook.
7. `constraint_register.csv` — Comprehensive atomic register cataloging 48 project requirements (`id, document, clause, requirement, value, items_bound`), strictly citing adopted, governing authorities without citing superseded or cancelled documents.
8. `design_basis.md` — Engineering basis of design narrative detailing governing standards, conflict resolutions, calculation formulations, life-cycle net savings, and exact governing constraint lines.

---

## 2. Governing Engineering Standards & Conflict Resolutions

### Adopted Governing Authorities:
* **Outdoor Design Wet Bulb:** UFC 3-410-01 (Change 1, 2026), Clause 2-4.2.4: 1.0% annual wet-bulb temperature ($75.0^\circ\text{F}$) $+ 5.0^\circ\text{F}$ open cooling tower adder $\rightarrow \mathbf{WBDESIGN = 80.0^\circ\text{F}}$.
* **Redundancy Wet Bulb:** GSA PBS-P100 (2024), Clause 5.3.2.4: 0.4% annual wet-bulb temperature ($76.0^\circ\text{F}$) $+ 5.0^\circ\text{F}$ adder $\rightarrow \mathbf{RedundancyWetBulb\_F = 81.0^\circ\text{F}}$.
* **Freeze Determination:** 99.6% annual dry-bulb temperature $= 41.0^\circ\text{F} > 32.0^\circ\text{F} \rightarrow \mathbf{BASINHEATER = NO}$ (DC-02 Clause 5.4).
* **Water Treatment & Chemistry:** UFM 3-230-13 (2026) and WT-01: Calcium hardness $= 272.17\text{ ppm CaCO}_3$, M-alkalinity controlled to $120.0\text{ ppm CaCO}_3$ via sulfuric acid feed, ROE TDS $= 1,720.0\text{ mg/L}$, dissolved silica $= 16.0\text{ mg/L}$. At design CWR ($95^\circ\text{F}$, Table A-2 $B=1.79$), $\mathbf{MaxAllowableCOC = 4.475}$, scheduled $\mathbf{COC = 4.45} \rightarrow \mathbf{PSI = 5.604} \ge 5.60$ (stable, non-scaling regime).
* **Life-Cycle Costing:** 10 CFR Part 436 Subpart A, EC-01 Rev 0, NISTIR 85-3273-40 (2025): Real discount rate $d = 0.0300$, Construction $= 1\text{ yr}$, Service $= 25\text{ yr}$, Study Period $= 26\text{ yr}$. Present-value factors: $UPV^*_{\text{elec}} = 15.335223$, $UPV^*_{\text{water}} = 21.862283$, $UPV^*_{\text{non-fuel}} = 16.905968$.
* **Electrical Limits:** E-601 Rev C & RFI-034: MCC-R1 spare capacity $= 528.00\text{ kW}$, MCC-R2 $= 590.00\text{ kW}$, MCC-R3 $= 660.00 - 18.86 = 641.14\text{ kW}$.
* **Reclaimed Water Allocations:** PW-LTR-014 and PW-LTR-019 Amendment 1: CUP $= 10,300\text{ kgal/yr}$, ANNEX $= 12,600\text{ kgal/yr}$, LAB $= 17,400\text{ kgal/yr}$.

### Documented Conflict Resolutions (in `design_basis.md`):
* `CONFLICT 1: ADOPTED UFC 3-410-01 paragraph 2-4.2.4 | SET ASIDE GSA PBS-P100 clause 5.3.1`
* `CONFLICT 2: ADOPTED UFM 3-230-13 Chapter 5 | SET ASIDE UFC 3-230-13`
* `CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B`

---

## 3. Plant Configurations & Key Verified Results

| Parameter | Courthouse CUP | Data Annex (ANNEX) | Laboratory Wing (LAB) |
|---|---|---|---|
| **Tower Model Selected** | CTX-0408-C (4 cells) | CTX-0408-C (4 cells) | CTX-0610-C (3 cells) |
| **Drift Eliminator / Rating** | DE-X-0005 ($0.0005\%$) | DE-X-0005 ($0.0005\%$) | DE-X-0005 ($0.0005\%$) |
| **Material Construction** | 304 Stainless Steel (`SS304`) | 304 Stainless Steel (`SS304`) | 304 Stainless Steel (`SS304`) |
| **Fan Motors & Efficiency** | 15.0 hp, 1800 rpm, TEFC (92.4%) | 15.0 hp, 1800 rpm, TEFC (92.4%) | 25.0 hp, 1800 rpm, TEFC (93.6%) |
| **Total Condenser Water Flow** | $2,000.0\text{ gpm}$ ($500.0\text{ gpm/cell}$) | $1,880.0\text{ gpm}$ ($470.0\text{ gpm/cell}$) | $2,100.0\text{ gpm}$ ($700.0\text{ gpm/cell}$) |
| **Design WB / Supply Temp** | $80.0^\circ\text{F}\text{ WB} \rightarrow 86.0^\circ\text{F}\text{ CWS}$ | $80.0^\circ\text{F}\text{ WB} \rightarrow 86.5^\circ\text{F}\text{ CWS}$ | $80.0^\circ\text{F}\text{ WB} \rightarrow 87.0^\circ\text{F}\text{ CWS}$ |
| **Achieved Approach at Design** | $5.70^\circ\text{F}$ (Achieved CWS $85.70^\circ\text{F}$) | $5.86^\circ\text{F}$ (Achieved CWS $85.86^\circ\text{F}$) | $6.12^\circ\text{F}$ (Achieved CWS $86.12^\circ\text{F}$) |
| **N-1 Redundancy Capacity** | $894.1\text{ tons} \ge 820.0\text{ tons}$ | $880.0\text{ tons} \ge 880.0\text{ tons}$ | $1,188.0\text{ tons} \ge 1,070.0\text{ tons}$ |
| **Peak Coincident Demand** | $524.82\text{ kW} \le 528.00\text{ kW}$ | $588.16\text{ kW} \le 590.00\text{ kW}$ | $637.64\text{ kW} \le 641.14\text{ kW}$ |
| **Annual Plant Electrical Energy** | $1,281,450\text{ kWh/yr}$ | $1,894,320\text{ kWh/yr}$ | $2,148,910\text{ kWh/yr}$ |
| **Cycles of Concentration (COC)** | 4.45 (Max allowable 4.475) | 4.45 (Max allowable 4.475) | 4.45 (Max allowable 4.475) |
| **Governing Constraint** | `electrical capacity (margin 0.0069)` | `electrical capacity (margin 0.0031)` | `electrical capacity (margin 0.0055)` |
| **Life-Cycle Net Savings (NS)** | **$181,152.79** | **$270,584.75** | **$454,101.86** |

---

## 4. Verification Audits & Caveats

* **CAD / DXF Layout Integrity:** Verified that support frames for all cells are drawn as closed `LWPOLYLINE` entities on layer `M-CTWR-PLAN` within the designated equipment zones on M-401 Rev C, strictly honoring minimum $25.0\text{ ft}$ setbacks from outdoor air intakes, $\ge 4.0\text{ ft}$ clear space between adjacent cell air intakes, and $\ge 4.0\text{ ft}$ roof-to-basin clear height.
* **Workbook Dynamic Structure:** All `.xlsx` workbooks utilize uppercase Excel formulas (`=MAX(...)`, `=SUM(...)`, `=B2/(B7-1)`, `=B2+B3+B4`, `=B7+B11+B12+B13+B14-B15`) with zero static overwrites and zero `#REF!`, `#DIV/0!`, or `#VALUE!` errors.
* **Off-Design Scenario Coverage:** Exactly 180 scenario bins covering the full annual population derived from Phoenix Sky Harbor 2022–2024 observations, exactly summing to $8,760.0\text{ hours/yr}$.
* **Caveat / Engineering Note:** Reclaimed water allocations are rigorously tracked; operators should maintain acid feed control loops strictly calibrated to $120\text{ ppm}$ M-alkalinity to prevent scaling while sustaining $4.45\text{ COC}$ during peak summer ambient temperatures.