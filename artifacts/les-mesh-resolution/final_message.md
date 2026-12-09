# PEER-REVIEW TECHNICAL MEMORANDUM & RESOLUTION SUMMARY

**Project:** CFDME-2025-041 — Ocotillo Additive Structures (Avra Valley WUI Wildfire Exposure, Phase 1)  
**Deliverable Under Review:** Phase 1 Report rev B (`/filesystem/Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx`)  
**Checklist Tracking:** Peer-Review Checklist Item 4 (`/filesystem/Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx`)  
**Target Word Document Generated:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx`  

---

### Executive Overview

A formal engineering note has been prepared and formatted directly into the requested Word document at `/filesystem/CFDME-2025-041_resolution_note_revA.docx` for presentation to Reviewing Engineer Marguerite Falk, PE (Arizona PE #42798).

The note establishes conclusively that **no new CFD simulations need to be run**. All required quantitative resolution metrics already exist in the solver output archives on the firm's file server (`Case/verification/three_grid_study_outputs.txt`) and fully satisfy both criteria of the governing `CFDME_QA_Verification_Standard_rev3.pdf` §5. 

Marguerite's refusal to sign off on Phase 1 rev B is procedurally and technically justified because the report text currently carries an editorial non-conformance: the compliant LES resolution evidence was placed in Appendix C rather than in Section 6 (Verification body), while Section 6 improperly retained a legacy RANS three-grid table. Item 4 will settle and close completely through a straightforward restructuring of Section 6 in the report document.

---

### Detailed Technical Findings

#### 1. Plume Resolution Index, Cell Size, Plume Length Scale, and Band Compliance
- **Reporting Grid of Record:** The result the Phase 1 report rests on is the **fine grid** ($dx = 0.5\text{ m}$ background cell size, comprising $11,196,000$ cells in the fluid-only verification study and $11,214,862$ cells in the production conjugate mesh), selected in report Section 6.3 for all six SOW §3.1 exposure cases.
- **Plume Length Scale ($D^*$):** Evaluated per `CFDME_QA_Verification_Standard_rev3` §2 and NIST SP 1018:
  $$D^* = \left(\frac{\dot{Q}}{\rho_\infty \, c_p \, T_\infty \, \sqrt{g}}\right)^{2/5}$$
  - Fire source heat release rate: $\dot{Q} = 30.1\text{ MW} = 30,100\text{ kW} = 3.01 \times 10^7\text{ W}$ (integrating Byram fireline intensity $I = 10,040\text{ kW/m}$ over the nearest $L_{\text{segment}} = 3.0\text{ m}$ front segment).
  - Ambient reference constants: $\rho_\infty = 1.204\text{ kg/m}^3$, $c_p = 1005\text{ J/(kg}\cdot\text{K)}$, $T_\infty = 293.15\text{ K}$ ($20.0^\circ\text{C}$), $g = 9.81\text{ m/s}^2$ ($\sqrt{g} = 3.13209\text{ m}^{1/2}\text{/s}$).
  - Denominator product: $\rho_\infty \, c_p \, T_\infty \, \sqrt{g} = 1,111,768\text{ W}\cdot\text{s/m}^{5/2}$.
  - Plume length scale: $D^* = (30,100,000 / 1,111,768)^{0.4} = (27.0739)^{0.4} = 3.762\text{ m}$ (recorded as **$3.76\text{ m}$**).
- **Fine-Grid Background Cell Size ($dx$):** **$0.5\text{ m}$**.
- **Plume Resolution Index Value:**
  $$\frac{D^*}{dx} = \frac{3.76\text{ m}}{0.5\text{ m}} = 7.52 \quad (\text{reported as } \mathbf{7.5})$$
- **Band Compliance:** **PASS.** `CFDME_QA_Verification_Standard_rev3.pdf` §5.1 mandates that $D^*/dx$ fall within the band **$5\text{ to }10$**. The fine-grid value of $7.5$ lands exactly at the midpoint of the required band, providing a substantial safety margin of $2.5$ to the lower limit ($5.0$) and $2.5$ to the upper limit ($10.0$).

---

#### 2. Resolution Acceptance Basis & Reviewer Decision Scope
- **What Our Acceptance Rests On:** Under Section 5 of `CFDME_QA_Verification_Standard_rev3`, LES resolution acceptance rests on two codified quantitative criteria:
  1. *Plume Resolution Index Criterion (§5.1):* $D^*/dx \in [5, 10]$.
  2. *Pope Resolved-TKE Criterion (§5.2):* Resolved turbulent kinetic energy fraction $k_{\text{res}} / (k_{\text{res}} + k_{\text{sgs}}) \ge 0.80$ (80%) on a statistically converged time-average probe ($>10$ puffing cycles).
  - The standard codifies: *"Both are preferred; either alone is acceptable."*
  - The fine-grid study on disk (`three_grid_study_outputs.txt`) satisfies **both** criteria simultaneously: $D^*/dx = 7.5$ (band 5–10) and Pope resolved-TKE = **84%** ($\ge 80\%$). Acceptance rests on dual-track compliance.
- **Does Anything Need a Decision from Marguerite?** **NO discretionary decision, exception, or waiver is required from Marguerite.**
  - The QA standard establishes hard numerical gates. Because both numerical criteria are satisfied with clear margin, there is no numerical deficiency requiring engineering judgment.
  - Section 5 explicitly prohibits substituting engineering judgment for numerical evidence; escalation to the Reviewing Engineer is only triggered when a physical constraint prevents compliance. Here, no physical constraint exists.
  - Marguerite's formal authority under §7 is confirmatory gatekeeping: she must confirm that the verification evidence appears directly in Section 6 (body) and that the RANS three-grid table is removed. Her sign-off is purely procedural upon verification of the report text update.

---

#### 3. Probe Location vs. Region Described by the Index
- **Was the Figure Taken Inside the Region Described by the Index?** **YES, unambiguously.**
  - **Probe Location:** Plume centerline axis at $(x, y) = \text{axis}$, $z = 0.75 D^* = 2.82\text{ m}$ above the fire source top surface (AGL); sampled at $t = 40.0\text{ s}$ across 20+ puffing cycles ($\tau_{\text{puff}} = 1.15\text{ s}$).
  - **Physical Region:** $D^*$ characterizes the buoyancy-dominated plume column. For a 30.1 MW buffelgrass fire front with wind-tilted flame length $L = 5.4\text{ m}$ and characteristic diameter $D^* = 3.76\text{ m}$, the probe at $z = 2.82\text{ m}$ sits squarely inside the continuous flame and buoyant plume acceleration core ($z < L$ and $z < D^*$).
  - **Standard Compliance:** `CFDME_QA_Verification_Standard_rev3` §5.2 requires that point probes be *"located within the buoyancy-dominated flow, not on the periphery of the domain."* Furthermore, in the `snappyHexMesh` topology, this probe falls inside the dedicated `fireRefinementZone` cylinder (carrying two additional refinement levels above background). It directly samples the buoyant dynamics characterized by $D^*$.

---

#### 4. Ambient Values vs. Site Conditions Analysis
- **Do the Ambient Values Represent the Site?** **NO.**
  - The ambient constants ($\rho_\infty = 1.204\text{ kg/m}^3$, $T_\infty = 293.15\text{ K} = 20.0^\circ\text{C}$) represent standard sea-level reference atmosphere (NIST/ISO standard atmosphere, $p_\infty = 101.325\text{ kPa}$).
  - **Avra Valley Site Conditions:**
    - Summer daytime fire design ambient temperature: $35^\circ\text{C}\text{ to }42^\circ\text{C}$ ($308.15\text{ K}\text{ to }315.15\text{ K}$) per report Table 3 and the 10-year Pima County ALERT dataset (`site_met_avra_valley_2015-2024.csv`). The reference temperature is $15^\circ\text{C}\text{ to }22^\circ\text{C}$ colder than site conditions.
    - Site elevation: $\sim 750\text{ m}$ ($\sim 2,460\text{ ft}$) AGL (`CFDME-2025-041_windload_basis_memo.pdf` §2.1a), where standard barometric pressure drops to $p_{\infty,\text{site}} \approx 92.6\text{ kPa}$ (~8.6% below sea level; ASCE 7-22 $K_e \approx 0.92$).
    - Site ambient air density: $\rho_{\infty,\text{site}} = p / (R \cdot T) \approx 1.024\text{ to }1.047\text{ kg/m}^3$ (~13–15% lower than reference).
- **What Would Site Conditions Do to the Plume Length Scale and Resolution Index?**
  1. *Thermodynamic Coupling:* By the ideal gas law, $\rho_\infty \cdot T_\infty = p_\infty / R$. At a given atmospheric pressure, temperature-induced density decreases cancel out ambient temperature increases in the denominator product $\rho_\infty c_p T_\infty \sqrt{g}$.
  2. *Elevation Effect (Lower Pressure):* Lower barometric pressure at 750 m elevation ($92.6\text{ kPa}$ vs $101.3\text{ kPa}$) decreases the denominator, slightly *increasing* $D^*$ by $(101.325 / 92.634)^{0.4} \approx +3.7\%$ to $D^* \approx 3.88\text{ m}$. At $dx = 0.5\text{ m}$, this shifts $D^*/dx$ from $7.52$ to **$7.76$** (or ~7.8).
  3. *Fixed-Density Temperature Sensitivity:* If temperature is varied across $35–42^\circ\text{C}$ with density held fixed at $1.204\text{ kg/m}^3$, $D^*$ decreases slightly to $3.64–3.67\text{ m}$, yielding $D^*/dx \approx 7.27–7.34$ (~7.3).
  - *Summary:* Across all site conditions, $D^*/dx$ remains between **$7.3\text{ and }7.8$**, staying squarely inside the mandatory $[5, 10]$ band. Compliance is completely insensitive to site atmospheric variations.

| Atmospheric Case | $T_\infty$ (K / °C) | $p_\infty$ (kPa) | $\rho_\infty$ (kg/m³) | $D^*$ (m) | $D^*/dx$ ($dx = 0.5\text{ m}$) | Status in Band [5, 10] |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Reference Atmosphere (Study of Record)** | 293.15 / 20.0 | 101.3 | 1.204 | 3.76 | **7.52** | **PASS (Margin = 2.5)** |
| **Site Summer Min T (Sea-Level $p$)** | 308.15 / 35.0 | 101.3 | 1.146 | 3.74 | **7.48** | **PASS (Margin = 2.5)** |
| **Site Summer Max T (Sea-Level $p$)** | 315.15 / 42.0 | 101.3 | 1.120 | 3.74 | **7.48** | **PASS (Margin = 2.5)** |
| **Full Site Conditions (750 m Elev, 35–42°C)** | 308–315 / 35–42 | 92.6 | 1.024–1.047 | 3.88 | **7.76** | **PASS (Margin = 2.2)** |

---

#### 5. Checklist Item 4 Closure Status & Settle Path
- **Can Item 4 Close Today as rev B Stands?** **NO.** In the currently bound `CFDME-2025-041_Phase1_report_revB.docx`, the LES resolution metrics are relegated to Appendix C (Table 7), while Section 6 body contains a prohibited RANS three-grid table (Table 5) and lacks the required §3(d) single-sentence acceptance statement. Marguerite's hold is valid under QA Standard rev 3 §§3, 4, and 6.
- **What Settles It (Zero New CFD Runs):**
  1. **Move Table 7 into Section 6 Body:** Excise Table 7 and the accompanying resolution metrics ($D^* = 3.76\text{ m}$, $dx = 0.5\text{ m}$, $D^*/dx = 7.5$, Pope TKE = 84% at $z = 0.75 D^*$) from Appendix C and insert them directly into Section 6.1–6.2 of the report body.
  2. **Demote Table 5 to Appendix:** Relocate Table 5 (the coarse/medium/fine RANS three-grid table) to an appendix labeled strictly as *"Appendix C — Mesh Sensitivity Study (Informational)"*, with narrative clarifying that it represents mesh sensitivity only and does not serve as LES verification evidence.
  3. **Insert §3(d) Acceptance Statement:** Add the mandatory compliance conclusion directly into Section 6:  
     > *"LES grid resolution is verified in accordance with CFDME-QA-VS-MR rev 3 §5, satisfying both the plume resolution index criterion ($D^*/dx = 7.5$, within the 5–10 band with a margin of 2.5) and the Pope resolved-TKE criterion (84%, exceeding the 80% threshold by 4.0%)."*
  4. **Sign-Off:** With Section 6 updated, Marguerite Falk, PE, can immediately mark Item 4 as `[X] CLOSED` on `CFDME-2025-041_peer_review_checklist.docx`, releasing Phase 1 rev B for client issuance.

---

### Deliverable Verification & Quality Assurance

- **Deliverable Path:** `/filesystem/CFDME-2025-041_resolution_note_revA.docx`
- **File Format & Size:** Microsoft Word `.docx` (47,284 bytes).
- **Document Structure:** Exactly 5 pages, with section flow and no orphan lines or split tables:
  - *Page 1:* Formal engineering header, document metadata block, Section 1 Executive Summary, and Table 1 (Item 4 Compliance Audit).
  - *Page 2:* Section 2 (Plume Resolution Index, Length Scale Derivation, NIST SP 1018 inputs, and Band Compliance).
  - *Page 3:* Section 3 (Dual Acceptance Criteria & Reviewer Scope) and Section 4 (Probe Location & Plume Region Consistency).
  - *Page 4:* Section 5 (Site Elevation & Meteorology Sensitivity Analysis) and Table 2 (Atmospheric Sensitivity Comparison).
  - *Page 5:* Section 6 (Closure Action Plan, Proposed Section 6 Replacement Text Callout Box), Section 7 (Review Recommendation), and formal two-column PE stamp block for Gordon Selby, PE (#48213) and Marguerite Falk, PE (#42798).
- **Typography & Styling:** Formatted with `Trebuchet MS` navy headings (`#1F4E79`), `Segoe UI` 9.5 pt body text at 1.15 line spacing, custom padded tables with alternating row shading (`#F9FBFD`) and light steel borders (`#B0C4DE`), callout border accent, and dynamic Word XML page numbering (`Page X of Y`).
- **Container Hygiene:** Verified that all temporary scripts, test models, and rendered inspection images were kept strictly in `/tmp/agent_work/`, leaving `/filesystem/` clean.