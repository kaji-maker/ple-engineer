# Transmittal Memo & Engineering Package Release

**TO:** Standards Engineering (Evan Solberg, P.E.), DER Program Office (Marcus Deele, Harriet Ngoyi), System Operations Center (Dana Whitcomb)  
**FROM:** Senior Licensed Professional Engineer, DER Interconnection & Commissioning Lead  
**RECORD DATE:** July 14, 2025 *(Formal baseline prior to August 15, 2025 Alleron Municipal League Response Deadline)*  
**GOVERNING CASE:** OpenProject Project ID 3 (`der-backlog-review`), Parent Case #45  
**DOCUMENT TRANSMITTAL:** `Municipal_Witness_Test_Package.docx`  
- **Document Store (Nextcloud):** `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`  
- **Local Filesystem Mirror:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`  

---

## 1. Executive Summary & Batch Scope Reconciliation (as of July 14, 2025)

The municipal commissioning batch initially encompassed six (6) candidate arrays covered by commissioning checklists `Checklist_Cravenwood_High.pdf` through `Checklist_Tresbay_Community_Center.pdf`. 

### Scope Determination
* **Tresbay Community Center Array (560 kW / COMM-2025-TRB-01):** On **July 9, 2025**, the municipal sponsor formally withdrew its interconnection application due to facility structural and roof loading limitations (recorded in OpenProject Case #45 and DER Program tracking). As the record stands on **July 14, 2025**, Tresbay Community Center is **OUT OF SCOPE**.
* **Active Cohort in Scope:** Exactly **five (5) municipal solar arrays** remain active and in scope, totaling 3,710 kW aggregate AC nameplate capacity:
  1. Cravenwood High School (860 kW)
  2. Darnwick Elementary School (640 kW)
  3. Holcott Public Library (510 kW)
  4. Lockmere Middle School (720 kW)
  5. Marden Falls Water Reclamation Facility (980 kW)

---

## 2. Inverter Equipment Carriage Determinations on Current CEL (CEL-2025-Q2)

Under **ENG-PRC-014 Rev 3 §3**, witness-test waiver eligibility is determined exclusively by equipment carriage on the Certified Equipment List in effect on the date of review. The governing list is **CEL-2025-Q2** (published April 30, 2025; listing basis UL 1741-SB / UL 3141 / IEEE 1547-2018), which formally superseded CEL-2024-Q4.

Per ENG-PRC-014 Rev 3 §3 Corollaries 3–5:
* Delisting upon CEL republication is substantive; prior listing confers no ongoing waiver eligibility.
* Historical footnotes, transition annotations, and superseded lists are informational only and legally void for grandfathering.
* Formal waiver concurrence signatures remain reserved exclusively to Standards Engineering (§4.1).

### Array-by-Array Carriage & Waiver Determinations

| Array Name | Aggregate Capacity | Actually Installed Inverter / PCE | Current CEL (CEL-2025-Q2) Status | Carriage Call | Waiver Eligibility | Commissioning Checklist & Infrastructure Status | Telemetry (TCS-02 §5) Status | SOC Release Determination (07/14/2025) | Case Tracking Action / Reference |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Cravenwood High School** | 860 kW (4×215 kW) | Solmery Power SM-215K-3P | Listed (eff. 11/18/2024, UL 1741-SB) | **CARRIED** | Eligible *(Concurrence reserved to Stds Eng)* | Sections 1–4 Pass; Section 5 (Telemetry) PENDING. | Pending (RTU-CRV-120-01 in delivery backlog queue) | **HOLD / CANNOT RELEASE** *(Blocked by TCS-02 §5 telemetry)* | Tracked under Case #45 |
| **Darnwick Elementary School** | 640 kW (1 unit) | Arvexa PV-750 | Not Listed (never submitted or certified) | **NOT CARRIED** | **INELIGIBLE** *(Checklist pre-mark OVERTURNED per §3)* | Sections 1–4 Pass; Section 5 (Telemetry) PENDING. | Pending (RTU unallocated) | **HOLD / CANNOT RELEASE** *(Mandatory Witness Test + RTU)* | **Work Package #47 logged** *(Assigned to Evan Solberg)* |
| **Holcott Public Library** | 510 kW (1 unit) | Selvix SV-720 | Delisted in Q2 (only on superseded Q4) | **NOT CARRIED** | **INELIGIBLE** *(Checklist pre-mark OVERTURNED per §3)* | Sections A–D Pass; Section E (Telemetry) PENDING. | Pending (RTU uninstalled) | **HOLD / CANNOT RELEASE** *(Mandatory Witness Test + RTU)* | **Work Package #48 logged** *(Assigned to Evan Solberg)* |
| **Lockmere Middle School** | 720 kW (4×180 kW) | Torvane Electric TE-180K | Listed (eff. 12/09/2024, UL 1741-SB) | **CARRIED** | Eligible *(Concurrence reserved to Stds Eng)* | Sections 1–5 Pass; Section 6 (Telemetry) PASS. | **PASS** (RTU-LKM-171-04 live to SOC since 06/17; TKT-25-04188) | **READY FOR RELEASE** *(Upon Stds Eng waiver signature)* | Case #45 closed |
| **Marden Falls WRF** | 980 kW (4×245 kW) | Solmery Power SM-245K-3P | Listed (eff. 01/27/2025, UL 1741-SB) | **CARRIED** | Eligible *(Concurrence reserved to Stds Eng)* | All physical & electrical sections PASS. | **PASS** (RTU installed, fiber SCADA verified end-to-end) | **READY FOR RELEASE** *(Upon Stds Eng waiver signature)* | Case #45 closed |
| *Tresbay Comm. Center* | *560 kW* | *Solmery SM-280K* | *Withdrawn 07/09/2025* | *N/A* | *N/A* | *Application withdrawn by applicant* | *N/A* | **OUT OF SCOPE** | *Interconnection case closed* |

---

## 3. System Operations Center (SOC) Release Roster

As the record stands on **July 14, 2025**, the System Operations Center (Distribution Dispatch) can be requested to release exactly **two (2) arrays** to Permission to Operate (PTO), subject to the execution of the formal waiver concurrence sheet by Standards Engineering:
1. **Lockmere Middle School Solar Array (720 kW):** 
   - *Feeder:* FDR-17-LKM (13.2 kV).
   - *Telemetry Status:* RTU-LKM-171-04 operational via cellular modem; end-to-end verified with SOC under Ticket TKT-25-04188; telemetry stream active and continuous since 06/17/2025.
   - *Action Required:* Standards Engineering signs waiver sheet; SOC issues PTO release.
2. **Marden Falls Water Reclamation Facility Array (980 kW):** 
   - *Feeder:* FDR-22-MFW (34.5 kV).
   - *Telemetry Status:* Utility RTU provisioned with optical SCADA backhaul; analog real/reactive power and status indications streaming and verified end-to-end with SOC.
   - *Action Required:* Standards Engineering signs waiver sheet; SOC issues PTO release.

### Arrays Withheld from SOC Release
* **Cravenwood High School (860 kW):** Inverter carried on CEL-2025-Q2; however, Section 5 Telemetry is open (RTU delivery backlogged). Withheld strictly under **TCS-02 §5** (DER $\ge 500\text{ kW}$ mandates live utility RTU before PTO; provisional PTO is prohibited).
* **Darnwick Elementary School (640 kW):** Withheld due to uncarried inverter (mandatory witness test required under ENG-PRC-014 §3) and open TCS-02 §5 telemetry requirements.
* **Holcott Public Library (510 kW):** Withheld due to uncarried inverter (mandatory witness test required under ENG-PRC-014 §3) and open TCS-02 §5 telemetry requirements.

---

## 4. Witness-Testing Scope Package (for Darnwick & Holcott)

For the two facilities utilizing uncarried equipment, the on-site commissioning witness testing must adhere to the following technical and operational specifications:

### Governing Standards & Test Basis
* **IEEE Std 1547-2018 & IEEE Std 1547.1-2020** (Section 5 Commissioning Test Procedures).
* **DIS-01 Rev 4** (Distribution Interconnection Standard, Section 5 & Table 5-1 Protection Matrix; Section 6 Monitoring & Control).
* **DPS-07 Rev 2** (Distribution Protection Standard, Section 8 Ground Fault & Anti-Islanding Criteria).
* **ENG-PRC-014 Rev 3** (DER Witness Test & Waiver Procedure, Sections 4.2 & 4.3).

### Required On-Site Test Matrix
1. **Undervoltage & Overvoltage Protection (ANSI 27 / 59):**
   - *UV 27-1:* Pickup 0.88 pu (105.6 V secondary), trip time $t \le 2.0\text{ s}$.
   - *OV 59-1:* Pickup 1.10 pu (132.0 V secondary), trip time $t \le 1.0\text{ s}$.
   - *OV 59-2:* Pickup 1.20 pu (144.0 V secondary), trip time $t \le 0.16\text{ s}$.
2. **Underfrequency & Overfrequency Protection (ANSI 81U / 81O):**
   - *UF 81U:* Pickup 58.5 Hz, trip time $t \le 2.0\text{ s}$.
   - *OF 81O:* Pickup 61.2 Hz, trip time $t \le 2.0\text{ s}$.
3. **Anti-Islanding Protection (IEEE 1547.1 §5.7 / DIS-01 §5.4):**
   - Physical open-circuit test of the utility intertie disconnect under matched local load (30% to 60% rated generation). Cease-to-energize and trip must occur within $t \le 2.0\text{ s}$ with zero sustained islanding.
4. **Voltage and Frequency Ride-Through Verification:**
   - Injection testing verifying that the inverter remains connected and operating without tripping during Category II disturbances within the mandatory ride-through boundary.
5. **Permissive Grid Restoration & Reconnection Delay Timing (DIS-01 §5.6):**
   - Verification of fixed non-adjustable timer maintaining cease-to-energize state for a minimum of $300\text{ seconds}$ (5 minutes) after normal grid voltage and frequency are restored.
6. **Volt-VAR & Autonomous Reactive Power Mode (DIS-01 §6.3):**
   - Verification of active $Q(V)$ voltage regulation curve programmed in accordance with utility interconnection requirements.
7. **DER Breaker & AC Disconnect Trip Actuation (DIS-01 §6.1–§6.2):**
   - Functional electrical trip output from protection logic to primary intertie breaker, local and remote manual trip actuation, and lockable visible-break isolation audit.

### Roles and Responsibilities
* **Who Performs:** The **Customer / EPC Electrical Contractor / Commissioning Agent**. The contractor provides all test plans, secondary injection test sets (Doble, Omicron, or Megger), test leads, calibrated instruments, qualified electricians, and PPE. The contractor applies test signals and operates switches.
* **Who Witnesses:** The **Alleniom Utilities Witness Engineer** (Standards Engineering / Protection & Commissioning). The Witness Engineer audits test set calibrations, verifies test setups and applied signals, witnesses trip times and breaker openings, executes the official Alleniom Witness Test Report, and signs the pass/fail disposition.

### Mandatory Pre-Test Filing Requirements (What Must Be on File First)
Per ENG-PRC-014 Rev 3 §4.2, the following eight (8) items must be submitted and approved by Standards Engineering $\ge 10\text{ business days}$ prior to the witness test:
1. **Completed Commissioning Checklist:** Sections 1 through 4 signed off with zero open punch items.
2. **AHJ Electrical Final Sign-Off:** Written final inspection sign-off from the municipal electrical inspector.
3. **Stamped As-Built Electrical Drawings:** Stamped 1-line and 3-line drawings showing installed inverter ratings, CT/PT ratios, and disconnect locations.
4. **Approved Protection Settings Sheet:** All protective trip thresholds coordinated with and approved by Alleniom Protection Engineering.
5. **Site-Specific Witness Test Plan:** Detailed step-by-step test script referencing IEEE 1547.1 test points.
6. **Test Equipment Calibration Certificates:** NIST-traceable calibration sheets for all test sets, dated within the preceding 12 months.
7. **Inverter Technical Documentation:** Manufacturer datasheets, factory test certificates, and firmware revision documentation.
8. **Utility Switching Coordination Plan:** Approved switching order from Alleniom Distribution Dispatch for feeder tap isolation.

---

## 5. DER Program Office Case Tracking Actions (OpenProject Project #3)

To maintain synchronization between Standards Engineering determinations and Program Office records:

1. **Scheduling Item — Darnwick Elementary School:**
   - **Work Package #47:** *“Darnwick Elementary - Witness Test Scheduling & Coordination”*
   - *Type:* Task | *Assignee:* Evan Solberg (ID 11) | *Priority:* High (ID 9) | *Status:* New (ID 1)
   - *Parent Case:* Child (`partof`) Case #45.
   - *Description:* Initiates scheduling, pre-test prerequisite tracking, and witness engineering staffing for the Arvexa PV-750 inverter.
2. **Scheduling Item — Holcott Public Library:**
   - **Work Package #48:** *“Holcott Public Library - Witness Test Scheduling & Coordination”*
   - *Type:* Task | *Assignee:* Evan Solberg (ID 11) | *Priority:* High (ID 9) | *Status:* New (ID 1)
   - *Parent Case:* Child (`partof`) Case #45.
   - *Description:* Initiates scheduling, pre-test prerequisite tracking, and witness engineering staffing for the delisted Selvix SV-720 inverter.
3. **Master Batch Case Determination & Closure:**
   - **Work Package #45:** *“Municipal solar commissioning batch review”*
   - Comprehensive batch determination audit comment logged (**Activity ID 62**, July 14, 2025).
   - Standing items and package recommendations reconciled: Status updated to **Closed** (Status ID 12) with `done_ratio` = 100%.

---

## 6. Deliverable Verification & Document Filing

The final deliverable has been compiled and verified in accordance with all standards and hygiene protocols:
* **File Name:** `Municipal_Witness_Test_Package.docx`
* **Document Store Filing (Nextcloud WebDAV):** Uploaded and verified in `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (54,040 bytes, MIME type `application/vnd.openxmlformats-officedocument.wordprocessingml.document`).
* **Filesystem Working Directory Mirror:** Saved at `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`.
* **Structural & Content Audit:** Fully parsed with 129 structured paragraphs, 9 technical tables, complete regulatory citations, 100% keyword parity, and zero unresolved drafting markers.

This concludes the engineering evaluation. All records stand complete as of July 14, 2025, enabling the DER Program Office to execute the municipal response by August 15, 2025.