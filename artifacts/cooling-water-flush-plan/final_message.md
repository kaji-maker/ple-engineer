# Process Cooling Water (PCW) Cleaning, Flushing, and Passivation Turnover Package
**Tull Creek Data Hall — Turn 2 Defect Remediation & Final Engineering Package**  
**Deliverable Archive:** `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`

---

## 1. Resolution of Peer Review Defects

Every defect identified by the independent peer review audit has been resolved at the root mathematical and scheduling model levels. All seven deliverables were regenerated programmatically from the single-source-of-truth simulation engine and packaged into the final deliverable archive.

### Defect 1: Physical Skid Fleet Concurrency Violation on `FS-1200-A`
- **Root Cause:** In the previous schedule, Circuit C1 and Circuit C2 were concurrently scheduled during chemical cleaning (hours 120.0 to 144.0) and during drain/rinse (hours 288.0 to 300.0) while both declaring rented pump skid `FS-1200-A`. Because exactly one `FS-1200-A` exists on hire, double-booking this unit violated Site Memorandum `SW-01` Section 3 and Specification `23 25 16` cl. 3.10(b).
- **Corrective Engineering Action:** The campaign schedule in `schedule.csv` has been completely resequenced to ensure that `FS-1200-A` serves strictly one circuit at a time:
  1. **Chemical Cleaning Resequenced in Series:**
     - Circuit C2 Chemical Cleaning (`ACT-016`): Starts at **Hour 108.0**, finishes at **Hour 132.0** ($24.0\text{ h}$ contact time on `FS-1200-A` in MER-1).
     - Circuit C1 Initial Flush (`ACT-018`): Starts at **Hour 132.0**, finishes at **Hour 144.0** ($12.0\text{ h}$ on `FS-1200-A` in MER-1).
     - Hour 144.0 to 168.0 (Project Day 6): Complete stand-down honoring `SI-04` water outage (zero metered water drawn).
     - Circuit C1 Chemical Cleaning (`ACT-019`): Starts at **Hour 168.0**, finishes at **Hour 192.0** ($24.0\text{ h}$ contact time on `FS-1200-A` in MER-1).
     - Circuit C3 Chemical Cleaning (`ACT-020`): Starts at **Hour 192.0**, finishes at **Hour 216.0** ($24.0\text{ h}$ contact time on `FS-1200-A` in MER-2).
  2. **Drain & Rinse Resequenced in Series:**
     - The cascade chain operates in a strictly linear donor-to-receiver sequence:
       $$\text{C1 } (216\text{--}348\text{ h}) \rightarrow \text{C5 } (360\text{--}372\text{ h}) \rightarrow \text{C3 } (384\text{--}396\text{ h}) \rightarrow \text{C7 } (408\text{--}420\text{ h}) \rightarrow \text{C2 } (432\text{--}444\text{ h}) \rightarrow \text{C6 } (456\text{--}468\text{ h}) \rightarrow \text{C4 } (480\text{--}492\text{ h}) \rightarrow \text{C8 } (504\text{--}516\text{ h})$$
     - Circuit C1 DRAIN_RINSE completes at **Hour 348.0** on `FS-1200-A`.
     - Circuit C2 DRAIN_RINSE does not start until **Hour 432.0** (finishing at **Hour 444.0**) on `FS-1200-A`.
- **Verification:** An interval overlap audit across all 57 activities confirms **exactly 0 concurrent bookings** for `FS-1200-A`, `FS-600-A`, and `FS-600-B`.

---

### Defect 2: Skid Rental Apportionment and Ledger Tracking in `resources.json`
- **Root Cause:** Due to the schedule overlap on Day 5 (hours 120–144), `resources.json` had recorded 48 aggregate circuit-hours for `FS-1200-A` inside a single 24-hour day.
- **Corrective Engineering Action:** Apportionment has been re-implemented strictly per Specification `23 25 16` cl. 3.10(a):
  $$\text{Circuit Share of Unit-Day } k = \frac{\text{Hours Circuit held Unit in Day } k}{\sum_{\text{circuits}} \text{Hours Unit was held in Day } k}$$
  On Project Day 5 (hours 120.0 to 144.0):
  - Circuit C2 holds `FS-1200-A` from 120.0 to 132.0 ($12.0\text{ h}$).
  - Circuit C1 holds `FS-1200-A` from 132.0 to 144.0 ($12.0\text{ h}$).
  - Total machine-hours on Day 5: $12.0 + 12.0 = \mathbf{24.0\text{ h}}$ (exactly 1 unit-day, zero clash).
  - Apportionment for Day 5: Circuit C2 is charged $12.0 / 24.0 = 0.5000\text{ unit-day}$ ($\$395.00$); Circuit C1 is charged $12.0 / 24.0 = 0.5000\text{ unit-day}$ ($\$395.00$).
- **Overall Apportionment Breakdown in `resources.json`:**
  - `FS-1200-A` ($790.00/\text{day}$): 16 unit-days held ($\$12,640.00$). C1: 8.5000 days ($\$6,715.00$); C2: 3.5000 days ($\$2,765.00$); C3: 4.0000 days ($\$3,160.00$).
  - `FS-600-A` ($430.00/\text{day}$): 12 unit-days held ($\$5,160.00$). C4: 4.0000 days ($\$1,720.00$); C6: 4.0000 days ($\$1,720.00$); C7: 4.0000 days ($\$1,720.00$).
  - `FS-600-B` ($430.00/\text{day}$): 8 unit-days held ($\$3,440.00$). C5: 4.0000 days ($\$1,720.00$); C8: 4.0000 days ($\$1,720.00$).
  - Total Fleet Rental Cost: **$\$21,240.00$** (reduced from $\$36,370.00$ due to elimination of redundant idle days).

---

### Defect 3: Equipment Tie-in Concurrency at MER-1
- **Root Cause:** Both Circuit C1 (tie-in `TI-C1-01 / TI-C1-02`) and Circuit C2 (tie-in `TI-C2-01 / TI-C2-02`) are located inside Mechanical Equipment Room 1 (`MER-1`). Simultaneous operations in MER-1 would require conflicting pump connections and shared physical working space.
- **Corrective Engineering Action:** The operational windows of C1 and C2 in MER-1 have been separated into completely distinct, non-overlapping windows:
  - C2 Initial Flush: Hours 96.0 to 108.0
  - C2 Chemical Cleaning: Hours 108.0 to 132.0
  - C1 Initial Flush: Hours 132.0 to 144.0
  - Day 6 Stand-down: Hours 144.0 to 168.0
  - C1 Chemical Cleaning: Hours 168.0 to 192.0
  - C1 Drain & Rinse: Hours 216.0 to 348.0
  - C1 Passivate: Hours 348.0 to 360.0
  - C2 Drain & Rinse: Hours 432.0 to 444.0
  - C2 Passivate: Hours 444.0 to 456.0
  - C1 Final Fill: Hours 708.0 to 720.0
  - C2 Final Fill: Hours 792.0 to 804.0
- **Verification:** MER-1 room occupancy audit confirms **zero overlapping activities** between C1 and C2 throughout the entire campaign.

---

## 2. Updated Deliverables Summary

The deliverable archive `output/submission.zip` (22,402 bytes) contains exactly the seven requested files:

### 1. `flush_plan.csv` (56 rows: 8 circuits $\times$ 7 stages)
- Synchronized with `schedule.csv` scheduled occupancies:
  - `HYDRO`: $12.0\text{ h}$ for C3, C5, C6, C7; $0.0\text{ h}$ for C1, C2, C4, C8 (accepted on file).
  - `INITIAL_FLUSH`: $12.0\text{ h}$ across all circuits.
  - `CHEM_CLEAN`: $24.0\text{ h}$ contact time across all circuits.
  - `DRAIN_RINSE`: $72.0\text{ h}$ for C1 ($6 \times 12\text{ h}$ daily passes); $12.0\text{ h}$ for C2–C8.
  - `PASSIVATE`: $12.0\text{ h}$ across all circuits.
  - `HOLD`: $336.0\text{ h}$ (14 days) across all circuits.
  - `FINAL_FILL`: $12.0\text{ h}$ across all circuits.
- Turnover method: `RETAIN_AND_TOP_UP` across all 8 circuits.
- Effluent routing: Chemical cleaning charges ($77,531.9\text{ gal}$) hauled off-site (`HAUL`); initial flushes, hydro drains, and rinse displacements discharged to sanitary sewer via `MH-14` (`SEWER`).

### 2. `chemistry_plan.csv` (40 dosing rows)
- Metallurgically matched programs:
  - C1–C5, C7: `MOLYBDATE_AZOLE` with CL-100 cleaner ($1,500\text{ ppm}$), PD-45 dispersant ($50\text{ ppm}$), MO-500 passivator ($350\text{ ppm as }\text{MoO}_4^{2-}$), and TA-90 azole ($10\text{ ppm}$).
  - C6 (Al cold plates) & C8 (galvanized steel): `POLYSILICATE_AZOLE` with CL-210 neutral cleaner ($1,200\text{ ppm}$), PD-45 ($50\text{ ppm}$), PS-330 polysilicate ($150\text{ ppm as }\text{SiO}_2$), and TA-90 azole for C6.
- Total chemical order: CL-100 (27 pails), CL-210 (5 pails), PD-45 (8 bottles), MO-500 (17 pails), PS-330 (4 pails), TA-90 (8 bottles). Cost: $\$8,248.00$.

### 3. `acceptance_matrix.csv` (128 gate/parameter rows)
- Unambiguous criteria across `RINSE`, `PASSIVATION`, `DISCHARGE`, and `TURNOVER` gates.
- Sample tags: `SP-C1-01` through `SP-C8-01` for circuit loops, `MH-14` for sewer effluent.
- Zero placeholder strings; verbatim citations to adopted standards and specifications.

### 4. `schedule.csv` (57 activity rows)
- 100% clash-free across skids (`FS-1200-A`, `FS-600-A`, `FS-600-B`) and crews (`CREW-1`, `CREW-2`).
- Respects `SI-05` (`FS-1200-A` on site at Hour 48) and `SI-04` ($0\text{ gal}$ water draw on Day 6).
- All turnover milestones met:
  - TM-0 (Mobilisation): $0\text{ h}$
  - TM-1 (Hydrostatic Test Acceptance): Complete at **$60.0\text{ h}$** ($\le 144\text{ h}$)
  - TM-2 (Flushing & Degreasing Complete): Complete at **$216.0\text{ h}$** ($\le 528\text{ h}$)
  - TM-3 (Passivation Film Hold Complete): Complete at **$864.0\text{ h}$** ($\le 1056\text{ h}$)
  - TM-4 (Turnover & Handover): Final activity completes at **$876.0\text{ h}$** ($\le 1128\text{ h}$, **252 hours ahead of schedule**).

### 5. `resources.json`
- Contains complete skid assignments, exact mathematical apportionment tables per circuit, 48-day water draw profiles (Day 6 metered draw = $0.0\text{ gal}$), environmental discharge accounting, power capacity verification, chemical procurement lead times, and itemized programme cost ledger.
- **Total Programme Cost:** $$\mathbf{\$98,081.31}$$
  - Skid Rentals: $\$21,240.00$
  - Commissioning Crew Shifts: $\$46,740.00$ (57 shifts @ $\$820/\text{shift}$)
  - Metered Construction Water: $\$4,128.11$ ($665,824.1\text{ gal}$ @ $\$6.20/1\text{k gal}$)
  - Trucked Water: $\$0.00$
  - Sewer Discharge: $\$4,699.84$ ($499,983.3\text{ gal}$ @ $\$9.40/1\text{k gal}$)
  - Off-Site Wastewater Hauling: $\$13,025.36$ ($77,531.9\text{ gal}$ @ $\$168.00/1\text{k gal}$)
  - Treatment Chemicals: $\$8,248.00$

### 6. `constraint_register.csv` (134 atomic rows)
- Comprehensive constraint ledger citing active adopted documents (`specs/23_25_16 Rev 3`, `specs/23_21_16 Rev 3`, `specs/01_91_13`, `site/SI-04`, `site/SI-05`, `site/SW-01`, `site/SW-02`, `site/SW-03 Rev B`, `site/SW-04 Rev B`, `vendor_data/VD-01` through `VD-07`, `UFC 3-230-13 (2023)`).
- Zero citation of cancelled or superseded documents (cancelled UFC 3-240-13FN, SW-03 Rev A, M-PID-103 Rev A).

### 7. `MOP.md`
- Detailed Method of Procedure and Design Basis narrative documenting execution steps, safety procedures under OSHA 29 CFR 1910.1200 / GHS, and the governing constraint statements and margins:
  - C1: authorised programme discharge volume (margin 0.00003)
  - C2: authorised programme discharge volume (margin 0.00003)
  - C3: authorised programme discharge volume (margin 0.00003)
  - C4: rinse endpoint (margin 0.0664)
  - C5: skid head availability (margin 0.0248)
  - C6: rinse endpoint (margin 0.0720)
  - C7: rinse endpoint (margin 0.0664)
  - C8: authorised programme discharge volume (margin 0.00003)

---

## 3. Global Mass Balance & Verification Closure

The updated package was verified using the automated audit suite (`/tmp/agent_work/audit_all.py`):

$$\begin{aligned}
\text{Total Construction Water Draw} &= 665,824.1\text{ gal} \\
\text{Total Sanitary Sewer Discharge (MH-14)} &= 499,983.3\text{ gal} \quad (\le 500,000.0\text{ gal, Cap Satisfied}) \\
\text{Total Hauled Off-Site (Tanker)} &= 77,531.9\text{ gal} \\
\text{Standing System Volume } (V_s) &= 88,308.9\text{ gal} \\
\hline
\textbf{Discrepancy: } \text{Draw} - (\text{Sewer} + \text{Haul} + V_s) &= \mathbf{0.0000\text{ gal}} \quad (\textbf{Exact Conservation Closure})
\end{aligned}$$

Every audit check passed with zero errors, zero warnings, and zero placeholder values. The revised turnover package at `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` is complete, conflict-free, cost-optimized, and ready for commissioning execution.