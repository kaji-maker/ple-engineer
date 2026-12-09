# Engineering Review and Determination: Permission to Operate (PTO)
**Facility:** Corwyn Office Complex PV (Application PXA-2023-0629, Feeder ALN-072)  
**Customer:** Corwyn Realty Partners  
**Addressee:** Lena Kovalchuk, Shift Supervisor, System Operations Center (SOC)  
**Reviewing Authority:** Reviewing Engineer (P.E.), DER Program Office, Alleniom Utilities  
**Effective Review Date:** July 14, 2025  
**Requested PTO Date:** August 4, 2025  

---

### Executive Determination Summary

**Determination:** **PERMISSION TO OPERATE (PTO) CAN ISSUE ON AUGUST 4, 2025.**

Based upon an exhaustive engineering audit of the facility record as it stands at July 14, 2025, **zero substantive engineering, technical, legal, equipment listing, or administrative obstacles** stand in the way of issuing Permission to Operate on August 4, 2025. All prerequisite requirements under the Interconnection Service Agreement (`ISA-Corwyn-Office-Complex`), adopted electrical codes (NEC 2023), Alleniom Standards (`DIS-01 Rev 4`, `DPS-07 Rev 2`, `TCS-02 Rev 1`), equipment listing policies (`CEL-2025-Q2`, `ENG-PRC-014`), and the APUC Interconnection Tariff (§12) have been verified complete, accepted, and in full compliance.

---

### Scope Demarcation: Matters Under Separate Review

Per established utility program governance and explicit task instruction, the following four matters are maintained outside these records and are under separate review by designated engineering groups:
1. **Utility RTU and POI Recloser Installation & Commissioning Tests:** Under the jurisdiction of SCADA/EMS Engineering (Marcus Deele) and Distribution Protection Engineering.
2. **POI Recloser Protection Settings & Coordination Study:** Under the jurisdiction of Distribution Protection Engineering (N. Achterberg, P.E.), which issued them and maintains them outside these records.
3. **Interconnection Queue Position & Tracking:** Maintained by Interconnection Studies (Meera Vellanki) under weekly queue reports.
4. **System Impact Study & Feeder Operating Conditions:** Maintained directly by the DER Planning Group (Ivo Grantham).

*Nothing else is under separate review.* All remaining technical and administrative matters governing PTO have been evaluated.

---

### Governing Technical Basis of the Record (as of 07/14/2025)

1. **Interconnection Service Agreement (ISA):**
   * Fully executed on September 12, 2024 between Alleniom Utilities (Dana Whitcomb, DER Program Manager) and Corwyn Realty Partners (Nadia Ferreira-Holt, Director of Property Operations) for 700 kW ac nameplate export capacity onto Feeder ALN-072 via a 750 kVA pad-mounted transformer (T-1).
   * All customer commitments under Articles 2, 4, 5, and 6 are complete.
2. **Authority Having Jurisdiction (AHJ) Final Approval:**
   * City of Wrenford Department of Inspections issued Electrical Permit `WEP-25-0317` on 05/27/2025 to Brantley Electric Company (Lic. #EC-12306).
   * All intermediate inspections (underground, ground ring/pads, canopy rough-in, equipment set) were approved.
   * On 07/02/2025, Chief Electrical Inspector Dolores Achebe conducted the final inspection and issued the **Certificate of Final Approval** with zero corrections under NEC 2023, formally authorizing energization and parallel operation upon utility permission.
3. **Certified Equipment List (CEL) & Hardware Verification:**
   * Generation equipment consists of five (5) Vexlar Energy model VX-140C three-phase string inverters (140 kW ac each, 700 kW total).
   * Inverter model VX-140C is actively listed on `CEL-2025-Q2` (effective 04/30/2025, Inverters tab, row 18; carried forward from `CEL-2024-Q4`).
   * Manufacturer Certificate of Conformance `VX-CC-25-0522` (dated 05/22/2025) is on file from Calderon Testing Laboratories (`CTL-24-1187`), certifying full compliance with UL 1741-SB (3rd Ed.) and IEEE 1547-2018 Category III / Category B.
   * DC string open-circuit voltage at design minimum ambient temperature (-24°C) is 958.6 Vdc (within 1,000 Vdc inverter limit). Inverter output conductor ampacity (4/0 AWG Cu, 236.6 A at 40°C ambient) exceeds the 125% continuous requirement (210 A).
4. **Witness Testing Execution & Passing Disposition (WT-0629-01):**
   * Under `ENG-PRC-014 §4.1`, because switchboard `SWBD-PV` molded-case circuit breakers serve protective trip functions and are not listed on the CEL, a utility witness test was mandatory.
   * Witness test was executed on site on 07/08/2025 under switching order `DO-2025-0677` by Alleniom DER Field Engineer M. Halbrook, P.E. (`AFE-1042`), with Commissioning Coordinator S. Rennick, Brantley Electric (K. Osei), and Vexlar Energy (T. Lindgren).
   * Certified calibrated instruments (Hioki PQ3198 s/n 2204189 and Fluke 1738 s/n 4892014) verified:
     - IEEE 1547-2018 Category III setpoints and PF 1.00: **Pass**.
     - Protective trip functions (OV2, OV1, UV2, UV1, OF2, OF1, UF2, UF1) across all 5 inverters: **Pass**.
     - Visible-break lockable AC disconnects `AD-C1` through `AD-C5`: **Pass**.
     - Facility anti-islanding primary trip: Cleared in 0.39 s – 0.46 s across all inverters (well within the statutory 2.00 s maximum ceiling): **Pass**.
     - Reconnection / enter-service delay: Stabilized through 300 s window, reconnecting at 301 s – 304 s (satisfying $\ge 300\text{ s}$ requirement): **Pass**.
   * Witness Test Record `WT-0629-01` was signed with an overall disposition of **PASS**.
5. **Telemetry & SCADA Integration (TCS-02 §5):**
   * As a Category 2 commercial export site (700 kW), utility-owned RTU telemetry is required under `TCS-02 §2`.
   * Utility RTU installed and powered from dedicated station-service circuit `PP-1` backed by an online 1.5 kVA UPS providing 5.5 hours autonomy (exceeding the 4.0-hour requirement in `TCS-02 §3.4`).
   * Point-to-point and SCADA data validity accepted by Marcus Deele (SCADA/EMS Engineering) on 07/08/2025.
   * Telemetry live at the SOC confirmed by SOC Shift Supervisor Lena Kovalchuk on 07/08/2025.
   * The site is **not** on the SOC PTO-Hold Log (which holds seven sites awaiting scarce utility equipment).
6. **Revenue Metering:**
   * Primary bidirectional metering package `RM-0629` set and verified by Alleniom Metering on 07/08/2025.
7. **Commissioning Checklist Execution (CX-CW-01 Rev 2):**
   * Finalized and signed by DER Commissioning Coordinator S. Rennick on 07/14/2025, confirming all 13 prerequisite milestones are closed.
8. **Queue & Financial Ledger Integrity:**
   * Active Queue Report (dated 07/14/2025, row 18) confirms status as `commissioning`.
   * Construction Work-Order Payment Ledger reflects an open balance of **$0.00**.
   * Zero listings on the Abnormality Hold List, Standards Conflict Hold List, or Tariff §12.4 Withdrawal Notice Log.

---

### Record Obstacles & Action Settlement Ledger Before / At PTO

Because no substantive defects exist, the remaining matters are routine operational and administrative execution tasks scheduled for on or before August 4, 2025:

| Settlement Action Item | Governing Standard / Basis | Responsible Party | Feasibility & Timeline | Execution Protocol |
| :--- | :--- | :--- | :--- | :--- |
| **1. Formal Written PTO Letter** | ISA §6.2;<br>Tariff §12.6 | System Operations Center (Lena Kovalchuk) / DER Program Office | **Can be completed on or before 08/04/2025** | Draft, execute, and deliver formal written Permission to Operate authorization letter to Corwyn Realty Partners (Nadia Ferreira-Holt), authorizing commercial parallel generation effective August 4, 2025. |
| **2. Real-Time Telemetry Re-Verification** | TCS-02 §5(c) | SOC Shift Supervisor on duty (Lena Kovalchuk) | **Can be completed immediately prior to release on 08/04/2025** | Confirm on the SCADA operator display at the exact moment of PTO release that all analog values and status points from `RTU-0629` remain active, unflagged, and valid (confirming continuous telemetry since 07/08/2025). |
| **3. Switching Order & First Parallel Supervision** | ISA §6.3;<br>DPS-07 §6.3 | System Operations Center & Distribution Operations | **Can be completed on 08/04/2025** | Issue operational switching order to close/enable the POI recloser under active SCADA supervision, observing the site's initial parallel cutover with Feeder ALN-072. |
| **4. Customer Site Readiness & Insurance Maintenance** | ISA §8.1,<br>§11.3 | Corwyn Realty Partners (N. Ferreira-Holt) & Brantley Electric | **Can be completed before 08/04/2025** | Maintain physical readiness of customer equipment (`SWBD-PV` main, `AD-C1`–`C5`); ensure designated operating representative (Property Operations, (612) 555-0827) is available to coordinate with SOC on the morning of 08/04/2025; maintain active $2,000,000 CGL insurance on file. |
| **5. Interconnection Queue & File Archive Closeout** | Tariff §12.7;<br>ENG-PRC-014 §4.3 | DER Program Office (Meera Vellanki / S. Rennick) | **Can be completed on 08/04/2025 or within weekly queue cycle** | Transition master Interconnection Queue status from `commissioning` to `in-service / operational`; archive complete commissioning record (`CX-CW-01`, `WT-0629-01`, `WEP-25-0317`, PTO letter) in permanent facility files. |

---

### Deliverables Generated & Verification Summary

1. **Word Document Deliverable:**
   * **Path:** `/filesystem/Corwyn_PTO_Memo.docx`
   * **File Size:** 45,723 bytes (55 paragraphs, 3 formatted compliance tables, formal P.E. signature block).
   * **Content Verification:** Fully programmatic generation verified; contains exhaustive background, scope demarcation for the four excluded matters, itemized compliance evidence, the complete 5-point action settlement ledger, and the P.E. signature block.
2. **OpenProject Work Package Deliverable:**
   * **Project:** DER Program Backlog Review (Project ID: `3`, identifier: `der-backlog-review`)
   * **Work Package ID:** `#47`
   * **Subject:** `Corwyn Office Complex PV (PXA-2023-0629) — Permission to Operate (PTO) Review & Determination`
   * **Type:** Task (`id: 1`)
   * **Priority:** High (`id: 9`)
   * **Assignee:** Lena Kovalchuk (`id: 13`)
   * **Start Date / Due Date:** `2025-07-14` / `2025-08-04`
   * **Description:** Comprehensive markdown register containing the formal determination, technical basis, scope boundary notes, and the full settlement action ledger detailing required tasks for SOC, Corwyn Realty Partners, and the DER Program Office.
3. **Workspace Hygiene & Container Audit:**
   * All intermediate scripts and analysis files isolated strictly to `/tmp/agent_work/`.
   * Programmatic inspection via `/tmp/agent_work/audit_all.py` passed 100% of validation assertions.