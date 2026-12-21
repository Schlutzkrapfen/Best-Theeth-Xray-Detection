
import os
from pathlib import Path

from ultralytics import YOLO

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

def find_Model(answer: str):
    pass
    #path = AI_FOLDER / answer

    #yolo_models_found: list[Path] = list(folder.rglob("*.pt"))

    #if len(yolo_models_found) <= 0:
    #    raise ValueError("No YOLO file found in folder")

    #if len(yolo_models_found) == 1:
    #    return YOLO(yolo_models_found[0])
