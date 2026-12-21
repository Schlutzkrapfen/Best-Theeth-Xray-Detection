
import os
import csv
from pathlib import Path

from ultralytics import YOLO

AI_FOLDER:Path =Path("Ai_Models")
def make_folder_structer(output_folder: Path, delete_files: bool = True):
    """Create the output folder structure for results.

    Creates the given output folder (if it doesn't already exist) along
    with two subfolders inside it: "labels" and "images".

    Args:
        output_folder (str): Path to the base output folder.
        """
    labels_path: str = os.path.join(output_folder, "labels")
    if delete_files and os.path.isfile(os.path.join(output_folder, "classes.txt")):
        for images_file in os.listdir(labels_path):
            os.remove(os.path.join(labels_path, images_file))
        os.remove(os.path.join(output_folder, "classes.txt"))
    os.makedirs(output_folder, exist_ok=True)
    os.makedirs(labels_path, exist_ok=True)
    os.makedirs(os.path.join(output_folder, "images"), exist_ok=True)
def load_label_mapping()-> dict[str,list[dict[str,str]]]:
    """Loads the Diagnocat label mapping from a TSV file.


        Returns:
            dict[str, list[dict[str, str]]]: Mapping from label name to a
            list of dicts with "code", "label_category", and "option" keys.
        """
    csv_path = Path("options.csv")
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



if __name__ == "__main__":
    dic:dict[str,list[dict[str,str]]] =  load_label_mapping()
    for labels in dic.values():
        if labels == None:
            continue

        for entry in labels:
            model_name = entry["model"]
            model_path = AI_FOLDER / model_name
            print(model_name)
    #yolo_models_found: list[Path] = list(folder.rglob("*.pt"))

    #if len(yolo_models_found) <= 0:
    #    raise ValueError("No YOLO file found in folder")

    #if len(yolo_models_found) == 1:
    #    return YOLO(yolo_models_found[0])
