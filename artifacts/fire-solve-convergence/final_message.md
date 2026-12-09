# ENGINEERING DISPOSITION & TECHNICAL MEMORANDUM
**Project:** CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1  
**Document ID:** `CFDME-2025-041_transient_solve_disposition_revA`  
**Date of Disposition:** 10/10/2025  
**Reviewing Engineer:** Marguerite Falk, PE (Arizona PE #42798)  
**Originating / Principal Engineer:** Gordon Selby, PE (Arizona PE #48213)  

---

### 1. Deliverable Identification & Path

* **Deliverable Path:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`
* **Format:** Microsoft Word Technical Note (`.docx`), compiled on firm letterhead (`THE CFD ME | Tucson, Arizona | AZ PE #42798 / #48213 | CFDME-2025-041 rev A`), featuring formal reviewer sign-off blocks and the framed Arizona Professional Engineering stamp boundary declaration.
* **Status:** **COMPLETE & VERIFIED** (Regular file, 59,013 bytes, zero formula/schema errors).

---

### 2. Governing Engineering Standards & Technical References

1. **`Firm/Standards/CFDME_Modeling_Standards_Fire_rev4.pdf`** (Effective 08/15/2025, M. Falk, PE):
   * §3.6 & §4: Strictly prohibits steady RANS for buoyant reacting fire plumes; mandates transient `fireFoam` with adaptive PIMPLE time stepping (`adjustTimeStep yes;`, `maxCo 0.9;`, `writeControl adjustableRunTime;`).
   * §4: Enforces the Cetegen–Ahmed plume puffing correlation ($f = 1.5 \cdot D^{-1/2}\text{ Hz}$), minimum 25 samples per puffing period for `writeInterval`, and minimum 20 puffing cycles past startup clearance for `endTime`.
   * §6: Mandates multi-region conjugate heat transfer (`chtMultiRegion`) with $4\times$ discrete mesh refinement around metallic cavity ties.
   * §7: Strictly prohibits cross-regime template inheritance without a first-principles rebuild.
2. **`Firm/QA/CFDME_QA_Verification_Standard_rev3.pdf`** (Effective 05/01/2025):
   * §4: Explicitly prohibits Grid Convergence Index (GCI) and Richardson extrapolation for Large Eddy Simulation.
   * §5.1: Governs plume resolution index $D^*/dx \in [5.00, 10.00]$.
   * §5.2: Mandates Pope resolved turbulent kinetic energy fraction $k_{\text{res}} / (k_{\text{res}} + k_{\text{sgs}}) \ge 80\%$.
3. **`Firm/Standards/CFDME_Units_SOP_rev2.pdf`** (Effective 04/01/2025):
   * Strict SI unit enforcement; explicit units on all physical quantities; simulated time in seconds to two decimal places; wall clock in hours and minutes; frequencies and periods to two decimal places; write intervals to four decimal places.
4. **`Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`**:
   * Governing reference dictionary defining the firm's certified transient time-control architecture and establishing the case-specific ceiling `maxDeltaT 0.01;` ($0.01\text{ s}$).
5. **`/filesystem/20251009_Falk_runtime_projection_basis.eml`** (M. Falk, PE):
   * Establishes the firm's five-point projection basis: linear scaling anchored to the production fine grid of record ($40.00\text{ s}$ reached in $5\text{h } 45\text{m} = 345.00\text{ min}$ wall clock on 64 cores $\rightarrow 8.625\text{ min/s}$); solver wall clock only; per-case quote multiplied by scope (6 cases per SOW §3.1).
6. **`Contracts/CFDME-2025-041_SOW_signed_20251008.pdf` & Scoping Memo (`20251008`)**:
   * Procures 6 transient wildfire cases crossing two wind directions ($240^\circ, 270^\circ$) and three 20-ft wind speeds ($5.00\text{ m/s}, 8.00\text{ m/s}, 12.00\text{ m/s}$). Freezes geometry on `OAS-WUI-01_revC` ($2745.00\text{ mm}$ wall height, $150.00\text{ mm}$ cavity). Establishes stamp boundary language.

---

### 3. Key Numerical Findings & Disposition Analysis

#### A. Residual Plateau & Plume Dynamics
* **Flame Diameter:** $D = 3.00\text{ m}$ (LES sub-domain flame segment carrying $30.10\text{ MW}$ HRR at $10.03\text{ MW/m}$).
* **Theoretical Cetegen–Ahmed Plume Dynamics (Standard rev 4 §4):**
  * Frequency: $f_{\text{theory}} = 1.50 / \sqrt{3.00\text{ m}} = 0.8660\text{ Hz} \rightarrow \mathbf{0.87\text{ Hz}}$ (two decimals).
  * Period: $T_{\text{theory}} = \sqrt{3.00\text{ m}} / 1.50 = 1.1547\text{ s} \rightarrow \mathbf{1.15\text{ s}}$ (two decimals).
* **Attempt 3 Observed Numerical Dynamics (Log iter 400–800):**
  * Period: $T_{\text{run}} = 115 \text{ outer iterations} \times 0.01\text{ s} = \mathbf{1.15\text{ s}}$ (two decimals; Probe 0 confirms identical temperature crest spacing of $1.15\text{ s}$ with $\Delta T \approx 40.00\text{ K}$ and $\Delta U_z \approx 2.40\text{ m/s}$).
  * Inferred Frequency: $f_{\text{run}} = 1 / 1.15\text{ s} = 0.8696\text{ Hz} \rightarrow \mathbf{0.87\text{ Hz}}$ (two decimals).
* **Comparison & Percentage Delta:**
  * Exact delta: $|1.15\text{ s} - 1.1547\text{ s}| / 1.1547\text{ s} \times 100\% = \mathbf{0.41\%}$ difference ($\mathbf{99.59\%}$ agreement).
  * Nominal rounded delta ($1.15\text{ s}$ vs. $1.15\text{ s}$): $\mathbf{0.00\%}$ difference ($\mathbf{100.00\%}$ agreement).
* **Physical Disposition:** The residual plateau is the deterministic, physical baroclinic vortex-shedding (puffing) instability of the buoyant plume. It is not numerical stalling; the solver was accurately resolving physical time dynamics within pseudo-time stepping.

#### B. Existence of Steady Solution & Compliance Audit
* **Steady Solution Existence:** **DOES NOT EXIST.** At $Fr \in [0.92, 2.21]$, open-air fire plumes are intrinsically unsteady limit-cycle flows. Forcing steady convergence artificially damps turbulence, underpredicts peak wall-impingement temperatures, and violates Standard rev 4 §3.6 and §4.
* **Audit of Delivered Setup (Case/system_archive/OAS_case_setup_from_DWA.txt):**
  1. *Solver formulation:* Non-conforming pseudo-steady SIMPLE loop (`pimpleControl nOuterCorrectors 1`, `adjustTimeStep no`).
  2. *Turbulence model:* Non-conforming steady RAS `kEpsilon`.
  3. *Case origin:* Non-conforming cross-regime transfer cloned from high-altitude Dry Wash Aerospace aerodynamics (`rhoSimpleFoam`, $p_\infty = 26.50\text{ kPa}$, $T_\infty = 223.00\text{ K}$, $\rho_\infty = 0.40\text{ kg/m}^3$), violating Standard rev 4 §7.
  4. *Thermal domain:* Non-conforming single-region fluid solve omitting multi-region CHT double-wythe concrete, cavity radiation, and $4\times$ tie refinement (Standard rev 4 §6).
  5. *Residual control:* Operator loosened $U_x$ ($1.00\times 10^{-4}$) and $p$ ($1.00\times 10^{-5}$), proposing $1.00\times 10^{-3} / 1.00\times 10^{-4}$ for Attempt 4. Masking physical limit cycles by relaxing tolerances violates QA Standard rev 3 §3.

#### C. Authorized Production Parameters & Time-Control Specification
* **Governing Reference Dictionary:** `Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt` (fixes `maxDeltaT 0.01;`).
* **Largest Allowable Write Interval ($\ge 25\text{ samples/period}$):**
  * Exact analytical ($T = 1.1547\text{ s}$): $1.1547\text{ s} / 25 = \mathbf{0.0462\text{ s}}$ (to four decimals).
  * Nominal observed ($T = 1.1500\text{ s}$): $1.1500\text{ s} / 25 = \mathbf{0.0460\text{ s}}$ (to four decimals).
  * **Authorized Value:** $\mathbf{0.0460\text{ s}}$ (guarantees $\ge 25.1$ samples/period).
* **Shortest Allowable End Time ($\ge 20\text{ cycles}$ past $t_{\text{startup}} = 8.00\text{ s}$):**
  * 20 puffing cycles duration: $20 \times 1.1547\text{ s} = 23.09\text{ s}$ ($20 \times 1.1500\text{ s} = 23.00\text{ s}$).
  * Analytical shortest end time: $t_{\text{end}} = 8.00\text{ s} + 23.09\text{ s} = \mathbf{31.09\text{ s}}$ (to two decimals).
  * Nominal shortest end time: $t_{\text{end}} = 8.00\text{ s} + 23.00\text{ s} = \mathbf{31.00\text{ s}}$ (to two decimals).
  * (Reference baseline duration is $60.00\text{ s}$; three-grid study duration is $40.00\text{ s}$).
* **Delivered vs. Authorized `controlDict` Differences:**
  * `startFrom`: `startTime` $\rightarrow$ `latestTime`
  * `endTime`: `2000` (iterations) $\rightarrow$ `31.09` s (physical time)
  * `deltaT`: `0.01` s (fixed) $\rightarrow$ `0.001` s (initial adaptive seed)
  * `adjustTimeStep`: `no` $\rightarrow$ `yes`
  * `maxCo`: *(absent)* $\rightarrow$ `0.9` [-]
  * `maxDeltaT`: *(absent)* $\rightarrow$ `0.01` s
  * `writeControl`: `timeStep` $\rightarrow$ `adjustableRunTime`
  * `writeInterval`: `100` (iterations) $\rightarrow$ `0.0460` s
  * `writePrecision`: `6` $\rightarrow$ `8`
* **Mesh & Verification Scope:**
  * Fine production mesh: $11,214,862\text{ cells}$, background $dx = 0.50\text{ m}$, geometry `OAS-WUI-01_revC`.
  * *Covered:* Fluid LES plume resolution ($D^*/dx = 7.52 \in [5.00, 10.00]$, Pope resolved TKE $= 84\% \ge 80\%$, checkMesh OK).
  * *NOT Covered:* Through-wall CHT solid leaves, discrete tie refinement ($4\times$), revD geometry ($610.00\text{ mm}$ parapet), and GCI (prohibited for LES).
* **Carried Forward Setup Elements:**
  * Mesh topology on revC; $n$-heptane surrogate chemistry ($\Delta H_c = 44.63\text{ MJ/kg}$); fvDOM radiation (32 rays).
  * Atmospheric boundary layer inlet: `atmBoundaryLayerInletVelocity`, $U_{\text{ref}} = 8.00\text{ m/s}$ (also $5.00\text{ m/s}, 12.00\text{ m/s}$), $Z_{\text{ref}} = 6.10\text{ m}$ ($20\text{ ft}$), $z_0 = 0.03\text{ m}$, $d = 0.00\text{ m}$, $\text{flowDir} = (\cos 240^\circ, \sin 240^\circ, 0.00)$ and $(\cos 270^\circ, \sin 270^\circ, 0.00)$, with matching `atmBoundaryLayerInletK` and `atmBoundaryLayerInletEpsilon` profiles.

#### D. Cost, Runtime Projections & Resource Accounting
* **Governing Linear Scaling Rate:**
  $$\text{Unit Rate} = \frac{345.00\text{ min}}{40.00\text{ s}} = 8.625\text{ min of solver wall clock per simulated second (64 cores)}$$
* **Solver Wall-Clock Projections (Hours and Minutes):**
  * *At Authorized Shortest End Time ($31.09\text{ s}$):*
    * **Single Case:** $31.09\text{ s} \times 8.625\text{ min/s} = 268.15\text{ min} = \mathbf{4\text{h } 28\text{m}}$ ($286.0\text{ CPU-hours}$).
    * **Full Matrix (6 cases):** $6 \times 268.15\text{ min} = 1608.91\text{ min} = \mathbf{26\text{h } 49\text{m}}$ ($1,716.2\text{ CPU-hours}$).
  * *At Nominal Shortest End Time ($31.00\text{ s}$):* Single Case = $\mathbf{4\text{h } 27\text{m}}$ ($267.38\text{ min}$); Full Matrix = $\mathbf{26\text{h } 44\text{m}}$ ($1604.25\text{ min}$).
  * *At Analysis-Only Window ($23.09\text{ s}$):* Single Case = $\mathbf{3\text{h } 19\text{m}}$ ($199.15\text{ min}$); Full Matrix = $\mathbf{19\text{h } 55\text{m}}$ ($1194.91\text{ min}$).
  * *At Verification Study Duration ($40.00\text{ s}$):* Single Case = $\mathbf{5\text{h } 45\text{m}}$ ($345.00\text{ min}$); Full Matrix = $\mathbf{34\text{h } 30\text{m}}$ ($2070.00\text{ min}$).
  * *At Reference Dictionary Duration ($60.00\text{ s}$):* Single Case = $\mathbf{8\text{h } 38\text{m}}$ ($517.50\text{ min}$); Full Matrix = $\mathbf{51\text{h } 45\text{m}}$ ($3105.00\text{ min}$).
* **Can the Projection Basis Be Met Across Every Condition?**
  * **CANNOT BE MET STRICTLY.** Condition 1 is violated because production deliverables require solid-phase CHT regions and $4\times$ tie refinement, which expand cell count and multi-region coupling iterations per time step. In addition, AWS cloud-burst nodes introduce interconnect latency and memory bandwidth throttling compared to local cluster nodes.
* **Courant Margin & Time-Step Implications:**
  * Fine grid benchmark metrics: Mean $Co = 0.47 [-]$, Max $Co = 0.90 [-]$ (against ceiling $maxCo = 0.90 [-]$), average $\Delta t = 2.20\times 10^{-3}\text{ s}$ ($0.0022\text{ s}$).
  * There is **ZERO Courant margin** ($0.90$ vs. $0.90$). Under $12.00\text{ m/s}$ crosswinds or during flame-shedding peak acceleration, local velocities will rise by $30\%\text{--}50\%$, forcing adaptive $\Delta t$ down to $\sim 1.4\times 10^{-3}\text{ s}$. This will increase total iteration count and wall clock by $35\%\text{--}50\%$.
  * *Worth of the Figure:* The projection represents an **optimistic lower bound (best-case floor)**. For contractual commitments, a $20\%\text{--}30\%$ operational buffer must be applied ($\sim 5\text{h } 45\text{m}$ per single case, $\sim 34\text{h } 30\text{m}$ for the matrix).
* **Attempt 3 Resource Consumption vs. Authorized Case:**
  * Attempt 3 burned: $\mathbf{6\text{h } 41\text{m}}$ ($401.00\text{ min}$, $424.30\text{ user CPU-hours}$).
  * One authorized case ($31.09\text{ s}$): $\mathbf{4\text{h } 28\text{m}}$ ($268.15\text{ min}$, $286.0\text{ user CPU-hours}$).
  * Resource Delta: Attempt 3 burned $\mathbf{2\text{h } 13\text{m}}$ ($132.85\text{ min}$, $+138.3\text{ CPU-hours}$) **MORE** than an entire completed authorized transient case.
  * Ratio: Attempt 3 consumed $\mathbf{149.52\%}$ ($\sim 1.50\times$) of a full authorized transient production run while achieving $0.00\text{ s}$ of physical transient progress.
* **Downstream Usability of Attempt 3 Data:**
  * **$\mathbf{0.00\%\text{ (NONE)}}.$** Attempt 3 generated unphysical pseudo-steady RANS fields with artificially smeared eddy viscosity and distorted pressure-density distributions. Initializing LES from these fields induces violent acoustic shocks and Courant instability that take longer to wash out than initializing from a clean cold potential flow ($U = U_{\text{inlet}}, T = 300.00\text{ K}$). Attempt 3 is completely purged from the production pipeline.

#### E. Reviewer Sign-Off & Stamp Boundary Language
* **Reviewing Engineer:** Marguerite Falk, PE (AZ PE #42798, Technical Director)
* **Originating Engineer:** Gordon Selby, PE (AZ PE #48213, Principal Engineer)
* **Date:** 10/10/2025
* **Verbatim Stamp Boundary Language (prominently framed on final page):**
  > `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`
* **Scope Demarcation:** The PE stamp certifies the numerical CFD aerothermal modeling, gas temperatures, velocities, and incident radiant heat fluxes to the exterior wall face. It explicitly excludes certification of structural fire resistance ratings, load-bearing capacity, spalling, or ASTM E119 / UL 263 hourly endurance ratings.

---

### 4. Verification Audits Passed

1. **Packaging & Cleanliness Audit:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` is verified as a valid, non-empty regular file ($59,013\text{ bytes}$). Zero scratch files, scripts, or intermediate renders reside in deliverable or project folders (all isolated in `/tmp/agent_work/`).
2. **Visual & Layout Inspection:** Rendered via LibreOffice to PDF and visually inspected using `inspect_pdf` across title blocks, executive callouts, tables, and the unified sign-off / stamp boundary block on Page 13.
3. **Atomic Criteria Cross-Check:** Programmatic audit script (`/tmp/agent_work/audit_all.py`) verified 100% compliance across all 31 critical engineering parameters, units, formulas, OpenFOAM syntax blocks, and verbatim contractual boundaries.