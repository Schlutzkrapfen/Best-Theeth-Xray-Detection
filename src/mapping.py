
import csv
import os
from pathlib import Path


LABEL_MAPPING_CSV:Path =  Path("label_mapping.csv")
OPTION_MAPPING_CSV:Path =Path("options.csv")


def load_ai_labels()-> dict[str,list[dict[str,str]]]:
    """Loads the Diagnocat label mapping from a TSV file.


        Returns:
            dict[str, list[dict[str, str]]]: Mapping from label name to a
            list of dicts with "code", "label_category", and "option" keys.
        """
    csv_path = OPTION_MAPPING_CSV
    mapping: dict[str, list[dict[str, str]]] = {}
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            model = (row.get("model_name") or "").strip()

            mapping.setdefault(model, []).append({
                "model": model,
                "k_amount": (row.get("k_amount") or "").strip(),
                "max_labels": (row.get("max_labels") or "").strip(),
            })
    return mapping

def load_label_mapping()-> dict[str,list[dict[str,str]]]:
    """Loads the  label mapping from a TSV file.


        Returns:
            dict[str, list[dict[str, str]]]: Mapping from label name to a
            list of dicts with "code", "label_category", and "option" keys.
        """
    csv_path = LABEL_MAPPING_CSV
    mapping: dict[str, list[dict[str, str]]] = {}
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            model = (row.get("label") or "").strip()

            mapping.setdefault(model, []).append({
                "label": model,
                "code": (row.get("code") or "").strip(),
                "label_category": (row.get("label_category") or "").strip(),
                "option": (row.get("option") or "").strip(),
            })
    return mapping
