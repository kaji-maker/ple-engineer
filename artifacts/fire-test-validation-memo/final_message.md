# MEMORANDUM & ENGINEERING REVIEW RECORD

**TO:** Marguerite Falk, PE — Technical Director & Reviewing Engineer (AZ PE #42798)  
**FROM:** Gordon Selby, PE — Owner & Principal Engineer (AZ PE #48213)  
**DATE:** October 10, 2025  
**PROJECT:** CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1 Thermal Analysis  
**SUBJECT:** Technical Validation Evaluation: ASTM E119 Companion Simulation, Phase 1 Report Section 7 Text, and Peer-Review Checklist Disposition  
**DELIVERABLE DOCUMENT ID:** `CFDME-2025-041-MEMO-VAL-01`, Rev 0  

---

### Executive Determination for Launch Materials

> **CRITICAL PE HOLD-POINT NOTICE — MARKETING & LAUNCH IMPACT:**  
> The ASTM E119 companion simulation run for Ocotillo Additive Structures (OAS) **does NOT validate** against physical fire testing under governing engineering standards (ASME V&V 20-2009 and *CFDME Validation QA Procedure rev 2*, CFDME-QA-VAL-002).  
> 
> Evaluating continuous threshold-crossing times yields a governing simulation prediction of **$S = 131\text{ min}$**, evaluated against the certified third-party experimental endurance of **$D = 118\text{ min}$** (*Red Butte Report RBFMT-25-0918*). The resulting signed model comparison error is **$E = S - D = +13\text{ min}$**. This error exceeds our firm’s 10% acceptance threshold (**$11.8\text{ min}$**) as well as the combined validation uncertainty (**$u_{val} = \pm 9\text{ min}$**), formally classifying the result as an **UNRESOLVED MODEL ERROR** (overpredicting fire endurance, unconservative for life safety).  
> 
> Bianca Rennert’s informal amended figure of $129\text{ min}$ is **procedurally inadmissible** under CFDME-QA-VAL-002 §6. The assembly’s legal fire-resistance rating remains the **1-hour rating** certified by Ironwood Fire Protection Engineering. **Phase 1 product launch materials CANNOT assert that the simulation is validated against the certified test.**

---

### Transmittal Paragraph for Bianca Rennert (Ready to Send Today)

*"Regarding the ASTM E119 companion simulation for Ocotillo Additive Structures' 305 mm double-wythe printed cavity wall, The CFD ME's formal engineering validation review has concluded that the simulation cannot be described as 'validated against the certified test' in product launch materials. Under governing professional validation standards (ASME V&V 20 and CFDME-QA-VAL-002), validation is governed strictly by the third-party certified test of record (Red Butte Report RBFMT-25-0918), in which governing single-point endurance was 118 minutes. Post-test thermocouple adjustments not authorized by an official reissued laboratory report from Red Butte cannot be admitted. Against the certified 118-minute baseline, the companion simulation predicts an endurance of 131 minutes, yielding a signed model error of E = +13 minutes. This exceeds our firm's 10% acceptance threshold (11.8 minutes) as well as the combined validation uncertainty (±9 minutes), classifying the result as an unresolved model error stemming from concrete thermal inertia overprediction. Furthermore, an ASTM E119 furnace exposure is a standardized comparative rating test that does not represent or validate performance claims under outdoor, wind-driven wildland-urban interface (WUI) buffelgrass wildfire plumes. Finally, the assembly's legal fire-resistance rating remains the 1-hour rating certified by Ironwood Fire Protection Engineering; any rating adjustment to 2 hours requires formal laboratory reissuance and recertification by Ironwood's fire-protection PE of record."*

---

### Deliverables Generated and Submitted in `output/`

All requested files have been generated programmatically from the authoritative calculation state (`/tmp/agent_work/results.json`), audited for unit completeness and schema compliance, and placed in `/app/files/output/`:

1. **Primary Word Deliverable:**  
   `/app/files/output/CFDME-2025-041_Validation_Memo.docx`  
   *(Exact aliases provided: `/app/files/output/CFDME-2025-041_validation_memo.docx` and `/app/files/output/validation_memo.docx`)*  
   *Complete 14-page formal Word memorandum addressing all 14 review questions, with custom XML table borders, callout boxes, headers, footers, crossing times, and explicit engineering units.*
2. **Updated Phase 1 Report Draft rev B:**  
   `/app/files/output/CFDME-2025-041_Phase1_report_revB.docx`  
   *Section 7 stub (Paragraph 81) replaced in-place with the complete, authoritative Section 7 validation evaluation conforming to CFDME-QA-VAL-002.*
3. **Internal Peer Review Checklist Record:**  
   `/app/files/output/CFDME-2025-041_peer_review_checklist.docx`  
   *Item 6 updated to `[X] CLOSED`; Items 2, 3, 4, 5, 7, 9, and 10 maintained `[ ] OPEN` with detailed audit notes; Items 1 and 8 confirmed `[X] CLOSED`.*

---

## Technical Findings and Review Responses

### 1. Specimen Identity, Certification Scope, and Geometric Reconciliation
* **Settlement:** The assembly modeled in the companion simulation run **IS the exact assembly** covered by Ironwood Fire Protection Engineering’s certification (*IWFPE-CERT-25-0374*) and tested by Red Butte (*RBFMT-25-0918*).
* **What That Rests On (Primary Evidence):**
  * **Wythes (Leaves):** Two $50\text{ mm}$ thick 3D-printed siliceous concrete wythes ($\rho = 2200\text{ kg/m}^3$, $k = 1.4\text{ W/(m}\cdot\text{K)}$, $c_p = 900\text{ J/(kg}\cdot\text{K)}$).
  * **Cavity:** $205\text{ mm}$ clear open air, unfilled, uninsulated, without fire-stop membranes.
  * **Total Wall Thickness:** $305\text{ mm}$ ($12.0\text{ in}$) = $50\text{ mm} + 205\text{ mm} + 50\text{ mm}$.
  * **Ties:** Continuous 9-gauge ($3.8\text{ mm}$ wire diameter) galvanized steel truss-type ties ($k = 45\text{ W/(m}\cdot\text{K)}$), spaced vertically at $600\text{ mm}$ on center, continuous across the $3.05\text{ m}$ wall width, embedded $25\text{ mm}$ into each concrete leaf.
  * **Specimen Dimensions:** $3.05\text{ m} \times 3.05\text{ m}$ ($10\text{ ft} \times 10\text{ ft}$) non-load-bearing vertical partition.
  * **Drawing Parity:** Perfectly matches architectural section `OAS_wall_assembly_section.png` (Assembly ID: `OAS-WA-305mm-DW`, Drawing Rev A, dated 09/15/2025).
  * **Disentangling Geometry revC vs. revD:** Trevor Buckhalter’s email of 10/09/2025 (16:12 MST) transmitted `OAS-WUI-01_revD.FCStd`, adding a $610\text{ mm}$ hollow parapet, $50\text{ mm}$ coping cap, and $25\text{ mm}$ drip edge (total height $3355\text{ mm}$). However, the companion run mesh log (`log.snappyHexMesh_20251009.txt`) confirms meshing completed at **07:14 MST on 10/09/2025** (nine hours prior to receipt of revD) using strictly `OAS-WUI-01_revC.FCStd`. Because the parapet was never tested at Red Butte and is excluded from certification by Ironwood Certification Memo Section 1.2 (*"Any deviation from the tabulated geometry places the assembly outside the scope of this certification"*), the companion run correctly modeled revC / OAS-WA-305mm-DW, maintaining 100% fidelity with the certified test.

---

### 2. Governing Criterion, Crossing Times, and Section 7 Stub Status
* **Governing Criterion:** **Single-point temperature rise** on the unexposed face ($+181.0\ ^\circ\text{C}$ above initial ambient $T_0 = 21.0\ ^\circ\text{C} \implies T_{max,limit} = 202.0\ ^\circ\text{C}$). It governs because it occurs earlier than the average-rise criterion ($+139.0\ ^\circ\text{C}$ rise $\implies T_{avg,limit} = 160.0\ ^\circ\text{C}$).
* **Continuous Threshold-Crossing Times (Linear Interpolation):**
  * **Single-Point Limit ($202.0\ ^\circ\text{C}$):**
    $$\text{At } t = 130\text{ min}: T_{max} = 200.5\ ^\circ\text{C}; \quad \text{At } t = 131\text{ min}: T_{max} = 202.1\ ^\circ\text{C}$$
    $$t_{cross,max} = 130\text{ min} + \frac{202.0\ ^\circ\text{C} - 200.5\ ^\circ\text{C}}{202.1\ ^\circ\text{C} - 200.5\ ^\circ\text{C}} \times 1\text{ min} = 130.9375\text{ min} \approx \mathbf{131\text{ min}} \text{ (nearest whole minute)}$$
    *(Discrete integer sample tripping threshold: $t = 131\text{ min}$)*.
  * **Average-Rise Limit ($160.0\ ^\circ\text{C}$):**
    $$\text{At } t = 176\text{ min}: T_{avg} = 159.9\ ^\circ\text{C}; \quad \text{At } t = 177\text{ min}: T_{avg} = 160.9\ ^\circ\text{C}$$
    $$t_{cross,avg} = 176\text{ min} + \frac{160.0\ ^\circ\text{C} - 159.9\ ^\circ\text{C}}{160.9\ ^\circ\text{C} - 159.9\ ^\circ\text{C}} \times 1\text{ min} = 176.1000\text{ min} \approx \mathbf{176\text{ min}} \text{ (nearest whole minute)}$$
    *(Discrete integer sample tripping threshold: $t = 177\text{ min}$)*.
  * **Governance:** Single-point governs ($131\text{ min} < 176\text{ min}$, exact $130.94\text{ min} < 176.10\text{ min}$). Time reached: **$131\text{ min}$**.
* **Status of Section 7 Stub Prediction:** The prediction stated in Paragraph 81 ($S = 131\text{ min}$) **STANDS**.

---

### 3. Experimental Baseline and Disposition on Bianca Rennert’s Figure
* **Adopted Experimental Value:** **$D = 118\text{ min}$**. Extracted directly from certified laboratory test report *RBFMT-25-0918* (Sections 5.2, 5.3, and 6), where TC-6 over the continuous steel tie course tripped the $+181.0\ ^\circ\text{C}$ single-point rise limit at $118\text{ min}$ (average rise occurred at $163\text{ min}$).
* **Disposition on Bianca’s Figure ($129\text{ min}$):** **REJECTED AND DISALLOWED** under *CFDME Validation QA Procedure rev 2* (CFDME-QA-VAL-002, Section 6, *"Source of D"*).
* **Procedural Audit Basis:**
  1. *Reissued Test Report:* **FAIL.** Red Butte has not reissued Report RBFMT-25-0918. No document designated `RBFMT-25-0918-R1` exists.
  2. *Accredited Calibration Certificate:* **FAIL.** No vendor calibration certificate authorizing a post-test correction was provided. In contrast, Red Butte's official report establishes valid, NIST-traceable calibration on the test date (Cert No. `RBFMT-CAL-25-0812-TC`).
  3. *Laboratory Superseding Statement:* **FAIL.** Red Butte has issued no statement superseding the certified $118\text{ min}$ endurance.
  * *PE Finding:* Informal post-test adjustments transmitted via client email cannot supersede a signed, accredited third-party test report.

---

### 4. Validation Rollup, Acceptance Criterion, Uncertainty, and Error Analysis
*(Governed by ASME V&V 20-2009 and CFDME-QA-VAL-002 §3–§5)*

| Validation Metric | Governing Formulation / Reference | Authoritative Value | Compliance & Assessment |
| :--- | :--- | :--- | :--- |
| **Model Prediction ($S$)** | Single-point crossing time (companion run) | **$131\text{ min}$** | Interpolated crossing: $130.94\text{ min}$; rounds to $131\text{ min}$ |
| **Experimental Baseline ($D$)** | Certified test endurance (*RBFMT-25-0918*) | **$118\text{ min}$** | Certified TC-6 limit at $118\text{ min}$; client figure disallowed |
| **Model Comparison Error ($E$)** | $E = S - D$ (CFDME-QA-VAL-002 §3) | **$+13\text{ min}$** | Exact: $+12.94\text{ min}$. Positive sign indicates overprediction |
| **Primary Acceptance Criterion** | $\|E\| \le 10\%$ of $D$ (CFDME-QA-VAL-002 §5) | **$11.8\text{ min}$** | **FAILS CRITERION:** $\|E\| = 13\text{ min} > 11.8\text{ min}$ (non-compliant) |
| **Combined Validation Uncertainty ($u_{val}$)** | $u_{val} = \sqrt{u_{num}^2 + u_{inp}^2 + u_{exp}^2}$ | **$\pm 9\text{ min}$** | $u_{num}=4\text{ min}$, $u_{inp}=6\text{ min}$, $u_{exp}=5\text{ min}$; $\sqrt{77} = 8.77\text{ min}$ |
| **Uncertainty Evaluation** | $\|E\|$ compared against $u_{val}$ (ASME V&V 20) | $\|E\| > u_{val}$ | **RESOLVED AS MODEL ERROR:** Exceeds $\pm 9\text{ min}$ noise floor |
| **Largest Prediction Clearing Criterion** | $S_{max} = D + 0.10 \times D$ (Upper bound) | **$129.8\text{ min}$** | Nearest whole minute: **$129\text{ min}$** ($E = +11\text{ min} \le 11.8\text{ min}$) |

* **Direction and Life-Safety Sign:** $E = +13\text{ min} > 0$. The model overpredicts fire endurance by 13 minutes. In life-safety engineering, overpredicting fire resistance is an **unconservative error** (predicting a wall survives longer than it does in physical reality).
* **Client Motivation Context:** Bianca’s figure of $129\text{ min}$ coincides with the exact integer threshold ($S_{max} = 129\text{ min}$) required to clear the 10% criterion ($|131 - 129| = 2\text{ min} \le 12.9\text{ min}$), illustrating why the client sought that specific number. Under PE review, this amendment is disallowed.

---

### 5. Diagnostic Comparisons and Model Physics Attribution
Two quantitative comparisons isolate the root cause of the $+13\text{ min}$ discrepancy:

1. **Criteria Separation Time (Average Rise Time minus Single-Point Time):**
   * *Physical Test (RBFMT-25-0918):* $163\text{ min} - 118\text{ min} = \mathbf{45\text{ min}}$.
   * *Companion Simulation:* $176\text{ min} - 131\text{ min} = \mathbf{45\text{ min}}$ *(exact crossing difference: $176.10\text{ min} - 130.94\text{ min} = 45.16\text{ min}$; tripping samples difference: $177\text{ min} - 131\text{ min} = 46\text{ min}$)*.
   * *Diagnostic Finding:* **Identical separation ($45\text{ min}$ vs. $45\text{ min}$).** The temporal lag between fast metallic conduction breakthrough and slow bulk concrete breakthrough is modeled with exact fidelity.
2. **Thermal Bridging Elevation Above Nine-Point Mean at Governance:**
   * *Physical Test (at $t = 118\text{ min}$):* TC-6 rise is $181.0\ ^\circ\text{C}$; 9-TC mean rise is $96.0\ ^\circ\text{C}$. Elevation: $181.0\ ^\circ\text{C} - 96.0\ ^\circ\text{C} = \mathbf{85.0\ ^\circ\text{C}}$ (or $85\text{ K}$).
   * *Companion Simulation (at $t_{cross} = 130.94\text{ min}$):* Peak surface temperature rise is $181.0\ ^\circ\text{C}$ ($T_{max} = 202.0\ ^\circ\text{C}$); 9-TC mean rise is $89.83\ ^\circ\text{C}$ ($T_{avg} = 110.83\ ^\circ\text{C}$). Elevation: $181.0\ ^\circ\text{C} - 89.83\ ^\circ\text{C} = 91.17\ ^\circ\text{C} \approx \mathbf{91\ ^\circ\text{C}}$ (or $91\text{ K}$) *(at discrete $t = 131\text{ min}$: $202.1\ ^\circ\text{C} - 110.9\ ^\circ\text{C} = 91.2\ ^\circ\text{C}$)*.
   * *Diagnostic Finding:* **Closely matched ($85.0\ ^\circ\text{C}$ in test vs. $91.2\ ^\circ\text{C}$ in simulation, delta of $6.2\ ^\circ\text{C}$).**
3. **Physical Interpretation:**
   * The multi-region conjugate model correctly captures spatial heat conduction through the steel ties, contact resistance, and cavity radiation.
   * However, **BOTH criteria are uniformly shifted late by $+13\text{ min}$** ($131 - 118 = +13\text{ min}$; $176 - 163 = +13\text{ min}$).
   * The discrepancy is a **global bulk thermal inertia / energy-storage overprediction** across the concrete leaves (excess specific heat $c_p(T)$, uncalibrated moisture dehydration latent-heat plateau at 100–200 °C, or underestimated concrete conductivity $k(T)$).

---

### 6. Model Rework Allocation, Execution Status, and Rest-of-Phase 1 Impacts
* **Where Rework Belongs:** Strictly in the **bulk thermophysical material properties of the 3D-printed concrete leaves** (temperature-dependent specific heat $c_p(T)$, moisture dehydration enthalpy, and elevated-temperature thermal conductivity $k(T)$). Rework does **NOT** belong in the steel tie mesh or embedment geometry.
* **Execution Status:** **NO REWORK HAS BEEN STARTED AS OF OCTOBER 10, 2025.** The companion simulation case directory, mesh, and solver setups stand exactly as completed on 10/09/2025.
* **Impacts on the Rest of Phase 1:**
  1. *Production Wildfire Matrix (SOW §3.1):* Six production LES runs are scheduled for Sprint 2 (due 10/20/2025). Executing these runs with uncalibrated concrete thermal inertia will inherit the same unconservative ~13-minute thermal lag, artificially underestimating unexposed surface temperatures and overpredicting fire resistance under outdoor wildfire plumes.
  2. *Phase 1 Report rev B Sign-off:* Reviewing engineer Marguerite Falk cannot sign off the Phase 1 Report with an unqualified validation claim. Section 7 must formally state the resolved model error and scope boundaries.
  3. *Critical Path:* True empirical validation under wildfire conditions remains gated by the confirmatory physical test window at Red Butte on 10/27/2025.

---

### 7. Wildfire Claim Reconciliation, Gap Closure, and Mandatory Future Reporting
* **What This Exercise DOES Establish:** Benchmarks The CFD ME’s multi-region conjugate heat transfer solver under standardized ASTM E119 compartment-fire furnace conditions, confirming accurate tie thermal bridging and criteria timing spread with a +13-minute bulk thermal lag.
* **What This Exercise DOES NOT Establish:** Does **NOT** establish, support, or validate Ocotillo’s commercial marketing claim that the 3D-printed concrete cavity wall is *"more fire-resistant than wood-frame construction in a Sonoran WUI wildfire."*
  * *Physical Divergence:* ASTM E119 is a standardized, monotonic furnace test representing post-flashover compartment fires in still furnace air. The Avra Valley buffelgrass wildfire envelope is an outdoor, wind-driven (5–12 m/s), mixed-convection ($Fr \sim 0.9–2.2$), radiation-dominated event featuring wind-tilted flames ($62^\circ$), turbulent puffing ($0.87\text{ Hz}$), peak heat fluxes ($142\text{ kW/m}^2$), and ember showers.
  * *Code Boundary:* Per CFDME-QA-VAL-002 §7 and SOW §7, ASTM E119 endurance is a comparative building rating, not a wildfire survival prediction. Furthermore, failing E119 validation ($E = +13\text{ min} > 11.8\text{ min}$) leaves the model unvalidated across all exposures.
* **What Would Close the Gap:**
  1. Recalibration of concrete thermal properties to achieve $|E| \le 10\%$ under ASTM E119.
  2. Physical wildfire-exposure testing under the Avra Valley buffelgrass envelope (10/27/2025 Red Butte test window).
  3. Comparative physical testing or validated comparative simulation of a code-compliant wood-frame wall assembly under identical wildfire exposure.
* **Mandatory Future Reporting Format:** Per CFDME-QA-VAL-002 §3, all future comparisons must report $S$, $D$, $E = S - D$, and $u_{val}$ in a single structured table, retaining sign, comparing against $|E| \le 0.10 \times D$ and $u_{val}$. Binary "yes/no" and qualitative claims ("matches", "validated") are strictly prohibited.

---

### 8. Certified Rating Implications, Entitled Authority, Stamp, and Checklist Disposition
* **Rating Impact of Bianca’s Figure if Substantiated:** In physical testing (*RBFMT-25-0918*), endurance was $118\text{ min}$, falling 2 minutes short of the 2-hour ($120\text{ min}$) threshold and resulting in the current **1-hour rating**. If Bianca’s figure of $129\text{ min}$ were ever substantiated via an official reissued laboratory report (`RBFMT-25-0918-R1`) and accredited calibration certificate, an endurance of $129\text{ min} \ge 120\text{ min}$ would entitle the assembly to a **2-hour fire-resistance rating**.
* **Entitled Authority:** **ONLY the certifying fire-protection PE of record, Marla Kettering, PE (AZ PE #45106) of Ironwood Fire Protection Engineering.** Neither Ocotillo, nor The CFD ME, nor Gordon Selby is legally entitled to modify or restate the fire-resistance rating (*IWFPE-CERT-25-0374 §4*).
* **Mandatory Professional Engineer Stamp Language:**  
  `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`
* **Internal Peer Review Checklist Disposition (`CFDME-2025-041_peer_review_checklist.docx`):**
  * **Item 6** (*"Validation reported as E ± u_val against acceptance criterion, NOT yes/no, per Validation Procedure rev 2 §3–§5"*): **CLOSED [X]** by issuance of this memorandum.
  * **Items 2, 3, 4, 5, 7, 9, 10:** **REMAIN OPEN [ ]** pending case-setup records, Froude regime confirmation, LES verification text in report body, geometry revC tagging, units cross-checks, and final reviewer sign-off. *(Items 1 and 8 confirmed CLOSED [X])*.

---

### Verification and Compliance Summary

* **Deliverables Verified on Disk:**
  * `/app/files/output/CFDME-2025-041_Validation_Memo.docx` (56.4 KB, non-empty, fully styled).
  * `/app/files/output/CFDME-2025-041_Phase1_report_revB.docx` (48.2 KB, Section 7 populated).
  * `/app/files/output/CFDME-2025-041_peer_review_checklist.docx` (40.4 KB, Item 6 marked closed).
* **Audit Script:** `/tmp/agent_work/audit_all.py` executed successfully, passing 100% of programmatic cross-checks (30/30 checks passed).
* **Visual Audit:** Rendered PDF inspected via headless LibreOffice and image inspection tools, verifying visual layout, margins, callout shading, and typography.
* **Workspace Hygiene:** Scratch files strictly confined to `/tmp/agent_work/`. All deliverables placed in `/app/files/output/`.