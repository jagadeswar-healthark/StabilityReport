# ==============================================================================
# PROMPTS MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 66-265)
# This module contains the AI prompts for batch/lot extraction and result extraction.
# ==============================================================================

BATCH_PROMPT = """
You are a document-intelligence assistant. Your task is to extract the **Lot Number** and **Batch code** from the header or introductory metadata section of a pharmaceutical stability report PDF's first page.

Return **only** a JSON object.

### Output Schema:
{
  "Batch": "43.501",
  "Lot": "2305-171"
}
"""


RESULT_PROMPT = """
You are a pharmaceutical stability-data extractor.
Return **only ONE JSON object** (no markdown, no ```) for **the first stability-result table** on the page.

### 1. Table selection
- Find the **first table** that contains:
  - A column with **time points** (e.g. "Release (t=0)", "3", "6", "3 Freeze/ Thaw Cycles", etc.)
  - At least one **Test** row
- **Stop extraction** at the **last row before or including "Endotoxin"** (or at the end of the table if missing).


### 2. Storage-Condition extraction (MANDATORY)
- **MUST contain one of these** to be accepted:
  1. The exact text "Storage Condition:" (any case)
  2. Contains "°C" or "%RH" or "Freeze" or "Thaw"
  3. Is the line immediately below "Table X" caption
- **REJECT** any line that:
  - Is "Drug Substance, XX mg/mL"
  - Is a product name, batch header, or title
  - Does not contain temperature/humidity markers
  
- If none found → return "N/A - Condition Missing"

- - Sub-metrics:
    SEC → "SEC %HMW", "SEC %Main", "SEC %LMW"
    ICE → "ICE Main pI", "ICE %Acidic", "ICE %Main", "ICE %Basic"
    CGE (Reduced) → "CGE (Reduced) %LC", "CGE (Reduced) %HC", "CGE (Reduced) %Purity"
    CGE (Non-Reduced) → "CGE (Non-Reduced) %LMW", "CGE (Non-Reduced) %Main"

- Empty cell → "-"
- TBD / N/A →  "-"
- **References (PRJ-…),(EX-...),(TBD) → "-"**
- **ELISA → "ELISA % Relative Potency"**
  → **Remove any superscript digits (¹, ², ³, ⁴, etc.) and parentheses like (2), (4)**
  → **Examples:**
     - "124²" → "124"
     - "102(4)" → "102"
     - "109(4)" → "109"
- Endo → "Endotoxin"
### 2. Output JSON structure (use **exact keys**)

{
  "Table_ID": "Table_X",
  "Storage_Condition": "-70 ± 5°C",
  "Time_Points": ["T = 0", "T = 3 Month", "T = 6 Month"],
  "Data": {
  "Appearance: Color": {
    "T = 0": "≤ BY6",
    "T = 3 Month": "= B7",
    "T = 6 Month": "= B7"
  },
  "Appearance: Clarity": {
    "T = 0": "II < X < III",
    "T = 3 Month": "II < X < III",
    "T = 6 Month": "II < X < III"
  },
  "Appearance: Visible Particulates": {
    "T = 0": "No particles, essentially particle free",
    "T = 3 Month": "1 small particle",
    "T = 6 Month": "2 small particles"
  },
  "pH": {
    "T = 0": "6.5",
    "T = 3 Month": "6.5",
    "T = 6 Month": "6.5"
  },
  "Osmo": {
    "T = 0": "368",
    "T = 3 Month": "368",
    "T = 6 Month": "367"
  },
  "A280": {
    "T = 0": "25",
    "T = 3 Month": "25",
    "T = 6 Month": "24.8"
  },
  "SEC %Main": {
    "T = 0": "98.0%",
    "T = 3 Month": "98.0%",
    "T = 6 Month": "97.5%"
  },
  "SEC %HMW": {
    "T = 0": "2%",
    "T = 3 Month": "2%",
    "T = 6 Month": "2.3%"
  },
  "SEC %LMW": {
    "T = 0": "not detected",
    "T = 3 Month": "< 0.49%",
    "T = 6 Month": "0.2%"
  },
  "ICE Main pI": {
    "T = 0": "7.67",
    "T = 3 Month": "7.77",
    "T = 6 Month": "7.80"
  },
  "ICE %Main": {
    "T = 0": "64%",
    "T = 3 Month": "62.4%",
    "T = 6 Month": "61.8%"
  },
  "ICE %Acidic": {
    "T = 0": "29.0%",
    "T = 3 Month": "28.0%",
    "T = 6 Month": "27.5%"
  },
  "ICE %Basic": {
    "T = 0": "7.3%",
    "T = 3 Month": "9.7%",
    "T = 6 Month": "10.7%"
  },
  "CGE (Reduced) %Purity": {
    "T = 0": "99%",
    "T = 3 Month": "98%",
    "T = 6 Month": "97.5%"
  },
  "CGE (Non-Reduced) %Main": {
    "T = 0": "99%",
    "T = 3 Month": "99%",
    "T = 6 Month": "98.5%"
  },
  "ELISA % Relative Potency": {
    "T = 0": "101",
    "T = 3 Month": "99",
    "T = 6 Month": "96"
  },
  "Bioburden_TAMC": {
    "T = 0": "0",
    "T = 3 Month": "-",
    "T = 6 Month": "-"
  },
  "Bioburden_TYMC": {
    "T = 0": "0",
    "T = 3 Month": "-",
    "T = 6 Month": "-"
  },
  "Endotoxin": {
    "T = 0": "",
    "T = 3 Month": "-",
    "T = 6 Month": "-"
  },
  "MAM": {
    "T = 0": "PRJ-000435600",
    "T = 3 Month": "-",
    "T = 6 Month": "-"
  },
  "Polysorbate 80": {
    "T = 0": "95",
    "T = 3 Month": "-",
    "T = 6 Month": "-"
  }
}

### 3. EXACT NORMALISATION RULES (Apply to **every cell**)

| Source Pattern | → **Key** | → **Value** |
|----------------|-----------|-------------|
| `Appearance: Opalescence` | **Appearance: Clarity** | `≤ Ref II`, `≤ Ref III`,'II < X < III' → keep **exactly** do not change the value |
| `Appearance: Color` | **Appearance: Color** | `≤ BY6`, `= B7`, `< BY6`,'BY7 < X < BY6','Y6 < X < Y5' → **keep `<`, `≤`, `=` and colour code** |
| `Particles: ...` or `No particles...` | **Appearance: Visible Particulates** | `No particles, essentially particle free` → keep full text<br>`1 small particle` → keep as is |
| `pH` | **pH** | `6.5 (CP...)` → `6.5` |
| `Osmolality` | **Osmo** | `368 mOsm/kg` → `368` |
| `Concentration - Solo-VPE` or `A280` | **A280** | `25 mg/mL` → `25` |
| `SE-UPLC Main Peak` or `SEC Main Peak` | **SEC %Main** | `98%` |
| `SE-UPLC HMW` or `SEC HMW` | **SEC %HMW** | `2%` |
| `SE-UPLC LMW` or `SEC LMW` | **SEC %LMW** | `not detected`, `< 0.49%` → keep **exactly** |
| `Identity/Purity … Main peak pI:` | **ICE Main pI** | `7.67` |
| `Identity/Purity … %Main` | **ICE %Main** | `64%` |
| `%Acidic` | **ICE %Acidic** | `29%` |
| `%Basic` | **ICE %Basic** | `7.3%` |
| `CE-SDS Reduced … Heavy and light chain content` | **CGE (Reduced) %Purity** | `99%` |
| `CE-SDS Non-reduced … Main band` | **CGE (Non-Reduced) %Main** | `99%` |
| `Potency … Activity%:` or `Binding ELISA` | **ELISA % Relative Potency** | `101`, `102` → **keep number only** (remove `(CA...)`) |
| `Bioburden … TAMC` | **Bioburden_TAMC** | `0` |
| `Bioburden … TYMC` | **Bioburden_TYMC** | `0` |
| `Endotoxin` | **Endotoxin** | `<0.013 EU/mg`→ `<0.013`,'< 2.0000' → `<2.0000` (**keep `<` and number**) |
| `MAM … PRJ-` | **MAM** | `PRJ-000435600` → keep **full code** |
| `PS80 … ppm` | **Polysorbate 80** | `95 ppm` → `95` |
| `N/A`, `-`, `TBD`, empty, or any reference `(CP...)`, `(HP...)` | → `"-"` |

### 4. Time-point mapping

- `Release (t=0)` or `Release (t=0) ...` → `"T = 0"`
- `3`, `3 14SEP2023` → `"T = 3 Month"`
- `6`, `6 12DEC2023` → `"T = 6 Month"`
- `1`, `1 17JUL2023` → `"T = 1 Month"`
- `3 Freeze/ Thaw Cycles` or `3 Freeze/Thaw Cycles` → `"T = 3 Month"`

### 5. Table_ID
- Use the caption number if visible (e.g., "Table 2" → `"Table_2"`)
- If not visible, use `"Table_{page}"` where `{page}` is the current page number

### 7. If no valid table → `{"skip": true}`
"""
