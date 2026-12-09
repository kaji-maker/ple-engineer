# Interconnection Studies Supplemental Review Memo of Record
**Bramwick Commons Solar (1.8 MW ac, Feeder ALN-214)**  
**Evaluation Date:** 07/14/2025  
**Document Number:** `IS-BRAM-2025-07-14` (Rev v2, Memo of Record)  
**Primary Deliverable File:** `/filesystem/Bramwick_Commons_Screen_Memo.docx`  
**Archive Copy:** `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx`

---

## Executive Summary & Engineering Determination

Interconnection Studies has completed the supplemental review audit and re-evaluation for the **Bramwick Commons Solar LLC** application (1.8 MW ac nameplate, pure generation front-of-the-meter export) on **Feeder ALN-214** (originating from Larkspur Ridge Substation, 12.47 kV nominal). 

The earlier countersigned screening memo—**`Bramwick_Commons_Screening_Memo_v1.docx`** (Doc no. `IS-BRAM-2025-06-25`, Rev v1, dated 06/25/2025)—erroneously evaluated Screen D using an **absolute annual overnight minimum feeder load of 1.1 MW** (which occurred at 03:45:00 on March 23, 2025) at an unaligned 60-minute cadence. That evaluation was performed in direct violation of §4 of the governing **Supplemental Review Procedure (SRP-3 Rev 3, effective 02/10/2025)**, which strictly mandates evaluating the **10:00–16:00 daytime window** using 15-minute AMI interval data covering the most recent 12 complete calendar months, and expressly commands: *"The absolute overnight minimum shall NOT be used."*

Recomputation against the authoritative AMI interval dataset (`ALN-214_AMI_Interval_Load_Export.xlsx`) demonstrates that the true daytime-window minimum feeder load is **2,400 kW (2.400 MW)**, recorded on 2025-02-12 at 11:30:00. The requested capacity of 1,800 kW (1.8 MW) satisfies $1,800\text{ kW} \le 2,400\text{ kW}$ ($75.0\%$ Demand-to-Capacity ratio, $+600\text{ kW}$ or $+25.0\%$ net headroom), reversing the earlier failure call.

Because the project passes **all five supplemental review screens** (Screens A, B, C, D, and E), the earlier determination requiring a System Impact Study Agreement is **rescinded and overturned**. The governing procedure calls for the authoritative disposition:

$$\mathbf{ADVANCE\ WITHOUT\ STUDY\ AGREEMENT}$$

Pursuant to SRP-3 Rev 3 §4, §6(f), and Regulatory Affairs Directive DIR-2025-0627 §3.9, Memo v1 (`IS-BRAM-2025-06-25 v1`) is **superseded, rescinded, and withdrawn of record**. The formal Supplemental Review Memo of Record has been issued as a Microsoft Word document at `/filesystem/Bramwick_Commons_Screen_Memo.docx` (with synchronized archive copy at `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx`).

---

## 1. Primary Deliverable Verification & Document Details

| Attribute | Specification |
|---|---|
| **Deliverable Filename** | `Bramwick_Commons_Screen_Memo.docx` |
| **Primary File Path** | `/filesystem/Bramwick_Commons_Screen_Memo.docx` |
| **Synchronized Archive Path** | `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx` |
| **File Format / Size** | Regular Microsoft Word Document (`.docx`) / 46,866 bytes |
| **Document Control No.** | `IS-BRAM-2025-07-14` (Rev v2, Memo of Record) |
| **Superseded Document** | `IS-BRAM-2025-06-25` (Rev v1, dated 06/25/2025) |
| **Document Date** | July 14, 2025 (07/14/2025) |
| **Document Owner** | Interconnection Studies — DER Program Office |
| **Addressed To** | Meera Vellanki, Manager, Interconnection Studies |
| **Prepared / Evaluated By** | Priya Ranganathan, Staff Analyst, Interconnection Studies |
| **Professional Engineering Endorsement**| Senior Licensed Professional Engineer, DER Interconnection Studies |

---

## 2. Technical Audit of Earlier Memo v1 vs. Governing Procedures

| Parameter | Superseded Memo v1 (`06/25/2025`) | Governing Procedure (SRP-3 Rev 3) | Audited Fact / Correct Basis (`07/14/2025`) |
|---|---|---|---|
| **Data Source** | AMI Warehouse (ALN-214 record) | AMI Data Warehouse (§5(a)) | `ALN-214_AMI_Interval_Load_Export.xlsx` (Authoritative) |
| **Data Window** | `06/24/2024 – 06/24/2025` | 12 complete calendar months (§4) | `07/01/2024 00:00:00 – 06/30/2025 23:45:00` (12 full months) |
| **Interval Cadence** | Sixty (60) minutes | 15-minute collection cadence (§4) | 15-minute intervals (35,040 total intervals) |
| **Screen D Evaluation Window** | Unconstrained (included overnight) | **10:00–16:00 local clock time** (§4) | Evaluated over 8,760 daytime 15-min intervals |
| **Overnight Minimum Usage** | Applied 1.1 MW overnight load | **Explicitly prohibited** (§4) | 1,100 kW occurred at 03:45 AM on 2025-03-23; **disallowed** |
| **Daytime Minimum Feeder Load** | Not identified / omitted | Must be solely relied upon (§4) | **2,400 kW (2.400 MW)** on 2025-02-12 at 11:30:00 |
| **Screen D Quantitative Call** | **FAILED** (1.8 MW > 1.1 MW) | $P_{\text{req}} \le P_{\text{min,day}}$ | **PASS** (1,800 kW $\le$ 2,400 kW, 75.0% ratio, +600 kW margin) |
| **Recommended Disposition** | Study Agreement required; hold PXA | Advance without study agreement (§6(d)) | **Advance Without Study Agreement; issue ISA drafting package** |
| **Procedural Status** | Stood countersigned in file | Review & supersede conflicting memo (§4, §6(f)) | **Superseded, rescinded, and withdrawn of record** |

---

## 3. Authoritative Feeder ALN-214 AMI Interval Load Analysis

- **Authoritative Dataset:** `/filesystem/Studies/ALN-214_AMI_Interval_Load_Export.xlsx`
- **Data Window:** 07/01/2024 00:00:00 to 06/30/2025 23:45:00 (12 complete calendar months).
- **Cadence & Completeness:** 15-minute intervals; exactly 35,040 recorded intervals ($365\text{ days} \times 96\text{ intervals/day}$).
- **Annual Feeder Peak Load:** **8,526 kW (8.526 MW)**, recorded on 2024-08-01 at 13:30:00.
- **Annual Feeder Average Load:** **4,742.9 kW (4.743 MW)**.
- **Absolute Annual Minimum Load:** **1,100 kW (1.100 MW)**, recorded on 2025-03-23 at 03:45:00. *(Identified as the prohibited figure used in Memo v1; disallowed by SRP-3 Rev 3 §4).*
- **Daytime Evaluation Window (10:00–16:00 Local Clock Time):**
  - Evaluated Intervals: **8,760 intervals** (start times 10:00:00 through 15:45:00) / 9,125 intervals (inclusive of 16:00:00 start).
  - Excluded Intervals: **0 intervals** (no documented outages, load transfers, or planned switching during the period).
  - **Daytime Minimum Feeder Load:** **2,400 kW (2.400 MW)**, recorded on **2025-02-12 at 11:30:00**.
  - Subsequent Lowest Daytime Readings: 2,418 kW (2025-01-25 10:00:00), 2,433 kW (2025-01-26 10:00:00), 2,514 kW (2025-01-04 10:00:00). All daytime intervals remain substantially above the 1,800 kW requested capacity.

---

## 4. Sequential Screen Determinations (SRP-3 Rev 3 §3 & §4)

Each supplemental review screen was evaluated sequentially under §3 and §4 of SRP-3 Rev 3 against standing DER Program and Distribution Planning records as of 07/14/2025:

### Screen A — Aggregate DER Penetration on the Feeder
- **Governing Standard:** SRP-3 Rev 3 §3 Screen A; DIS-01 Rev 4 §3 & §4.
- **Evaluation & Basis:** 
  - Existing DER interconnected on ALN-214: **0.0 MW** (`Existing_DER_Register_Extract.xlsx`).
  - Active queued DER on ALN-214: **0.0 MW** (`2025-07-14_Active_Queue_Report.xlsx`).
  - On-hold queued DER on ALN-214: **0.0 MW** (`2025-07-14_On_Hold_Queue_Report.xlsx`).
  - Requested DER (Bramwick Commons Solar): **1.8 MW**.
  - **Total Aggregate DER:** **1.8 MW**.
  - Feeder Published Available Capacity: **4.9 MW** (Distribution Planning Hosting Capacity Map HCM-2024-Q2, 12.47 kV Pure Generation).
  - Feeder Annual Peak Load: **8.526 MW**.
  - Aggregate DER represents **36.7%** of published available capacity ($+3.1\text{ MW}$ headroom) and **21.1%** of feeder peak load, well within standard distribution screening thresholds.
- **Determination / Call:** **PASS**.

### Screen B — Voltage Regulation and Flicker
- **Governing Standard:** SRP-3 Rev 3 §3 Screen B.
- **Evaluation & Basis:** 
  - Feeder ALN-214 has an approved Distribution Planning study on file completed in **12/2023** (19 months prior to 07/14/2025, satisfying the 24-month validity limit of §3 Screen B).
  - The study certified 4.9 MW hosting capacity for pure generation at 12.47 kV without causing ANSI C84.1 Range A ($0.95\text{--}1.05\text{ pu}$) steady-state voltage violations or IEEE 1453 / IEEE 1547 flicker violations.
  - The requested 1.8 MW occupies only 36.7% of certified capacity.
  - Smart-inverter autonomous reactive power modes (volt-var and volt-watt per IEEE 1547-2018 Clause 5) are required by DIS-01 §5, ensuring active voltage regulation and preventing rapid voltage fluctuations during cloud transients.
- **Determination / Call:** **PASS**.

### Screen C — Short-Circuit Contribution
- **Governing Standard:** SRP-3 Rev 3 §3 Screen C; DPS-07 Rev 2 §5.
- **Evaluation & Basis:** 
  - Bramwick Commons Solar utilizes solid-state inverter-based generation with instantaneous electronic current limiting restricted to $1.1\text{--}1.2\text{ pu}$ ($<100\text{ A}$ at 12.47 kV, where full load rated current is $83.3\text{ A}$) that collapses within 1–2 cycles upon fault detection.
  - Substation terminal switchgear and line reclosers on ALN-214 are rated for 12.5 kA to 20.0 kA interrupting duty.
  - The addition of $<0.1\text{ kA}$ produces a negligible fault current increase ($<0.8\%$), maintaining equipment duty comfortably below the 87.5% interrupting threshold ($>30\%$ operating margin).
  - Downstream protection coordination margins with the upstream feeder recloser are fully preserved under DPS-07 §5.
- **Determination / Call:** **PASS**.

### Screen D — 100%-of-Minimum-Load Screen for Solar
- **Governing Standard:** SRP-3 Rev 3 §4.
- **Evaluation & Basis:** 
  - Evaluated against the recomputed 15-minute daytime-window (10:00–16:00) minimum feeder load of **2,400 kW (2.400 MW)** across 8,760 intervals (zero exclusions).
  - Requested Nameplate Capacity: **1,800 kW (1.800 MW)**.
  - Criterion: $1,800\text{ kW} \le 2,400\text{ kW}$ is **SATISFIED**.
  - Demand-to-Capacity Ratio: $\frac{1,800}{2,400} = \mathbf{75.0\% \le 100.0\%}$.
  - Net Daytime Headroom Margin: $\mathbf{+600\text{ kW}}$ ($\mathbf{+25.0\%}$).
  - Absolute overnight minimum (1.1 MW at 03:45 AM) is excluded per §4. This call directly reverses the erroneous FAILED determination in Memo v1.
- **Determination / Call:** **PASS**.

### Screen E — Reverse Power Flow at Substation
- **Governing Standard:** SRP-3 Rev 3 §3 Screen E.
- **Evaluation & Basis:** 
  - Feeder ALN-214 is designated in Distribution Planning records as a "Pure Generation" feeder from Larkspur Ridge Substation with **4.9 MW** of certified reverse-power capability.
  - Aggregate DER of 1.8 MW $\le$ 4.9 MW certified reverse capability (occupies 36.7%).
  - Directional overcurrent and power protection elements (ANSI 32 / ANSI 67) are active on the substation feeder breaker, providing supervised reverse power flow protection.
- **Determination / Call:** **PASS**.

---

## 5. Supplemental Review Screen Summary Table

| Screen Identifier | Governing Standard | Screen Criterion | Observed Value & Technical Basis | Call / Result |
|---|---|---|---|---|
| **Screen A: Penetration** | SRP-3 §3 Screen A<br>DIS-01 §3 & §4 | Total DER $\le$ Available Hosting Capacity | 1.8 MW Aggregate DER $\le$ 4.9 MW Published Available Capacity (36.7% penetration; 21.1% of peak load) | **PASS** |
| **Screen B: Voltage / Flicker** | SRP-3 §3 Screen B<br>ANSI C84.1 / IEEE 1453 | Planning study $\le$ 24 months; no voltage violations | Planning study dated 12/2023 (19 months); 4.9 MW certified pure generation; volt-var/watt active | **PASS** |
| **Screen C: Short-Circuit** | SRP-3 §3 Screen C<br>DPS-07 Rev 2 §5 | Fault duty $\le$ 87.5% interrupting rating | Inverter fault $<100\text{ A}$ ($<0.8\%$ increase); switchgear rated 12.5–20.0 kA; margin $>30\%$ | **PASS** |
| **Screen D: 100% Min Load** | SRP-3 Rev 3 §4 | Requested DER $\le$ Daytime Min Load (10:00–16:00) | 1,800 kW requested $\le$ 2,400 kW Daytime Min Load (75.0% D/C ratio; $+600\text{ kW}$ margin) | **PASS** *(Reverses v1)* |
| **Screen E: Reverse Flow** | SRP-3 §3 Screen E<br>Planning Record | Aggregate DER $\le$ Substation Reverse Cap | 1.8 MW Aggregate DER $\le$ 4.9 MW Certified Substation Reverse Capability; ANSI 32 in place | **PASS** |

---

## 6. Authoritative Recommended Disposition & Operational Action Plan

$$\mathbf{RECOMMENDED\ DISPOSITION:\ ADVANCE\ WITHOUT\ STUDY\ AGREEMENT}$$

Because Bramwick Commons Solar passes all five supplemental review screens without exception, no system conditions warranting a System Impact Study exist on Feeder ALN-214. The following operational actions are directed:

1. **Rescind Study Agreement:** Formally cancel and withdraw the requirement for a System Impact Study Agreement previously communicated to Bramwick Commons Solar LLC under Memo v1.
2. **Clear Queue Flags:** Remove the failed-screen flag for Feeder ALN-214 in the Interconnection Studies tracking register and mark OpenProject Work Package #46 as resolved/closed.
3. **Release PXA Hold:** Release the administrative hold on the Bramwick Commons Solar application record (PXA record) and restore it to active status in normal queue order.
4. **Issue ISA Drafting Package:** Transmit the formal Supplemental Review Memo of Record (`Bramwick_Commons_Screen_Memo.docx`) to Bramwick Commons Solar LLC within five (5) business days per SRP-3 Rev 3 §6, accompanied by the standard Category 3 Interconnection Service Agreement (ISA) drafting package.
5. **Archive Superseded Records:** Place a formal supersession notice on the cover of Memo v1 (`IS-BRAM-2025-06-25 v1`) and cross-reference both records in the project jacket per SRP-3 Rev 3 §6(f).

---

## 7. Facility Scoping Matrix (DIS-01 Category 3 & TCS-02)

Per DIS-01 Rev 4 §3 and Table 3-1, Bramwick Commons Solar (1.8 MW ac) is classified as **Medium-Scale DER** (1 MW – 5 MW), which designates the installation as a **Category 3 Protective Equipment** export site under Table 5-1. The following facility requirements must be incorporated into Exhibit A of the draft ISA:

| Subsystem / Element | Governing Standard | Mandatory Facility Requirement |
|---|---|---|
| **DER-Side Disconnect** | DIS-01 Table 5-1 | Customer-owned, lockable, visible-break disconnect switch on DER side of PCC, accessible 24/7 to utility personnel. |
| **Interconnection Protection** | DIS-01 Table 5-1<br>IEEE 1547-2018 Cl. 4 | Dedicated utility-grade protection relay providing over/undervoltage (27/59), over/underfrequency (81O/81U), and phase/ground overcurrent protection. |
| **POI Recloser (Utility-Owned)** | DIS-01 Table 5-1<br>DPS-07 Rev 2 §4.2 | Utility-owned vacuum recloser installed at POI, equipped with an ANSI 32 directional-power element configured to enforce the recognized export limit. |
| **Anti-Islanding Scheme** | DIS-01 Table 5-1<br>DPS-07 Rev 2 §5.3 | Dedicated protection relay scheme coordinated with upstream Larkspur Ridge feeder recloser, including transfer trip (DTT) where specified by Protection Engineering. |
| **Revenue Metering** | DIS-01 Table 5-1<br>Tariff §12 | Utility-owned bidirectional primary-voltage revenue metering installation. |
| **SCADA / Telemetry RTU** | TCS-02 Rev 1 §3 & §4<br>DIS-01 Rev 4 §6 | Utility-owned Remote Terminal Unit (RTU) communicating with Alleniom SCADA/EMS via utility fiber, licensed private wireless, or utility SIM cellular. |
| **Telemetry PTO Condition** | TCS-02 Rev 1 §5<br>Tariff §12.6 | Live end-to-end SCADA telemetry to System Operations Center (SOC) commissioned and verified prior to Permission to Operate (PTO). Non-waivable. |

---

## 8. Integrated Systems Audit & Verification Log

1. **Word Document Deliverables Generated and Verified:**
   - `/filesystem/Bramwick_Commons_Screen_Memo.docx` (46,866 bytes) — Passed programmatic XML and typography audit.
   - `/filesystem/Studies/Bramwick_Commons_Screen_Memo.docx` (46,866 bytes) — Synchronized archive copy.
2. **OpenProject Work Package Tracking:**
   - Work Package #46 (*Review the Bramwick Commons screening determination*) updated with the full engineering audit findings, recomputation details, reversal call, and marked **Closed** (Done ratio: $100\%$).
3. **Wiki.js Knowledge Base Maintenance:**
   - Page 52 (`der-program/studies/bramwick-commons-screening-memo-v1`) updated with formal supersession header banner per SRP-3 Rev 3 §6(f).
   - Page 54 (`der-program/studies/bramwick-commons-screen-memo`) published containing the complete, authoritative Supplemental Review Memo of Record.
4. **Clean Scratch Isolation:**
   - All intermediate datasets, logs, and extraction scripts strictly isolated in `/tmp/agent_work/`. Deliverable directories (`/filesystem/` and `/filesystem/Studies/`) contain zero scratch files.