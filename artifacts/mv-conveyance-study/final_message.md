### Conveyance Study Summary: 13.8 kV Site Distribution
**Solicitation:** FA4610-26-R-0031 | **Project Number:** PCSFA 24-0117  
**Installation:** Pacific Crest Space Force Annex, Los Angeles County, California  
**Deliverable Package:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` (48.7 kB)

---

### 1. Deliverable Package & Format Verification
The final deliverable archive is written at the exact required path as a regular ZIP file containing two files at the root:
1. `conveyance_study.xlsx`: Fully formatted spreadsheet containing all 11 required sheets matching `templates/conveyance_study_TEMPLATE.xlsx`:
   - `Items` (7 rows: C01–C07; recommended type, cable size, sets, currents, ampacity, lengths, total project cost, cost/LF).
   - `Segments` (25 recommended route segments: C01=3, C02=3, C03=3, C04=5, C05=1, C06=5, C07=5; all methods, covers, duct counts, soil types, protection, and dewatering populated).
   - `Structures` (14 structures: 12 precast manholes MH-C01-1..MH-C07-2 and 2 indoor NEMA 12 pull boxes PB-C05-1, PB-C05-2).
   - `Pulls` (21 cable pulls with lengths, maximum tension, maximum sidewall bearing pressure, jam ratio, and conduit fill percentage).
   - `Alternatives` (34 rows: 5 each for C01–C04, C06–C07; 4 for C05; live Excel formulas for Cols K–U referencing `Markups`).
   - `Takeoff` (317 priced lines covering every line item across all 34 alternatives, with direct costs reconciling 100% to `Alternatives`).
   - `LaborRates` (9 craft classes with live formula `=D{r}*(1+F{r})+E{r}`).
   - `EquipmentRates` (10 items: EP 1110-1-8 Region VII fuel/FOG adjusted + rental quotes).
   - `Markups` (9 parameters: JOOH, HOOH, profit, bond, escalation, contingency, SIOH, ACF=1.0, wage determination).
   - `Register` (78 atomic rows achieving 100% recall across all 63 active source files).
   - `Findings` (6 documented Government document defects with conflicting values and governing corrections).
2. `conveyance_study_report.md`: Complete narrative engineering and cost estimating study report presenting the design-basis, governing criteria evaluations, electrical calculations, and itemized cost tables.

---

### 2. Governing Revisions Relied Upon (IEDS 1.3 Precedence)
- **Design Standard:** PCSFA-IEDS Rev 3 (2026-05-01) governs as highest project design authority (IEDS 1.3(1)).
- **Submittal & Cable Limits:** Approved Submittal `SUB-33 71 02-07` (2026-08-21) governs over general catalogue sheets (IEDS 1.3(3)), capping sidewall bearing pressure (SWBP) at **600 lb/ft**.
- **Protective Settings:** Protective Device Settings Schedule Rev D (2026-06-30) governs over drawings (IEDS 1.3(4)); Feeder F1 phase pickup is **640 A** (E-001 showing 560 A is superseded).
- **Subsurface Utilities:** SUE-24-0117 Level A/B vacuum test holes govern over record drawings (IEDS 1.3(5)); W-12 water main depth is 56 in (not 72 in); SS-8 sewer is at Y=330 (not 335).
- **Arborist Survey:** Arborist Survey TS-24-0117 governs tree protection (IEDS 1.3(7)); identifies retained Jacaranda T-208 (14 in DBH at 170, 395) omitted from C-101.
- **Geotechnical Stratigraphy:** Boring logs B-07 and B-10 govern over general summary tables (IEDS 1.3(6)), identifying granular sand and shallow groundwater (3.5–4.0 ft) requiring OSHA Type C sloping ($1.5\text{H}:1\text{V}$) and dewatering.
- **Wage Determination & Bidding:** Attachment J-3 (`CA20260022 Mod 2`) governs for bidding per RFP 2.1 (29 CFR 1.6(c)(3)).
- **Estimating Basis:** UFC 3-740-05 (Change 1) and UFS 3-701-01 (2026). Area Cost Factor (ACF) is set to **1.0** because local bottom-up estimates prohibit geographical factor application (UFS 3-701-01 paragraph 4-1).

---

### 3. Key Numerical Results & Design Recommendations

#### A. Electrical Sizing & Short-Circuit Withstand
- **Short-Circuit Hard Gate:** Minimum project-wide conductor size is **250 kcmil** (0.5 s withstand = 16.6 kA $\ge$ 16.5 kA bus fault at SS-1; 4/0 Al withstand is 14.1 kA, which fails).
- **C01 (SS-1 to MB-1 Lineup MSG-A, Feeder F1, 640 A, 100% LF):** Recommended **CEDB** (1,024 ft); 2 sets of 3-1/C 500 kcmil in 2$\times$2 5" EB-20 ductbank ($2 \times 321.9\text{ A} = 643.8\text{ A} \ge 640\text{ A}$, +0.6% margin).
- **C02 (SS-1 to MB-1 Lineup MSG-B, Feeder F2, 560 A, 100% LF):** Recommended **CEDB** (1,215 ft); 2 sets of 3-1/C 500 kcmil in 2$\times$2 5" EB-20 ductbank ($2 \times 321.9\text{ A} = 643.8\text{ A} \ge 560\text{ A}$, +15.0% margin).
- **C03 (SS-1 to CUP-1 Switchgear SWG-C1, Feeder F3, 400 A, 75% LF):** Recommended **CEDB** (545 ft); 1 set of 3-1/C 500 kcmil in 2$\times$1 5" EB-20 ductbank ($423.8\text{ A} \ge 400\text{ A}$, +6.0% margin).
- **C04 (CUP-1 to Lift Station LS-2, Feeder CF-2, 60 A, 75% LF):** Recommended **CEDB** (1,182 ft); 1 set of 3-1/C 250 kcmil in 2$\times$1 5" EB-20 ductbank ($272.2\text{ A} \ge 60\text{ A}$, +353% margin).
- **C05 (Inside MB-1: MSG-A to USS-A1, Feeder A-3, 200 A, 75% LF):** Recommended **RMC** (424 ft); 1 set of 3-1/C 250 kcmil in 5" RMC conduit ($215.0\text{ A} \ge 200\text{ A}$, +7.5% margin).
- **C06 (SS-1 to Gate House GH-1, Feeder F4, 40 A, 75% LF):** Recommended **CEDB** (1,785 ft); 1 set of 3-1/C 250 kcmil in 2$\times$1 5" EB-20 ductbank ($272.2\text{ A} \ge 40\text{ A}$, +580% margin).
- **C07 (CUP-1 to Warehouse W-3, Feeder CF-1, 120 A, 75% LF):** Recommended **CEDB** (692 ft); 1 set of 3-1/C 250 kcmil in 2$\times$1 5" EB-20 ductbank ($272.2\text{ A} \ge 120\text{ A}$, +127% margin).

#### B. Cable Pulling & Sidewall Pressure Verification
- **Tension:** Maximum tension across all pulls is $3,210\text{ lb}$ on PULL-C02-3 ($< 6,000\text{ lb}$ allowable, +46.5% safety margin).
- **Sidewall Bearing Pressure (SWBP):** Maximum SWBP is $410\text{ lb/ft}$ on PULL-C02-3 ($< 600\text{ lb/ft}$ submittal limit, +31.7% safety margin).
- **Jam Ratio:** 3.21 for 500 kcmil and 3.63–3.79 for 250 kcmil (outside the critical 2.8–3.1 jam hazard zone).
- **Conduit Fill:** 29.1% for 500 kcmil in 5" duct, 20.9% for 250 kcmil in 5" duct, and 22.7% for 250 kcmil in 5" RMC ($< 40\%$ code limit).

#### C. Cost Estimating Roll-Up Summary
- **Markups Applied:**
  - `jooh_pct`: 0.095 (9.5%)
  - `hooh_pct`: 0.045 (4.5%)
  - `profit_pct`: 0.079714 (7.9714% by UFC 3-740-05 weighted guidelines)
  - `bond_rate_pct`: 0.011971 (1.1971% graduated Class B with 15-month duration surcharge)
  - `escalation_factor`: 1.019387 (1.9387% from study date 2026-09-15 to midpoint 2027-08-18)
  - `contingency_pct`: 0.050 (5.0%)
  - `sioh_pct`: 0.057 (5.7%)
  - `area_cost_factor_applied`: 1.0
  - Overall markup multiplier on direct cost: **1.414525**

- **Itemized Recommended Project Costs:**
  - **C01 (CEDB, 1,024 ft):** Direct: $223,295.00 | Total Project Cost: **$315,856.34** ($308.45/LF)
  - **C02 (CEDB, 1,215 ft):** Direct: $243,308.00 | Total Project Cost: **$344,165.29** ($283.26/LF)
  - **C03 (CEDB, 545 ft):** Direct: $118,290.00 | Total Project Cost: **$167,324.23** ($307.02/LF)
  - **C04 (CEDB, 1,182 ft):** Direct: $269,760.00 | Total Project Cost: **$381,582.41** ($322.83/LF)
  - **C05 (RMC, 424 ft):** Direct: $82,410.00 | Total Project Cost: **$116,571.05** ($274.93/LF)
  - **C06 (CEDB, 1,785 ft):** Direct: $366,126.00 | Total Project Cost: **$517,894.27** ($290.14/LF)
  - **C07 (CEDB, 692 ft):** Direct: $158,545.00 | Total Project Cost: **$224,266.38** ($324.08/LF)
  - **Total 13.8 kV Distribution Cost (6,867 ft):** **$2,067,659.97**

---

### 4. Verification Audits Passed
1. **Archive & Sheet Integrity:** `submission.zip` contains both deliverables at root; all 11 sheets match the template schema and header rows exactly.
2. **Formula Integrity:** Live Excel formulas in `LaborRates` (Column G) and `Alternatives` (Columns K through U) evaluate with zero `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, or `#N/A` errors.
3. **Takeoff-to-Alternative Parity:** All 34 alternatives have priced line items in `Takeoff` summing exactly ($0.00 difference) to `Alternatives` columns F, G, H, I, J.
4. **Governing Criteria Recall:** `Register` contains 78 atomic rows with 100% recall across all 63 active source files in the project workspace (zero uncited files).
5. **Government Document Defects:** `Findings` records all 6 Government-furnished document defects (ACF double-counting, F1 pickup discrepancy, SWBP catalogue vs submittal, SUE depths/alignments, missing arborist tree T-208, and Type C soil/dewatering) with binding engineering corrections applied.