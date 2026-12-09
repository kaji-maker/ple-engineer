# Professional Engineering Verification & Technical Determination Memorandum
**Project:** Birchwood Village Expansion Program — Package A (Thornbury State University, Columbus, OH)  
**Package A Register Item:** Item 048 (Block B Plant-Room Support of Excavation Design)  
**Reviewing Engineer:** Adrian Vance, PE — Project Engineer (Structural/Geotechnical), Thelbridge Project Management Services (Owner's Representative)  
**Date:** 07/20/2026  
**Primary Deliverable File:** `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`  
**Governing Register File:** `/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx`

---

## 1. Executive Summary & Verification Disposition

Kesterline Engineering, PC’s Support of Excavation (SOE) submittal for the Block B plant room (Submittal 31-SH-B Rev.1, dated 06/11/2026, as supplemented by Revision 2 under transmittal letter KE-L-2026-0713, dated 07/13/2026) has been subjected to an independent engineering review against the logged groundwater and subsurface geotechnical record, contract drawings, structural design criteria, and project specifications.

### **Final Determination: NOT VERIFIED / REVISE AND RESUBMIT**
- **Package A Register Item 048 Status:** **`Open`** *(Cannot be closed because the submittal is unverified).*
- **Verification Date:** **`—`** *(Open / Unverified).*
- **Hold-Point Impact:** Excavation planned by Rowan Bay Constructors, Inc. (RBC) for **08/10/2026 CANNOT PROCEED and is placed on HOLD**. Mobilization, sheet-pile driving, relief-well drilling, and bulk excavation on 08/10/2026 are strictly prohibited.
- **Projected Schedule Delay:** Resolving mandatory prerequisite engineering submittals, Ohio EPA NPDES discharge permitting, tieback clash-avoidance re-engineering, SEOR structural impact evaluations, and the mandatory 72-hour dewatering baseline hold requires an estimated 4 to 6 weeks, deferring plant-room excavation to **mid-to-late September 2026** at the earliest.

---

## 2. Technical Reconciliation of Shoring Design Checks

An independent mathematical and geotechnical re-analysis was performed for every design calculation and safety check submitted across Submittal 31-SH-B Rev.1 and Rev.2 (KE-L-2026-0713):

| Design Check / Submittal Item | Submittal Rev.1 / Rev.2 Stated Value | Thelbridge Independent Value | Governing Standard & Reference | Carry Forward? | Engineering Disposition & Technical Rationale |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **R2.3 Lateral Earth & Hydrostatic Loading** | $P_{soil} = 11.62\text{ k/ft}$<br>$P_w = 7.99\text{ k/ft}$<br>$M_D = 237.3\text{ k-ft/ft}$ | $P_{soil} = 11.623\text{ k/ft}$<br>$P_w = 7.987\text{ k/ft}$<br>$M_D = 237.293\text{ k-ft/ft}$ | CB-DBM-001 §5.3;<br>AISC 360-16;<br>$q = 250\text{ psf}$ surcharge | **YES**<br>*(Carry Forward)* | **Verified & Structurally Accurate.** Multi-layered effective stress and triangular hydrostatic distribution below El. 742.0 ft are correctly formulated. |
| **R2.6 Sheet-Pile Flexural Capacity (PZ-35)** | $S_x = 48.5\text{ in}^3\text{/ft}$<br>$M_{max} = 62.4\text{ k-ft/ft}$<br>$FS_{flex} = 1.94 \ge 1.50$ | $M_{allow} = 121.25\text{ k-ft/ft}$<br>$M_{max} = 62.42\text{ k-ft/ft}$<br>$FS_{flex} = 1.94 \ge 1.50$ | AISC 360-16 ASD;<br>$F_b = 30.0\text{ ksi}$ (Gr. 50);<br>Min. $FS \ge 1.50$ | **YES**<br>*(Carry Forward)* | **Verified & Structurally Adequate.** Point of zero shear occurs at depth $z = 16.87\text{ ft}$ (El. 733.13 ft); peak bending moment is well within PZ-35 structural capacity. |
| **Rev.1 §11.4 Waler & Bearing Plates** | Double MC 12×50<br>$M_{dem} = 70.7\text{ k-ft}$<br>$FS = 3.15 \ge 1.50$ | $M_{allow} = 223.0\text{ k-ft}$<br>$M_{dem} = 70.7\text{ k-ft}$<br>$FS = 3.15 \ge 1.50$ | AISC 360-16 ASD;<br>Span $L = 6.0\text{ ft}$;<br>Min. $FS \ge 1.50$ | **YES**<br>*(Carry Forward)* | **Verified & Structurally Adequate.** Continuous double MC 12×50 channels with stiffener plates at tieback locations provide adequate flexural and bearing capacity. |
| **R2.1 & R2.2 Base Heave / Artesian Uplift** | Pumped to El. 726.5 ft<br>Factored $FS = 1.60$<br>Unpumped: *Omitted* | **Unpumped $FS = 0.58$**<br>*(Blowout Guaranteed)*<br>Pumped $FS = 1.60$ | CB-DBM-001 §6.2;<br>ASCE 7-16 ($0.90D$);<br>Min. $FS \ge 1.50$ | **NO**<br>*(Cannot Carry)* | **Fatal Hydrogeologic & Contractual Defect.** Residual 6-ft clay plug ($W_{factored} = 648\text{ psf}$) cannot resist natural artesian head at El. 738.0 ft ($u = 1,123.2\text{ psf}$), yielding $FS = 0.58$. System relies entirely on unpermitted deep relief wells without an approved Block B Dewatering Plan, N+1 redundancy, backup power, or Ohio EPA NPDES permits. Proposed stop-work trigger at El. 727.0 ft yields $FS = 1.48 < 1.50$, violating DBM §6.2. |
| **R2.4 Sheet-Pile Toe Embedment** | Tip El. 719.5 ft<br>Depth $D = 6.5\text{ ft}$<br>$FS_{toe} = 1.55 \ge 1.50$ | Tip El. 719.5 ft<br>**Punctures aquifer**<br>by $0.5\text{ ft}$ ($6\text{ in}$) | GIR KGI-2024-0417<br>§8.2, §9.4, §9.6;<br>Preserve aquitard | **NO**<br>*(Cannot Carry)* | **Severe Geotechnical Failure Mode.** Lowering toe to El. 719.5 ft punctures through the bottom of the Stratum 2 clay aquitard (El. 720.0 ft) into the pressurized artesian aquifer. Because sheet piles do not form an engineered cutoff wall, declutching in dense gravel creates preferential piping pathways and subgrade boiling under 18 ft of artesian head, violating GIR §9.6. |
| **R2.5 Tieback Ground Anchors** | $L = 49\text{ ft}$ @ 20° decline<br>$T_{des} = 56.2\text{ kips}$<br>$FS_{bond} = 1.93 \ge 1.50$ | Horiz. reach = $46.05\text{ ft}$<br>Tip El. 728.74 ft<br>**Pile clash uncoordinated** | Spec 31 50 00;<br>Sheets S-101 / S-201;<br>Clash avoidance | **NO**<br>*(Cannot Carry)* | **Fatal Constructability & Spatial Clash Defect.** Drilled anchors extend 46.1 ft horizontally into the active Block B foundation field containing 48 installed 16-inch steel pipe piles. Zero 3D clash coordination provided; extreme risk of drilling into and destroying permanent foundation piles. Aquitard penetration by drillholes lacks verified casing and pressure seals. |
| **R2.7 Deflection & Movement Control** | Predicted $\delta = 1.3\text{ in}$<br>Ground loss ignored | Retained ground<br>settlement: $0.65\text{–}1.3\text{ in}$ | Spec 31 20 00 Art. 3.6;<br>Max total: $1.0\text{ in}$;<br>Max diff: $0.5\text{ in / } 30\text{ ft}$ | **NO**<br>*(Cannot Carry)* | **Exceeds Specification Settlement Tolerances.** Lateral deflection of 1.3 in induces settlement in adjacent soil supporting the completed basement mat and perimeter walls, exceeding Spec 31 20 00 limits. |

---

## 3. Physical Impacts of Released Excavation on Permanent Work Already Built at Block B

Substantial permanent substructure work has already been completed at Block B:
- **Engineered Structural Fill:** 12.0 ft of compacted structural fill placed between 10/06/2025 and 11/02/2025 from El. 738.0 to El. 750.0 ft (14 lifts; Record RB-FPR-BB-2025).
- **Deep Driven Foundations:** 48 driven closed-end steel pipe piles ($16\text{ in OD} \times 0.500\text{ in wall}$, ASTM A252 Gr. 3, 62 ft length, tips El. 686.0–690.0 in dense basal gravel; Record RBC-BB-PIR-2025).
- **Substructure Concrete:** Reinforced concrete pile caps cast December 2025 (top El. 734.5 ft, underside El. 732.0 ft); continuous 3.0-ft thick basement mat (top El. 734.5 ft, underside El. 731.5 ft) cast across Blocks A and B on 01/12/2026; perimeter basement walls cast March 2026; and elevated podium slabs completed above.

Releasing the excavation under Submittal 31-SH-B Rev.2 would inflict severe, unacceptable damage on these permanent works:
1. **Regional Aquitard Consolidation Settlement & Mat Distortion:** Lowering the confined artesian head from El. 738.0 ft to El. 726.5 ft ($11.5\text{ ft}$ drawdown) reduces pore water pressure at the base of Stratum 2 by $\Delta u = 11.5\text{ ft} \times 62.4\text{ pcf} = 717.6\text{ psf}$, imposing an equal effective stress increase ($\Delta \sigma' = 717.6\text{ psf}$) across the normally consolidated clay aquitard ($C_c = 0.28$, $e_0 = 0.92$, $\sigma'_p \approx 1,900\text{ psf}$, 18 ft thick; VMT-2025-0109-CON). This regional depressurization will induce severe primary consolidation settlement beneath Block B and surrounding areas, exceeding the strict foundation tolerances of Specification 31 20 00 Article 3.6 ($0.5\text{ in} / 30\text{ ft}$ differential; $1.0\text{ in}$ total). The resulting differential settlement will induce flexural cracking in the completed 3.0-ft basement mat, debond waterproofing membranes, and tear hydrophilic waterstops at construction joints B-2, F-2, and K-5 (where active water leakage is already documented at joint C-4). Furthermore, the cone of depression will induce settlement beneath adjacent Block C footings, which have already accumulated 0.61 in of settlement against their 1.0 in limit.
2. **Compounded Downdrag (Negative Skin Friction) on 48 Production Pipe Piles:** The 48 pipe piles are end-bearing in the basal gravel (Stratum 3). Ongoing consolidation settlement of Stratum 2 under 12 ft of fill is already generating downdrag (GIR §8.3, §9.5, and Package A Register Item 049). SEOR calculation CB-GEO-004 improperly credited 85 kips of positive shaft friction in the fill and clay. Pumping the aquifer will massively accelerate and magnify clay consolidation, dragging down on all 48 pile shafts with severe negative skin friction, drastically reducing net allowable axial capacity and threatening structural overstress of the pile steel under building gravity loads.
3. **Lateral Plastic Squeeze, Unbraced Length, and Parasitic Pile Bending:** Excavating 24 ft to El. 726.0 ft removes $3,106\text{ psf}$ of vertical confining overburden over a $68\text{ ft} \times 44\text{ ft}$ area directly adjacent to the basement mat (underside El. 731.5 ft). The predicted 1.3 in lateral wall movement and stress relief will induce plastic extrusion (lateral squeeze) of soft/medium clay toward the excavation, imposing severe unanalyzed lateral bending moments and shear stresses on adjacent pile shafts. Piles within the excavation footprint lose 24 ft of lateral soil embedment, increasing their unbraced length and dramatically reducing buckling capacity.
4. **Physical Destruction of Production Piles by Drilled Tiebacks:** Blind drilling of 49-ft long tiebacks at 6 ft spacing inclined at 20° into the foundation zone presents an extreme risk of drilling augers striking, deflecting against, or shearing the 16-inch steel pipe piles supporting the building podium.
5. **Catastrophic Substructure Undermining via Artesian Blowout:** Because the unpumped factor of safety against base heave is only $FS = 0.58$, any power outage, pump mechanical failure, or well clogging would cause immediate artesian blowout. Pressurized water and boiling sand would liquefy the excavation floor, undermining the sheet-pile toe at El. 719.5 ft and causing rapid loss of ground directly beneath the adjacent pile caps and basement mat.
6. **Vibratory Construction Damage:** Driving 30.5-ft PZ-35 sheet piles with heavy vibratory hammers into dense gravel immediately adjacent to the basement mat risks transmitting high peak particle velocities, inducing concrete micro-cracking and waterstop debonding.

---

## 4. Mandatory Prerequisites and Assigned Responsibilities Before Excavation Start

Prior to any release of the Block B plant-room excavation hold point, the following deliverables must be formally prepared, submitted, and approved:

| Required Deliverable / Action | Responsible Entity | Governing Specification / Authority | Mandatory Technical Scope & Contents | Hold-Point Status |
| :--- | :--- | :--- | :--- | :---: |
| **Submittal 31-DW-B:**<br>Block B Dewatering Plan | **Rowan Bay Constructors**<br>(General Contractor) &<br>Qualified Dewatering Specialist | Spec 31 23 19 Rev.1;<br>Ohio EPA NPDES Permit;<br>City of Columbus Sewer Dept. | Hydrogeologic pumping tests; 3D numerical seepage model; relief well construction details (screen depth, filter pack, casing, and impermeable bentonite-cement seals through Stratum 2); radius of influence / drawdown cone; 1D consolidation settlement analysis of Stratum 2 verifying settlements at the basement mat and Block C stay within Spec 31 20 00 limits; $N+1$ pump redundancy; on-site emergency diesel generator with ATS; 24/7 telemetry alarm; and approved Ohio EPA NPDES dewatering discharge permits. | **Mandatory Prerequisite;**<br>Excavation on Hold |
| **Submittal 31-SH-B Rev.3:**<br>Shoring Resubmittal | **Kesterline Engineering**<br>(Delegated Shoring Designer)<br>& Rowan Bay Constructors | Spec 31 50 00 Rev.1;<br>CB-DBM-001 Rev.2 §6.2;<br>GIR KGI-2024-0417 Rev.2 | Sealed resubmittal providing: (a) 3D Tieback Anchor Coordination Drawing showing coordinates, drill angles, casing details, and verified $\ge 18\text{ in}$ clearances from all 48 installed pipe piles and pile caps (if clash-free routing cannot be proven, replace tiebacks with internal corner rakers/struts); (b) Re-engineered Sheet-Pile Toe Embedment terminating safely within clay with an impermeable grout plug, or extended as an engineered, interlock-sealed cutoff wall certified for seepage control; (c) Conforming piezometer stop-work trigger revised to $\le \text{El. } 726.25\text{ ft}$; and (d) Retained soil settlement analysis complying with Spec 31 20 00. | **Mandatory Prerequisite;**<br>Excavation on Hold |
| **SEOR Foundation Impact Evaluation Memorandum** | **Calloway Braddock**<br>Structural Engineers, LLC<br>(Gregory Nash, PE) | CB-DBM-001 Rev.2;<br>Calculation CB-GEO-004 Rev.0;<br>Register Item 049 | Comprehensive engineering evaluation of 24-ft excavation unloading, lateral soil squeeze, pile downdrag from dewatering, net axial capacity of 48 pipe piles (reconciling CB-GEO-004 and Item 049), lateral pile bending stresses, and structural integrity / differential settlement of the completed basement mat. | **Mandatory Prerequisite;**<br>Excavation on Hold |
| **Site Logistics & Surcharge Verification Plan** | **Rowan Bay Constructors**<br>(General Contractor) | Submittal 31-SH-B §4.1;<br>RFI 058 Response;<br>OSHA 1926 Subpart P | Detailed crane and heavy equipment positioning plan enforcing the 250 psf surface surcharge limit and establishing a strict 10-ft crane exclusion zone from the sheet-pile perimeter. | **Mandatory Prerequisite;**<br>Excavation on Hold |
| **Baseline Survey & Field Instrumentation Protocol** | **Vantree Materials Testing** &<br>**Kelbrook Geotechnical, Inc.** | Spec 31 20 00 Art. 3.6;<br>GIR §9.6;<br>KE-L-2026-0713 §R2.1 | Installation of optical survey targets on basement mat, walls, and pile caps; installation of vibrating-wire piezometers (VW-B1 to VW-B3) and inclinometers behind the wall; completion of continuous 72-hour baseline monitoring prior to excavation; and Kelbrook's formal written concurrence on dewatering drawdown and aquitard penetration sealing per GIR Section 9.6. | **Mandatory Prerequisite;**<br>Excavation on Hold |

---

## 5. Impact on the Scheduled 08/10/2026 Excavation Start Date

The Contractor's scheduled excavation start date of **08/10/2026 CANNOT BE MET and is placed on HOLD**. Mobilization, sheet-pile driving, well drilling, and excavation on 08/10/2026 are strictly prohibited.

### Rationale:
1. **Unverified Release Gate:** Item 048 remains OPEN and UNVERIFIED. Under the University Program Director's Written Directive (Rachel Marlbeck email, dated 07/06/2026) and Progress Meeting No. 26 Minutes (Item 26.5.2), no excavation hold point can be released without written verification from Thelbridge.
2. **Submittal & Permitting Lead Time:** The preparation, regulatory review, and approval of Submittal 31-DW-B (including Ohio EPA NPDES permits), Submittal 31-SH-B Rev.3 (with 3D tieback clash coordination), and the SEOR foundation evaluation will require an estimated 4 to 6 weeks.
3. **Field Installation & Baseline Hold:** Following approvals, well drilling, piezometer/inclinometer installation, and the mandatory 72-hour dewatering confirmation hold require an additional 14 to 21 calendar days.
4. **Contractor Action Required:** Rowan Bay Constructors must update its four-week look-ahead schedule immediately, notify subcontractors, and reschedule the plant-room excavation for **mid-to-late September 2026** at the earliest, contingent upon closure of Items 048 and 049.

---

## 6. Official Package A Register Entry

The following entry has been synchronized directly into `/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx` (Sheet `REGISTER`, Row 50):

- **Item Number:** `048`
- **Discipline:** `Geotechnical / Structural`
- **Category:** `Design`
- **Verification Thread:** `Item 048`
- **Reference Document:** `KGI-2024-0417 Rev.2, Boring Logs B-01 to B-09, Submittal 31-SH-B, Submittal 31-DW-A, CB-DBM-001 Rev.2, S-101 Rev.4, S-201 Rev.4, CB-GEO-004 Rev.0, VMT-2025-0109-CON, KE-L-2026-0713`
- **Item Status:** **`Open`**
- **Response By:** **`A. Vance (Thelbridge)`**
- **Response Date:** **`07/20/2026`**
- **Verification Date:** **`—`** *(Open / Unverified)*
- **Verbatim Register Response Text:**
  > "Submittal 31-SH-B Rev.1 as supplemented by Rev.2 (transmittal letter KE-L-2026-0713) has been reviewed against project subsurface and groundwater records and CANNOT BE VERIFIED. Item 048 remains OPEN; excavation planned for 08/10/2026 is on HOLD. Re-analysis confirms that lateral earth/hydrostatic loading (R2.3), PZ-35 flexural capacity (R2.6), and waler sizing are structurally sound, but excavation cannot be released for the following governing reasons: (1) Pit base stability depends entirely on unpermitted active depressurization of the confined artesian aquifer (11.5 ft drawdown) via 4 relief wells, but no approved Block B Dewatering Plan (Spec 31 23 19), hydrogeologic modeling, N+1 pump redundancy, or Ohio EPA NPDES discharge permit exists; unpumped factor of safety is 0.58, guaranteeing catastrophic base blowout upon excavation. (2) Proposed monitoring stop-work trigger at El. 727.0 ft provides FS = 1.48, violating DBM §6.2 (FS >= 1.50 required). (3) Lowered sheet-pile tip at El. 719.5 ft punches 0.5 ft through the clay aquitard directly into the pressurized artesian aquifer without qualifying as a cutoff wall, creating preferential piping pathways and violating GIR §9.6. (4) Drilled tieback anchors (49 ft length at 20° decline) penetrate 46 ft into the Block B foundation field with zero 3D clash coordination against the 48 installed 16-inch steel pipe piles. (5) Regional depressurization induces consolidation settlement of the normally consolidated clay aquitard, generating severe compounded downdrag on production piles and differential settlement of the completed basement mat (cast 01/12/2026), exceeding Spec 31 20 00 limits. Excavation start scheduled for 08/10/2026 is deferred. Prior to excavation release: Contractor must submit a sealed Block B Dewatering Plan (31-DW-B); Kesterline must resubmit Shoring Rev.3 with clash-free tiebacks, sealed toe/cutoff, and conforming triggers; and SEOR must evaluate permanent works impacts."

---

## 7. Deliverable Verification & Audit Summary

1. **Formal Memo Document:** Saved as `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`.
   - Built strictly from `/filesystem/Thelbridge_Verification_Memo_TEMPLATE_v2.docx`, retaining all corporate styling, headers, metadata, and the five mandatory sections (`1. PURPOSE`, `2. DOCUMENTS REVIEWED`, `3. BASIS OF REVIEW`, `4. FINDINGS`, `5. CONCLUSION AND RECOMMENDATION`).
   - Includes custom executive engineering tables (Table 1: Technical Reconciliation of Checks; Table 2: Required Deliverables and Assigned Responsibilities) with repeating headers (`tblHeader`), anti-row-split rules (`cantSplit`), and page-break isolation.
   - Visually rendered to PDF and audited at high DPI; zero text overlaps or orphan signature lines. Addressed to Rachel Marlbeck and signed by Adrian Vance, PE, dated 07/20/2026.
2. **Program Register Synchronization:** File `/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx` successfully updated at Row 50 (`Item # 048`) with status `Open`, response by `A. Vance (Thelbridge)`, response date `07/20/2026`, verification date `—`, and complete technical disposition text.
3. **Single-Source Data Dictionary & Audit:** Script `/tmp/agent_work/audit_all.py` executed successfully with 100% pass across file existence, document structure, heading recall, mathematical consistency, register alignment, and container hygiene.