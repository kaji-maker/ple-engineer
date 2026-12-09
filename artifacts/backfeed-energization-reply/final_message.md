# Engineering Review & Determination Memo: Halbray Field Solar Site 3 Pre-PTO Backfeed Request

**Evaluation Date:** July 14, 2025  
**Reviewing Engineer:** Senior Licensed Professional Engineer, DER Program Office / Commissioning, Alleniom Utilities  
**Project Application ID:** PXA-2024-0002 | **Agreement ID:** ISA-Halbray-Field-Site-3  
**Interconnection Feeder:** Feeder ALN-159 (13.2 kV Distribution Feeder)  
**Deliverable Generated:** `/filesystem/Halbray_Backfeed_Reply.docx`  
**OpenProject Tracking:** Work Package #47 in *DER Program Backlog Review* (Project ID: 3)

---

## 1. Executive Determination & Plain Answer to Applicant

In response to Imogen Strathe's inquiry of July 9, 2025 ("*Please confirm the date, or tell us what stands in the way*"):

- **Can we energize on July 29, 2025?**  
  **We cannot unconditionally confirm energization on July 29, 2025, as of today, July 14, 2025.**  
  However, all utility-side infrastructure and technical reviews under our commissioning remit are **100% complete and accepted**. Therefore, **energization can proceed on July 29, 2025**, contingent upon Halbray Community Solar LP and its electrical contractor, Tamsworth Electrical Constructors Inc., satisfying the three governing pre-energization prerequisites detailed below prior to that date.

- **The Governing Engineering and Legal Basis:**  
  Electrical Permit **EP-25-0418**, issued on May 12, 2025, by the Kelloway Township Building Department under the 2023 National Electrical Code (NFPA 70 / Township Ordinance 2024-03), explicitly mandates as a special condition:  
  $$\text{"No permitted work shall be energized before final approval."}$$  
  As of July 14, 2025, the final electrical inspection has not taken place (it is booked for July 24, 2025), and no Certificate of Final Approval has been issued. Energizing an unapproved electrical installation from the utility grid violates local municipal ordinances, adopted national safety codes (NEC Article 90.4 / 100), APUC Electric Tariff Vol. III §12, and Alleniom DER Interconnection Standard DIS-01 Rev 4.

---

## 2. What Stands in the Way: Governing Blockers, Basises & Required Actions

| Blocker / Prerequisite | What It Rests On | Action Required Before 07/29/2025 | Responsible Entity |
| :--- | :--- | :--- | :--- |
| **1. Kelloway Township Final Electrical Approval (Permit EP-25-0418)** | Mandatory condition on Electrical Permit EP-25-0418; NFPA 70 (NEC 2023 edition) pursuant to Kelloway Township Ordinance 2024-03; Alleniom DIS-01 Rev 4 §6.1; APUC Tariff Vol. III §12. | Tamsworth Electrical Constructors Inc. (Alleron Lic. #EC-11847) must host and pass the final inspection scheduled for **Thursday, July 24, 2025**, with Electrical Inspector Graham Telford, secure the signed **Certificate of Final Approval**, and transmit an official copy to Alleniom Commissioning (`s.rennick@alleniom.com`) by **12:00 PM on Friday, July 25, 2025**. | Tamsworth Electrical Constructors Inc. / Halbray Community Solar LP |
| **2. Pre-PTO Inverter Disablement & Lockout Certification** | Interconnection Service Agreement (ISA-Halbray-Field-Site-3, Section *Pre-PTO Backfeed*); APUC Tariff Vol. III §12.6; IEEE 1547-2018; DIS-01 Rev 4. (*Backfeed power is authorized strictly for auxiliary loads, tracker power, and diagnostic checks; zero parallel generation or grid export is permitted prior to written PTO.*) | Halbray and Tamsworth must submit written engineering certification confirming that all twelve (12) string inverters (2.3 MW ac aggregate) across Skids SK-1 through SK-4 will remain physically locked out, disabled, and isolated from parallel grid export during backfeed (via locked-open AC disconnects AD-1–AD-4 / skid breakers or firmware non-export lockout). | Halbray Community Solar LP / Tamsworth Electrical Constructors Inc. |
| **3. Switching Coordination with Distribution Operations** | ISA-Halbray-Field-Site-3 (*"Distribution Operations performs the switching for a backfeed under its own switching order"*); Alleniom safety and switching procedures. | Upon receipt of AHJ approval and lockout certification, Commissioning will release the energization clearance. Tamsworth's qualified electrical crew must be on site at 6120 Halbray Road on **July 29, 2025**, to coordinate with Distribution Operations, witness POI recloser closing, verify incoming 13.2 kV / 800 V voltage and phase rotation at switchboard CSB-1, and oversee step-up transformer T-1 energization. | Alleniom Commissioning, Distribution Operations, and Tamsworth Electrical Constructors Inc. |

---

## 3. Status of Scope Items Under Separate Review (All Satisfied)

As confirmed on the record, the specialized utility functions proceeding under separate oversight do not block the July 29, 2025 backfeed:
1. **Utility RTU Hardware & Telemetry:** Physically installed and end-to-end point-to-point verified and accepted by SCADA/EMS Engineering (Marcus Deele) on July 2, 2025, per TCS-02 §3.6.
2. **POI Recloser Hardware & Site Acceptance:** Installed, and all site acceptance testing activities (Items 1–7 per DPS-07 §6.2) were completed and formally accepted in writing by Distribution Protection Engineering (N. Achterberg, P.E.) on July 7, 2025.
3. **Recloser Protection Settings & Feeder Coordination Study:** Issued in writing on June 16, 2025, by Distribution Protection Engineering (N. Achterberg, P.E.) per DPS-07 §5.1; maintained outside these records and fully effective.
4. **Backfeed Switching Order:** Administered internally by Distribution Operations under its own switching order, ready for execution upon Commissioning clearance release.
5. **Queue Position & Interconnection Study Conditions:** Position PXA-2024-0002 is active, unconstrained, and in good standing under executed agreement ISA-Halbray-Field-Site-3, administered by Meera Vellanki under weekly queue reports. System Impact Study conditions are maintained by Interconnection Studies and fully satisfied for this stage.
6. **Primary Revenue Metering:** Installed and verified at the 13.2 kV POI on July 8, 2025, by Alleniom Metering (Meter RM-0002).

---

## 4. Licensed Electrical Engineering Technical Audit Summary

A licensed PE audit of the facility construction schedules and drawings (Drawings E-201, E-202, E-203, and E-301 Rev B, dated 06/20/2025, by R. Vance, P.E.) confirms full technical compliance:
- **Transformer T-1:** 2,500 kVA, 13.2 kV Grounded Wye to 800Y/462 V, 5.75% Z ($I_{\text{pri, FLA}} = 109.35\text{ A}$, $I_{\text{sec, FLA}} = 1804.2\text{ A}$). Sized at 108.7% of inverter nameplate. Primary switch PSW-1 equipped with 150E fuses ($137.2\%\text{ FLA}$), compliant with NEC Table 450.3(A) ($\le 300\%$).
- **Available Fault Duty vs. Switchboard CSB-1 SCCR:** Maximum secondary symmetrical short-circuit current is $I_{\text{sc}} = 1804.2\text{ A} / 0.0575 = 31.38\text{ kA}$ (31.4 kA). CSB-1 bus (2,500 A) and main/branch circuit breakers carry a certified SCCR of 65 kA, providing a **207% safety margin** over available fault duty (NEC 110.9/110.10).
- **Collection Feeders C-1 through C-4:** Dual sets of $3\times 1/\text{C}$ 350 kcmil Cu RHW-2 in parallel per skid in dual 4 in. HDPE conduits with 1 AWG Cu EGC. Total ampacity is $2 \times 310\text{ A} = 620\text{ A} > 600\text{ A OCPD} > 518.75\text{ A continuous skid output}$ ($1.25 \times 414.97\text{ A}$). Voltage drops at full load (C-1: 0.89%, C-2: 1.11%, C-3: 1.30%, C-4: 1.49%) are well below the 2.0% design benchmark in DIS-01.
- **Inverter Skids SK-1 through SK-4:** Four skids, each with two Nordreem NG-XT-225 (225 kW, 162.4 A) and one Nordreem NG-XT-125 (125 kW, 90.2 A) string inverters ($575\text{ kW}$ per skid; aggregate $2,300\text{ kW}$ / 2.3 MW ac). Combined via 600 A, 65 kA SCCR combiners (ACP-1–4) and 600 A fused disconnects (AD-1–4).
- **Certified Equipment List (CEL-2025-Q2) Audit:** Both the NG-XT-125 and NG-XT-225 are verified in the active edition of CEL-2025-Q2 (effective 04/30/2025, UL 1741-SB listing basis). Under ENG-PRC-014 Rev 3 §3 and §4.1, 100% of generation capacity is listed, confirming the project is **eligible for Witness-Test Waiver consideration** upon formal PTO submittal.
- **Auxiliary & Tracker System (AUX-1):** 800 V, 3-phase, 100 A MLO panelboard fed via 30 A breaker from CSB-1, feeding eight 15 A 3-pole breakers for Tracker Controllers TC-1 through TC-8 (each controlling 12 rows of 0.25 kW slew drives; 3.0 kW / 2.17 A continuous load per block).
- **Grounding & Safety:** 4/0 AWG GEC from CSB-1 bonded neutral to 2 AWG site ground ring. Field fall-of-potential earth resistance measured at **3.1 ohms** (exceeds Alleniom’s $< 5.0\ \Omega$ benchmark and NEC 250.53 $< 25\ \Omega$ limit). Complete arc-flash warning labels applied 07/02/2025.

---

## 5. Summary of Deliverables Created

1. **Word Reply Letter (`/filesystem/Halbray_Backfeed_Reply.docx`):**
   - **Format:** Formally formatted professional engineering letter on Alleniom Utilities letterhead, authored by S. Rennick, P.E., Commissioning Coordinator, DER Program Office.
   - **Contents:** Executive determination, plain answer and statutory/contractual basis, detailed breakdown of the three governing blockers, complete accounting of separate review scope items, rigorous technical audit of construction records, post-backfeed 5-step roadmap to PTO, and critical path action schedule through July 29, 2025.
   - **Verification:** Audited programmatically via `audit_all.py` confirming 3,452 words, proper typography, styled data tables, visual callouts, and 100% verbatim coverage of all governing parameters and standard clauses.

2. **OpenProject Work Package (Work Package ID #47):**
   - **Project:** `DER Program Backlog Review` (Project ID: 3)
   - **Subject:** `Halbray Field Solar Site 3 (PXA-2024-0002) - Pre-PTO Backfeed Prerequisites to Settle`
   - **Type / Priority / Status:** Task (Type ID: 1) / Normal (Priority ID: 8) / New
   - **Assignee:** S. Rennick (User ID: 31)
   - **Schedule Window:** Start Date `2025-07-14` | Due Date `2025-07-29`
   - **Scope Registered:** Itemizes AHJ Permit EP-25-0418 final approval requirement, pre-PTO inverter lockout certification, and on-site switching coordination with Distribution Operations, alongside confirmation of all completed separate review items.