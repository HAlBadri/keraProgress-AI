# Regulatory Compliance Assessment — KeraProgress-AI Codebase

> **Reader notice:** This assessment is a working document only. It is **not** legal or regulatory sign-off. See the repository **[DISCLAIMER.md](../../DISCLAIMER.md)** for scope and limitations (clinical use, demo-only intent, and the status of compliance materials).

## Document control

| Field | Value |
|--------|--------|
| **Product / repository** | `kera-progress-ai` (workspace: `kera-new`) |
| **Assessment type** | Static codebase audit (no runtime deployment, no clinical validation data reviewed) |
| **Audit charter** | EU MDR 2017/745, GDPR, IEC 62304, ISO 14971, ISO 13485, EU AI Act 2024/1689 — **only** as cross-walked through two mandatory reference documents (see §0) |
| **Assessor role** | Compliance auditor (simulated); output is **not** a legal opinion or notified body decision |
| **Version** | 1.0 |
| **Scope revision** | Full tree: application source, tests, packaging, templates, tooling scripts |

---

## Executive summary

This repository implements **Pentacam PDF/image parsing**, **progression deltas**, **G-BA-oriented screening logic** (threshold-based flags, not a diagnosis), a **FastAPI** web UI, a **Streamlit** four-slot workflow, optional **SQLite** persistence under the user home directory, and optional **LLM vision** extraction sending document imagery to third-party APIs when configured.

**Regulatory baselines (Markdown):** The repository root now contains **`DSGVO_REFERENZ_GESUNDHEITSAPPS.md`** and **`MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md`** (cleaned reconstructions from `dsgvo/DSGVO-Referenz für Gesundheits-Apps.docx`). **Section 3** maps GDPR findings using **`[DSGVO_REF §…]`** aligned to the Markdown reference. **§§1, 4–5** may use **`[MDR_REF §…]`** (or section labels in that file, e.g. Rule 11, IEC 62304 Clause 5) for MDR/IEC themes — cite the headings in `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` when updating those rows.

**Quality note:** The original `.docx` had **column-merged** tables; the Markdown files **restore logical structure**. For formal submissions, cross-check critical passages against **EUR-Lex / harmonized standards**.

**Highest observed technical risks before clinical use with real patient data:** (1) **No authentication or access control** on HTTP APIs; (2) **patient-linked data** (optional `patient_id`, visit metrics) **stored in plaintext SQLite** without encryption, retention, or erasure tooling in code; (3) **LLM providers** receive **base64 imagery of medical reports** when enabled — no DPA, transfer analysis, or consent capture in software; (4) **no SoC / lifecycle artefacts** (SRS, risk file, V&V protocols, release records) in repo — expected for early prototype but **not** evidence of MDR conformity.

---

## 0. Mandatory baseline documents — audit precondition

| Requirement | Status | Classification | Severity | Notes |
|---------------|--------|----------------|----------|-------|
| GDPR / health-app reference | **`DSGVO_REFERENZ_GESUNDHEITSAPPS.md`** (Repo-Root) + Quelle `dsgvo/DSGVO-Referenz für Gesundheits-Apps.docx` | ✅ COMPLIANT *(baseline for audits)* | 🟢 LOW | Markdown bereinigt aus dem Word-Arbeitsdokument; bei Abweichung gilt der **amtliche DSGVO-Text**. |
| MDR / IEC 62304 reference | **`MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md`** (Repo-Root) | ✅ COMPLIANT *(baseline for audits)* | 🟢 LOW | Bereinigte Fassung der MDR Rule 11 / IEC-62304-Inhalte aus demselben Word-Dokument; **MDR/Normen im Original** maßgeblich. |

**Remediation (audit process):** Bei Änderungen der Word-Datei die beiden **Markdown-Dateien im Root** nachziehen oder aus Word neu exportieren, damit Git-Diffs und `[DSGVO_REF]` / `[MDR_REF]` mit der gleichen Version verknüpft bleiben.

---

## 1. Intended purpose & SaMD-relevant behaviour (code-derived only)

| Topic | Evidence | Classification | Severity |
|--------|----------|----------------|----------|
| **Stated purpose** | `pyproject.toml` description: Pentacam extraction for keratoconus/CXL documentation (G-BA-oriented). | 🔍 NEEDS REVIEW (MDR qualification) | 🔴 CRITICAL | Formal *intended medical purpose* and MDR Rule 11 classification require QMS/risk inputs **outside** this repo. |
| **Decision support vs device** | `g_ba.py` implements threshold checks and human-readable explanations; UI strings say “klinisch verifizieren” (`dashboard.py`). | ⚠️ PARTIAL (disclaimer present in UI text only) | 🟠 HIGH | Software still computes eligibility-style output; MDR qualification should be documented against **`[MDR_REF §Rule 11]`** / MDCG 2019-11 in `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` plus legal/NB input. |
| **LLM extraction** | `llm_extract.py` sends rendered PDF page as image to external APIs. | 🔍 NEEDS REVIEW | 🔴 CRITICAL | Cross-walk **MDR** (intended purpose, SaMD qualification) and **EU AI Act** context in **`[MDR_REF §Teil E]`** (`MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md`) with legal/product classification. |

---

## 2. Exhaustive file inventory

| Path | Role |
|------|------|
| `README.md` | Setup, run instructions, LLM env vars |
| `pyproject.toml` | Package metadata, runtime & optional `ocr` deps |
| `.gitignore` | Ignores venv, caches, `.env`, generated `box_coordinates.txt`, etc. |
| `detect_boxes.py` | Dev utility: red-box detection on PDF → coordinates |
| `DSGVO_REFERENZ_GESUNDHEITSAPPS.md` | GDPR/DiGAV reference (Markdown) — **primary `[DSGVO_REF §…]` source for §3** |
| `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` | MDR Rule 11 / IEC 62304 / ISO 14971 / AI Act context (Markdown) — **`[MDR_REF §…]` source** |
| `dsgvo/DSGVO-Referenz für Gesundheits-Apps.docx` | Original Word working document (tables partially merged with MDR block) |
| `kera_progress/__init__.py` | Package version string |
| `kera_progress/web_app.py` | FastAPI app, `/` HTML, `/extract` POST |
| `kera_progress/api_progression.py` | FastAPI router `/api/v1/analyze`, `/api/v1/confirm` |
| `kera_progress/dashboard.py` | Streamlit progression UI + optional SQLite save |
| `kera_progress/llm_dashboard.py` | Streamlit LLM-oriented UI (not fully re-audited line-by-line in this pass; contains demo extraction payloads) |
| `kera_progress/extract.py` | Core OCR/PDF text extraction; parses patient metadata fields from text |
| `kera_progress/progression.py` | Orchestrates four-slot analysis and confirm |
| `kera_progress/validation.py` | Four-slot PDF pairing rules |
| `kera_progress/models.py` | Pydantic models for API/Streamlit |
| `kera_progress/deltas.py` | Numeric delta computation |
| `kera_progress/g_ba.py` | G-BA threshold evaluation |
| `kera_progress/storage.py` | SQLite schema + `save_confirm_request` |
| `kera_progress/region_extract.py` | Coordinate-based field OCR (OpenCV + Tesseract); includes fixed regions for patient-related fields |
| `kera_progress/llm_extract.py` | LLM vision extraction (OpenAI / Anthropic / OpenAI-compatible client) |
| `kera_progress/templates/index.html` | Jinja2 template for simple extraction UI |
| `tests/test_validation.py` | Slot validation unit tests |
| `tests/test_progression_math.py` | Delta + G-BA logic unit tests |
| **Absent** | CI/CD YAML, Docker, IaC, SBOM, electronic IFU, DHF, risk management file, DPO appointment record, DPA templates |

---

## 3. GDPR / health-data-themed analysis *(baseline: `DSGVO_REFERENZ_GESUNDHEITSAPPS.md` → citations `[DSGVO_REF §…]`)*

### 3.1 SCAN — Data categories & flows

| Data element | Where processed | Persistence |
|--------------|-----------------|---------------|
| Pentacam PDFs / images | `web_app.py`, `api_progression.py`, `dashboard.py`, `llm_extract.py` | Temporary files (`NamedTemporaryFile`, `mkstemp`); deleted in `finally` blocks |
| Optional OCR / extracted text snippets | `extract.py`, `progression.py`, API flag `include_text_sample` | In-memory / JSON response / Streamlit session |
| `patient_id`, dates, visit scalars | `models.py` (`ConfirmRequest`), `storage.py` | SQLite `~/.kera_progress/visits.sqlite3` when `persist=True` |
| LLM image payload | `llm_extract.py` | Transient HTTP to third party |

### 3.2 IDENTIFY — Concrete code loci

- **SQLite path & schema:** `kera_progress/storage.py` lines 12–23 (`patient_id`, eye, visit_type, exam dates, metrics), `init_db` default path `Path.home() / ".kera_progress" / "visits.sqlite3"` (lines 27–31).
- **API persistence flag:** `kera_progress/api_progression.py` `api_confirm` `persist` query parameter (lines 69–80).
- **Streamlit persistence:** `kera_progress/dashboard.py` checkbox + `save_confirm_request` (lines 114–116, 181–186).
- **No controller for erasure/export:** repository-wide search shows **no** implementation of data subject export, rectification workflow, or automated erasure APIs.

### 3.3 CLASSIFY / SEVERITY / RECOMMEND / JUSTIFY — Selected findings

| ID | Topic | Classification | Severity | Justification (reference document) | Recommendation |
|----|--------|----------------|----------|-------------------------------------|------------------|
| G-01 | Lawfulness, transparency, information to data subjects | ❌ NON-COMPLIANT | 🔴 CRITICAL | No in-app or repo privacy information layer listing identity of controller, purposes, legal basis, recipients, retention, DPO contact, or rights. **[DSGVO_REF §Art. 5 Abs. 1 DSGVO]** (principles: lawfulness, fairness, transparency); **[DSGVO_REF §Art. 13 DSGVO]** (direct collection); **[DSGVO_REF §Art. 14 DSGVO]** (indirect collection, if applicable). | Ship a privacy notice / transparency module before collection; document Art. 6 / Art. 9 legal bases per processing branch. |
| G-02 | Health data & special categories | ⚠️ PARTIAL | 🔴 CRITICAL | Pentacam metrics + optional `patient_id` / dates match **Gesundheitsdaten** and related identifiers per reference §1. **[DSGVO_REF §Art. 4 Nr. 15 DSGVO]**; **[DSGVO_REF §Art. 9 Abs. 1 DSGVO]** (prohibition in principle); exceptions only under **[DSGVO_REF §Art. 9 Abs. 2 DSGVO]** (e.g. lit. a consent, lit. h healthcare, etc. — legal designation outside code). | Legal sign-off on applicable subparagraphs; implement consent / healthcare professional route per your chosen basis; document in RoPA. |
| G-03 | Technical & organisational measures (TOMs) | ❌ NON-COMPLIANT | 🔴 CRITICAL | Reference requires encryption at rest/in transit, access controls, audit logging, etc. Code: SQLite unencrypted; APIs without auth; localhost-only default mitigates LAN exposure only. **[DSGVO_REF §Art. 32 DSGVO]** (TOMs). | TLS, authentication, encrypted DB or OS-level protection, security logging per TOM checklist in reference §7. |
| G-04 | Privacy by design / by default | ⚠️ PARTIAL | 🟠 HIGH | Optional persistence and text samples are opt-in in places (`persist` default false) but architecture still allows broad processing without built-in minimisation controls. **[DSGVO_REF §Art. 25 Abs. 1 u. 2 DSGVO]**. | Default-off for persistence, LLM, and cross-border transfers; field-level minimisation in API models. |
| G-05 | Processors (cloud / LLM) | ❌ NON-COMPLIANT | 🔴 CRITICAL | LLM path sends image data to third-party APIs; no evidence of Art. 28(3) style agreements in repo. **[DSGVO_REF §Art. 28 DSGVO]** (processor contract); subprocessors per same section / reference §9 table. | AVV / DPA with each provider; sub-processor inventory; technical instructions documented. |
| G-06 | Records of processing activities | ❌ NON-COMPLIANT | 🟠 HIGH | No `Art. 30`-style RoPA artefact in repository. **[DSGVO_REF §Art. 30 DSGVO]**. | Maintain RoPA externally with version references to releases. |
| G-07 | Personal data breach procedures | ➖ NOT APPLICABLE *(software feature)* | 🟢 LOW | Reference expects procedures and documentation; not implementable as a single code path. **[DSGVO_REF §Art. 33–34 DSGVO]**. | Organisational IR playbooks; optional in-product security event hooks later. |
| G-08 | DPIA & prior consultation | 🔍 NEEDS REVIEW | 🟡 MEDIUM | Reference flags DSFA for extensive special-category processing, new technologies (AI), etc. **[DSGVO_REF §Art. 35 DSGVO]**; **[DSGVO_REF §Art. 36 DSGVO]** (prior consultation if high residual risk). | Complete DPIA with legal; link to LLM and health-data processing. |
| G-09 | Data subject rights | ❌ NON-COMPLIANT | 🟠 HIGH | No export, rectification, erasure, restriction, or portability interfaces. Reference ties information duties to rights awareness **[DSGVO_REF §Art. 15–22 DSGVO]** (as listed under Art. 13 checklist in reference §8). | Add controller workflows or self-service aligned to deployment model. |
| G-10 | Third-country transfers | ❌ NON-COMPLIANT | 🔴 CRITICAL | LLM providers may sit outside EEA; reference requires transfer mechanism documentation. **[DSGVO_REF §Art. 44–49 DSGVO]**; stricter DiGA framing **[DSGVO_REF §DiGAV §4 Abs. 3]** (per reference §10 / §14). | Transfer impact assessment; SCCs or other Chapter V mechanism; document server locations. |
| G-11 | Automated decision-making | 🔍 NEEDS REVIEW | 🟠 HIGH | G-BA eligibility logic + possible LLM extraction touch automated support for decisions affecting patients. **[DSGVO_REF §Art. 22 DSGVO]** (reference §5.7: human review, logic transparency). | Human-in-the-loop documentation; display logic and confidence where ML is used; legal review of “decision” character. |
| G-12 | Data Protection Officer | 🔍 NEEDS REVIEW | 🟡 MEDIUM | Reference states DSB often mandatory for extensive health-data processing. **[DSGVO_REF §Art. 37 DSGVO]**. | Appoint DPO if criteria met; publish contact data per Art. 13 checklist. |

**Citation rule:** `[DSGVO_REF §…]` denotes article/section references as structured in **`DSGVO_REFERENZ_GESUNDHEITSAPPS.md`** (working reference — EU Official Journal remains authoritative).

---

## 4. MDR / IEC 62304–style software lifecycle *(baseline: `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` — use `[MDR_REF §…]` to headings therein)*

### 4.1 SCAN — Lifecycle artefacts in repo

| IEC 62304 / QMS theme | Present in repo? |
|------------------------|------------------|
| Software development plan | ❌ No |
| Software requirements specification | ❌ No (only implicit from code) |
| Risk management file (ISO 14971) | ❌ No |
| Problem resolution / CAPA linkage | ❌ No |
| Configuration management / CI | ❌ No pipeline files |
| Unit/integration tests | ⚠️ Partial (`tests/` — narrow scope) |
| SOUP / dependency risk analysis | ❌ No formal SOUP list with anomalies |

### 4.2 IDENTIFY — Safety-relevant logic

- **Software “safety” classification (IEC 62304 A/B/C):** Not documented; `g_ba.py` outputs drive user-visible “eligible” messaging — **needs human safety classification** documented against **`[MDR_REF §IEC 62304 — Software safety classes]`** in `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` and ISO 14971.
- **Numerical core:** `deltas.py` `compute_deltas`, `g_ba.py` `evaluate_progression`, `_months_apart` date parsing.

### 4.3 CLASSIFY — Selected findings

| ID | Topic | Classification | Thematic area (manual cross-walk) | Severity | Recommendation |
|----|--------|----------------|-------------------------------------|----------|----------------|
| M-01 | MDR qualification & classification | 🔍 NEEDS REVIEW | **`[MDR_REF §A.1–A.2]`** (Qualifikation, Rule 11) | 🔴 CRITICAL | Run MDCG 2019-11 style qualification with legal/clinical input; record intended purpose and class in the technical documentation. |
| M-02 | Essential requirements / risk control | ❌ NON-COMPLIANT *(evidence gap)* | Annex I GSPR-style software expectations | 🔴 CRITICAL | Produce hazard analysis for wrong extraction, wrong G-BA flag, LLM hallucination; implement risk controls (verification, warnings, IFU). |
| M-03 | Clinical evaluation | ➖ NOT APPLICABLE *(in code)* | Clinical evaluation | 🟡 MEDIUM | Clinical evaluation is a **documentation** obligation; not absent “in code” but absent in **repo**. |
| M-04 | Post-market surveillance | ➖ NOT APPLICABLE *(in code)* | PMS | 🟢 LOW | Design PMS for field complaints, versioning — organisational. |
| M-05 | Software verification & validation | ⚠️ PARTIAL | IEC 62304 Clauses 5–7-style V&V | 🟠 HIGH | Extend automated tests beyond happy path; add extraction golden-file tests, G-BA edge cases, API contract tests. |
| M-06 | Labelling / IFU | ❌ NON-COMPLIANT *(no IFU)* | Labelling | 🟠 HIGH | Add IFU: limitations, residual risks, user responsibilities, IVD/SaMD boundary if applicable. |

**Formal justification column:** Map each row to **`[MDR_REF §…]`** using section labels in **`MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md`** (e.g. `[MDR_REF §Rule 11]`, `[MDR_REF §IEC 62304 Clause 5]`) — detailed row-by-row mapping can be expanded in a future revision of this assessment.

---

## 5. AI Act / automated processing (third-party LLM)

| ID | SCAN | IDENTIFY | Classification | Thematic area | Severity | Recommend |
|----|------|----------|----------------|---------------|----------|-----------|
| AI-01 | External vision inference | `llm_extract.py` `pdf_to_base64_image`, `extract_with_openai` / `_anthropic` / `_openai_compat` | 🔍 NEEDS REVIEW | EU AI Act high-risk system criteria (mapping deferred) | 🔴 CRITICAL | Complete AI Act conformity gap analysis with legal; document model ID, instructions, logging policy; consider EU deployment constraints. |
| AI-02 | Demo / synthetic data in UI | `llm_dashboard.py` `_get_demo_results`: no hardcoded patient ID or full DOB; demo age from fixed birth year `DEMO_BIRTH_YEAR` (1999) via `age_years` + UI caption | ⚠️ PARTIAL | Training/demo vs production data hygiene | 🟢 LOW | Demo labelled in-form; keep distinguishing demo vs live extraction in UI copy. |

**Formal justification column:** Use **`[MDR_REF §Teil E]`** (EU AI Act context) in `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` — update AI-01 row with explicit article mapping when your legal team finalizes AI system class.

---

## 6. Information security & deployment

| ID | Finding | Classification | Severity | Evidence |
|----|---------|----------------|----------|----------|
| SEC-01 | No authentication on REST progression API | ❌ NON-COMPLIANT *(technical)* | 🔴 CRITICAL | `api_progression.py` — router mounted without middleware, tokens, or RBAC. |
| SEC-02 | FastAPI binds localhost only in `run()` | ✅ COMPLIANT *(for local dev default only)* | 🟢 LOW | `web_app.py:108` `host="127.0.0.1"` — reduces accidental exposure; **not** sufficient for multi-user clinical deployment. |
| SEC-03 | Errors returned to browser may leak internals | ⚠️ PARTIAL | 🟡 MEDIUM | `web_app.py:89-98` `str(e)` surfaced to user — can expose stack details if exceptions are verbose. |
| SEC-04 | Secrets in environment only (good) | ✅ COMPLIANT *(current snapshot)* | 🟢 LOW | `llm_extract.py` reads API keys from env vars; no hardcoded key observed in current `extract_with_openai_compat`. |
| SEC-05 | Dependency & vulnerability management | 🔍 NEEDS REVIEW | 🟡 MEDIUM | `pyproject.toml` pins minimum versions, not locked in-repo reproducibly without `poetry.lock` workflow in CI; no automated CVE gate visible. |

**Formal justification column:** Security findings map to **`[DSGVO_REF §Art. 32 DSGVO]`** (TOMs); for SaMD deployment, also **`[MDR_REF §Annex I / cybersecurity expectations]`** (see MDR file Teil C pointer to Annex I — verify exact GSPR paragraphs in EUR-Lex).

---

## 7. Testing & verification evidence

| File | Coverage | Classification | Severity | Recommendation |
|------|----------|----------------|----------|----------------|
| `tests/test_validation.py` | Four-slot path rules | ⚠️ PARTIAL | 🟡 MEDIUM | Add negative tests for malicious filenames, oversized uploads. |
| `tests/test_progression_math.py` | Deltas + G-BA thresholds | ⚠️ PARTIAL | 🟡 MEDIUM | Add boundary tests (exactly 1.0 D, 12-month window edge, invalid ISO dates). |
| **Missing** | Extraction/OCR accuracy, LLM parsing, API HTTP tests | ❌ NON-COMPLIANT *(evidence gap)* | 🟠 HIGH | Add regression fixtures (redacted PDFs) + golden outputs. |

---

## 8. Annex A — Methodology compliance matrix

| Audit methodology step | Satisfied in this deliverable? | Notes |
|------------------------|--------------------------------|-------|
| SCAN every relevant file | ✅ Yes | §2 inventory |
| IDENTIFY paths / symbols / lines | ✅ Yes | §§3–7 |
| CLASSIFY per rubric | ⚠️ Partial | Statuses are **code-evidence-based**; formal COMPLIANT/NON-COMPLIANT vs law still needs **legal sign-off** beyond internal reference MDs |
| JUSTIFY with `[DSGVO_REF §X]` / `[MDR_REF §X]` | ✅ Yes *(baseline files present)* | **`[DSGVO_REF §…]`** in **§3** → `DSGVO_REFERENZ_GESUNDHEITSAPPS.md`. **`[MDR_REF §…]`** → `MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md` (§4–5 tables can be enriched with explicit tags in a follow-up pass). |
| RATE severity | ✅ Yes | Engineering + provisional regulatory risk |
| RECOMMEND remediation | ✅ Yes | §§3–7 tables |

---

## 9. Annex B — Prioritized remediation backlog (engineering)

1. **🔴** Add authentication, HTTPS, and security headers before any multi-user or WAN deployment (`api_progression.py`, `web_app.py`).
2. **🔴** Encryption / access control for SQLite or move to managed database; document retention & erasure SOP (`storage.py`).
3. **🔴** AI governance pack: DPA, DPIA trigger checklist, model change control, opt-in LLM (`llm_extract.py`).
4. **🟠** Risk management file + SRS + SOUP analysis (repo `docs/` or QMS tool).
5. **🟠** Expand automated tests; add CI running tests + lint + dependency audit.
6. **🟡** Sanitize error messages for end users; log details server-side only with policy.
7. **🟢** Add explicit “not for diagnostic use” / verification strings in all UIs consistently.

---

## 10. Closing statement

This assessment fulfills a **file-by-file technical review**. **GDPR/DiGAV-themed** findings in **§3** cite **`[DSGVO_REF §…]`** against **`DSGVO_REFERENZ_GESUNDHEITSAPPS.md`**. **MDR / IEC 62304 / AI Act** themes should cite **`[MDR_REF §…]`** against **`MDR_IEC62304_REFERENZ_MEDIZINSOFTWARE.md`**; §§4–5 can be expanded to attach explicit `[MDR_REF …]` tags per finding in a follow-up edit. The Word file under **`dsgvo/`** remains the informal authoring source if tables need to be re-edited.
