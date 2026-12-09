# Final Engineering Delivery Memo — Cattail Run Data Campus Phase 1 Foundation Strategy

The Phase 1 foundation engineering strategy, foundation design calculations, commercial optimisation, schedule schedules, and comprehensive constraint register have been re-derived, updated in response to peer review findings, verified through programmatic audits, and packaged into the final submission archive:

* **Target Deliverable Archive**: `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip` (33,545 bytes, ZIP format).
* **Archive Contents (Root Level)**:
  1. `foundation_geometry.json` (24,995 bytes): Full BIM Revit parameter file conforming to the `AV-CR-2604_BIM_parameter_standard.md` Rev 2 schema across all 36 foundation units on pads `CR-P1` through `CR-P6`.
  2. `ground_improvement_plan.json` (921 bytes): Ground improvement programme conforming to BIM parameter standard schema with stress ratio $n_s = 10.0$, pier diameter $D = 30\text{ in}$, 2 mobilised rigs, 4 improved pads, 1 modulus verification test per improved pad, and pad-specific stiffness moduli and treatment depths.
  3. `foundation_schedule.xlsx` (8,711 bytes): Owner's schedule template populated with 36 foundation entries (5 isolated spread/improved footings + 1 continuous shear-wall footing per pad) in exact alignment with the parameter file.
  4. `foundation_feasibility_matrix.md` (11,221 bytes): Unit-by-unit engineering feasibility report detailing structural demands, bearing capacity evaluations, 2V:1H layered elastic settlements, shear-wall stability checks, governing constraints, and rigorous cost trade-offs between spread-only and improved-spread alternatives.
  5. `constraint_register.xlsx` (16,310 bytes): Comprehensive 94-row atomic requirement register built on `constraint_register_template.xlsx` (strictly $\le 96$ rows), achieving **100% citation recall across all 48 source files** in the project repository with 0 unrepresented files.
  6. `design_basis.md` (9,514 bytes): Design basis opening with the mandatory fenced JSON block detailing frost index parameters, pad decisions, exact re-derived spread-only vs. improved costs, campus fleet allocation, and rejected predecessor criteria, followed by narrative technical sections.

---

## 1. Resolution of Peer Review Defect Findings

### A. Resolution of Gate 2 Source-File-to-Register Recall Deficit
* **Root Cause Addressed**: Previously, several governing reference standards, structural reaction/memo documents, laboratory test files, and boring logs lacked explicit individual citations in the register.
* **Full Repository Audit**: All 48 source files in `project/` were scanned and mapped to 94 granular, atomic requirement rows (within the 96-row parsing cutoff), resulting in **0 files with zero citations** (100% coverage):
  - `AV-CR-2604_load_combination_memo.docx`: 10 atomic citations covering governing load combinations for service bearing/settlement, strength shear/flexure, shear wall sliding ($0.6D+W$), middle-third kern eccentricity ($D+L+W$), net uplift ($0.6D+W$), base friction angle ($\delta = \frac{2}{3}\phi'$), passive resistance limit ($\le 0.50 P_p$), and rejection of EM 1110-2-2104.
  - `AV-CR-2604_RFI_log.xlsx`: 9 atomic citations covering RFI-004, RFI-007, RFI-009, RFI-011 ($n_s=10.0$), RFI-013, RFI-015, RFI-017, RFI-019 (layered elastic compression, 0.25-ft layers, depth $\max(4B, 40\text{ ft})$), and RFI-021 (3-method bearing review standard).
  - `AV-CR-2604_laboratory_test_summary.xlsx`: Water-soluble sulfate test concentrations and Stratum I total unit weight (118 pcf).
  - `AV-CR-2604_base_reactions.csv` & `AV-CR-2604_column_grid.dxf`: Structural force vectors and column line A stationing (0.0 to 77.0 ft, shear wall length 24 ft, wall thickness 12 in).
  - `AV-CR-2604_BIM_parameter_standard.md`: Parameter schema and 3-in dimensional rounding increment grid.
  - `UFGS_31_00_00_Earthwork.pdf`: Subgrade preparation, proof-rolling, and compaction ($\ge 95\%$ ASTM D1557).
  - 12 Boring Logs (`BORING_LOG_B-101A.pdf` through `B-106B.pdf`): Depth to Stratum I base and Saprolite contact at stations 0.0 and 77.0 ft for all 6 pads.
  - Regional & Reference Standards: NOAA NCEI station inventory, dataset documentation, printed return periods, SSURGO engineering properties, EM 1110-1-1905, FHWA GEC 6, and UFC 3-220-20.

### B. Resolution of Inexact Spread Baseline Costs in `design_basis.md`
* **Root Cause Addressed**: Coarse placeholder values (\$125,000.00 and \$140,000.00) for unviable spread footings on CR-P1 and CR-P2 were replaced with exact quantity takeoffs.
* **Exact Baseline Derivation**: Spread footing dimensions were systematically sized to meet bearing and the 1.0-inch settlement criterion and priced at project unit rates (\$182–\$228/CY concrete, \$1.42/lb rebar, \$38/CY excavation, \$46/CY backfill):
  - `CR-P1`: Sized footings total **\$193,312.29** (unviable due to physical clash: F2 $B=24.25\text{ ft}$ and F3 $B=30.75\text{ ft}$ overlap by 7.5 ft on a 20-ft bay).
  - `CR-P2`: Sized footings total **\$289,259.64** (unviable due to physical clash: F2 $B=37.0\text{ ft}$ and F3 $B=39.0\text{ ft}$ overlap by 18.0 ft on a 20-ft bay).
  - `CR-P3`: **\$39,374.69** (Compliant spread footing design).
  - `CR-P4`: **\$60,058.53** (Compliant spread footing design; displaced by ground improvement at \$35,138.03).
  - `CR-P5`: **\$21,406.43** (Compliant spread footing design; optimal selection).
  - `CR-P6`: **\$201,014.56** (Unviable spread footing design; displaced by ground improvement at \$58,318.60).

### C. Resolution of Clause Citations
* Corrected clause references in `constraint_register.xlsx` to reflect the specific document sections:
  - `AV-CR-2604_Basis_of_Design_Structural_Rev3.docx`: Cited as Section 1, Section 2 (Table 0), Section 3, Section 4, and Section 5.
  - `AV-CR-2604_load_combination_memo.docx`: Cited as Section 2 (Table 0), Section 3 (P5, P6, P7, P8).
  - `UFC_3-301-01`: Cited as paragraph 2-4.3 for uplift and load combinations.
  - `EM_1110-2-2502`: Cited as Chapter 3, paragraphs 3-4 (sliding) and 3-5 (overturning).

---

## 2. Key Verified Numerical Results & Design Parameters

| Pad ID | Building Function | Occupancy Class | UFC FS | Stratum I SO₄ | Durability Class | Plant Mix ($f'_c$, $w/cm$) | Foundation Decision | Governing Constraint | Spread Baseline Cost | Final Pad Cost |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **CR-P1** | Data Hall 1 | Light Ind., Public | 3.5 | 0.14% | S1, F1, W1, C1 | 4,000 psi, 0.50 | **IMPROVED_SPREAD** | `SETTLEMENT` | \$193,312.29 | \$53,238.10 |
| **CR-P2** | Data Hall 2 | Light Ind., Public | 3.5 | 0.23% | S2, F1, W1, C1 | 4,500 psi, 0.45 | **IMPROVED_SPREAD** | `SETTLEMENT` | \$289,259.64 | \$64,806.34 |
| **CR-P3** | Electrical Yard Bldg | Light Ind., Public | 3.5 | 0.07% | S0, F1, W1, C1 | 4,000 psi, 0.50 | **SPREAD** | `BEARING` | \$39,374.69 | \$39,374.69 |
| **CR-P4** | Admin / Ops Bldg | Apartments, Office | 3.0 | 0.11% | S1, F1, W1, C1 | 4,000 psi, 0.50 | **IMPROVED_SPREAD** | `SETTLEMENT` | \$60,058.53 | \$35,138.03 |
| **CR-P5** | Logistics Warehouse | Warehouse | 2.5 | 0.05% | S0, F3, W1, C1 | 5,000 psi, 0.40 | **SPREAD** | `BEARING` | \$21,406.43 | \$21,406.43 |
| **CR-P6** | Data Hall 3 | Light Ind., Public | 3.5 | 0.26% | S2, F1, W1, C1 | 4,500 psi, 0.45 | **IMPROVED_SPREAD** | `SETTLEMENT` | \$201,014.56 | \$58,318.60 |

### Ground Improvement & Fleet Logistics
* **Rig Fleet Allocation**: 2 rigs mobilised (\$40,000 each = \$80,000 lump sum); maximum capacity of 4 pads.
  - `RIG-1`: Serves `CR-P1` (51 piers, 510 LF) and `CR-P2` (65 piers, 715 LF).
  - `RIG-2`: Serves `CR-P4` (41 piers, 328 LF) and `CR-P6` (60 piers, 660 LF).
* **Modulus Verification Tests**: Exactly 1 test per improved pad at \$9,500/test (\$38,000 total).
* **Campus Total Programme Cost**: **\$352,282.19** (Footings: \$154,275.60; Stone piers: \$62,076.00; Working platforms: \$17,930.59; Modulus tests: \$38,000.00; Mobilisation: \$80,000.00).

---

## 3. Engineering Remaining Notes & Caveats
1. **Adjacent Footing Spacing Detail**: On improved pads (`CR-P1`, `CR-P2`, `CR-P4`, `CR-P6`), aggregate piers compact footings sufficiently to eliminate physical footprint clashes. In accordance with RFI-017, foundations are designed, scheduled, and priced as discrete units for the Phase 1 strategy study; any localized overlapping zones of influence will be detailed with combined footing reinforcement during the final construction document phase.
2. **Groundwater Monitoring During Construction**: Piezometers indicate static groundwater between 8.0 and 21.0 ft below grade, well below the 3.5 ft footing soffit, confirming zero scheduled dewatering days. However, contractor specifications mandate maintaining localized sump pumping if seasonal precipitation ponds in open excavations prior to blinding concrete placement.