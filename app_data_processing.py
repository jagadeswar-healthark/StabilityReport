# ==============================================================================
# DATA PROCESSING MODULE
# ==============================================================================
# Source: Final_App_Stablility.py (Lines 270-451)
# This module contains functions for processing and transforming extracted data.
# ==============================================================================

import re
import logging
from collections import defaultdict
from typing import Any, Dict, List, Optional

def clean_elisa(val: str) -> str:
    """Remove confidence-interval parenthesis left by the model."""
    if val == "-" or "(" not in val:
        return val
    return re.sub(r"\s*\(\d+\)$", "", val).strip()

def normalize_test_keys_and_fill_missing(blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    all_tests = set()
    for block in blocks:
        for tp_obj in block["Time Points (months)"]:
            all_tests.update(tp_obj.keys())
    all_tests.discard("time")

    KEY_MAP = {
        "Concentration - Solo-VPE": "A280",
        "A280": "A280",
        "Osmo": "Osmo",
        "pH": "pH",
        "SEC %Main": "SEC %Main",
        "SE-UPLC Main Peak": "SEC %Main",
        "SEC HMW": "SEC %HMW",
        "SE-UPLC HMW": "SEC %HMW",
        "SEC LMW": "SEC %LMW",
        "SE-UPLC LMW": "SEC %LMW",
        "SEC %HMW": "SEC %HMW",
        "SEC %LMW": "SEC %LMW",
        "ICE Main pI": "ICE Main pI",
        "ICE %Main": "ICE %Main",
        "ICE %Acidic": "ICE %Acidic",
        "ICE %Basic": "ICE %Basic",
        "CGE (Reduced) %Purity": "CGE (Reduced) %Purity",
        "CGE (Non-Reduced) %Main": "CGE (Non-Reduced) %Main",
        "ELISA % Relative Potency": "ELISA % Relative Potency",
        "Bioburden_TAMC": "Bioburden_TAMC",
        "Bioburden_TYMC": "Bioburden_TYMC",
        "Endotoxin": "Endotoxin",
        "MAM": "MAM",
        "Polysorbate 80": "Polysorbate 80",
        "PS80": "Polysorbate 80",
        "Appearance: Color": "Appearance: Color",
        "Appearance: Clarity": "Appearance: Clarity",
        "Appearance: Visible Particulates": "Appearance: Visible Particulates",
    }

    normalized_tests = sorted({KEY_MAP.get(k, k) for k in all_tests})

    ORDER = {
        "T = 0": 0,
        "T = 1 Month": 1,
        "T = 3 Month": 3,
        "T = 6 Month": 6,
        "T = 9 Month": 9,
        "T = 12 Month": 12,
        "T = 3 Freeze/Thaw Cycles": 99
    }

    for block in blocks:
        for tp_obj in block["Time Points (months)"]:
            normalized_row = {"time": tp_obj["time"]}
            for test in normalized_tests:
                raw_key = next((k for k in tp_obj if KEY_MAP.get(k, k) == test), None)
                value = tp_obj.get(raw_key, "-") if raw_key else "-"
                normalized_row[test] = value
            tp_obj.clear()
            tp_obj.update(normalized_row)
        block["Time Points (months)"].sort(key=lambda x: ORDER.get(x["time"], 999))

    return blocks

def run_transformation(raw_data: List[Dict[str, Any]], lot_num: str) -> List[Dict[str, Any]]:
    merged: Dict[str, Dict] = {}
    last_canonical: Optional[str] = None

    KEY_MAP = {
        "SE-UPLC Main Peak": "SEC %Main",
        "SE-UPLC HMW": "SEC %HMW",
        "SE-UPLC LMW": "SEC %LMW",
        "Concentration - Solo-VPE": "A280",
    }

    def canonical(raw: Optional[str]) -> str:
        if not raw:
            return ""
        c = str(raw).strip()
        c = c.replace('\n', ' ').replace('\r', ' ')
        c = re.sub(r"\s*\([^)]*\)", "", c)        # Remove (Long-Term)
        c = re.sub(r'\s*±\s*', ' ± ', c)
        c = re.sub(r'\s*/\s*', ' / ', c)
        c = re.sub(r'\s+', ' ', c)
        return c.strip()

    def should_treat_as_continuation(raw_cond: str, normalized: str) -> bool:
        if not raw_cond:
            return True
        if "n/a - condition missing" in raw_cond.lower():
            return True
        if last_canonical is not None and normalized == last_canonical:
            return True
        return False

    for rec in raw_data:
        raw_cond = rec.get("Storage_Condition", "")
        page_num = rec.get("page", "X")
        table_id = rec.get("Table_ID", f"Table_{page_num}")
        cond = canonical(raw_cond)

        # === MAIN LOGIC: Is this a continuation? ===
        is_continuation = should_treat_as_continuation(raw_cond, cond)

        if is_continuation:
            if last_canonical is not None:
                cond = last_canonical
                logging.info(f"Page {page_num} → continuation → merged into: {cond}")
            else:
                logging.info(f"Page {page_num} → orphan continuation → skipped")
                continue
        else:
            # New real condition
            if cond:  # Only update if not empty
                last_canonical = cond
            logging.info(f"Page {page_num} → NEW condition: {cond}")

        if not cond:
            logging.info(f"Page {page_num} → no valid condition → skipped")
            continue

        # === Merge into correct table ===
        if cond not in merged:
            is_long = any(k in cond.lower() for k in ["long-term", "-70", "-80"])
            status = "Ongoing (total of 12 months)" if is_long else "Completed (total of 6 months)"
            merged[cond] = {
                "Title": f"Results for Stability Study on Batch {lot_num}, Storage at {cond}",
                "Storage Condition": cond,
                "Testing_Status": status,
                "Time_Points": set(),
                "Data": defaultdict(dict)
            }

        # Add time points and data
        for tp in rec.get("Time_Points", []):
            merged[cond]["Time_Points"].add(tp)

        for test, tp_dict in rec.get("Data", {}).items():
            normalized_test = KEY_MAP.get(test, test)
            for tp, val in tp_dict.items():
                val_clean = str(val).strip() if val else ""
                if val_clean and val_clean not in ["-", "N/A", "TBD", ""]:
                    merged[cond]["Data"][normalized_test][tp] = val_clean

        logging.info(f"Merged {table_id} → {cond}")

    # === Build final output ===
    final = []
    for cond, m in merged.items():
        time_objs = []
        for tp in m["Time_Points"]:
            row = {"time": tp}
            for test, tp_dict in m["Data"].items():
                raw = tp_dict.get(tp, "-")
                val = clean_elisa(raw) if test == "ELISA % Relative Potency" else raw
                row[test] = val if val != "" else "-"
            time_objs.append(row)

        time_objs = [t for t in time_objs if t["time"] != "N/A"]
        if not time_objs:
            continue

        final.append({
            "Title": m["Title"],
            "Storage Condition": m["Storage Condition"],
            "Testing Status": m["Testing_Status"],
            "Time Points (months)": time_objs
        })

    final = normalize_test_keys_and_fill_missing(final)
    return final
