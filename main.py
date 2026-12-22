
import os
import csv
import cv2
from pathlib import Path

from ultralytics import YOLO

import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from json_maker import inner_json
from task_item import InnerAnnotation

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


def load_ai_labels()-> dict[str,list[dict[str,str]]]:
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

def load_label_mapping()-> dict[str,list[dict[str,str]]]:
    """Loads the  label mapping from a TSV file.


        Returns:
            dict[str, list[dict[str, str]]]: Mapping from label name to a
            list of dicts with "code", "label_category", and "option" keys.
        """
    csv_path = Path("options.csv")
    mapping: dict[str, list[dict[str, str]]] = {}
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            model = (row.get("code") or "").strip()

            mapping.setdefault(model, []).append({
                "code": model,
                "label_category": (row.get("label_category") or "").strip(),
                "option": (row.get("option") or "").strip(),
            })
    return mapping

if __name__ == "__main__":
    dic:dict[str,list[dict[str,str]]] =  load_ai_labels()
    for labels in dic.values():
        if labels == None:
            continue

        for entry in labels:
            model_name = entry["model"]
            model_path = AI_FOLDER / model_name



def ai_make_predtioction(ai_path: Path, image_path:Path, label_cotegory: str, name: str,cur_option:int,max_labels:int) -> list[InnerAnnotation]:
    """Runs YOLO on a task's image and builds annotations from the top detections.

        Args:
            ai_path: Path to the YOLO model weights.
            label_cotegory: Label category for the annotations.
            name: Annotation name/code.
            cur_option: is the int which option is there for making the id

        Returns:
            Up to 2 annotations for the highest-confidence class-0 detections,
            with coordinates as percentages of image size.

        Raises:
            ValueError: If the image can't be read, no boxes are detected,
                or no annotations could be built.
        """

    model = YOLO(ai_path)
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Failed to read image: {image_path}")

    img_h, img_w = img.shape[:2]

    results = model.predict(source=image_path, conf=0.008, iou=0.5)

    boxes = results[0].boxes
    if not boxes or len(boxes) == 0:
        raise ValueError(f"No boxes found in image: {image_path}")

    cap_class_id = 0
    mask = boxes.cls == cap_class_id
    cap_boxes = boxes[mask]
    sorted_idx = (-cap_boxes.conf).argsort()
    top_k_boxes = cap_boxes[sorted_idx][:max_labels]

    result_item: list[InnerAnnotation] = []
    for i in range(len(top_k_boxes)):
        box = top_k_boxes[i]
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        conf = float(box.conf[0])
        x = x1 / img_w * 100
        y = y1 / img_h * 100
        width = (x2 - x1) / img_w * 100
        height = (y2 - y1) / img_h * 100
        #TODO: find a better way to make the id
        result_item.append(inner_json(label=name, x=x, y=y, w=width, h=height, sub_index=(10000 *cur_option) +i, prozent=str(f"{conf*100}%"),
            label_catorgie=label_cotegory, option="", thoot_id="0000", rle=None))
    if len(result_item) == 0:
        raise ValueError("resultItem is null")

    return result_item
