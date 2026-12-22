
import os
import csv
import cv2
from pathlib import Path

from ultralytics import YOLO

import sys

from ai import ai_make_predtioction
from mapping import load_ai_labels

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

AI_FOLDER:Path =Path("Ai_Models")
INPUT_FOLDER:Path =Path("input")

if __name__ == "__main__":
    dic:dict[str,list[dict[str,str]]] =  load_ai_labels()
    for labels in dic.values():
        if labels == None:
            continue

        for entry in labels:
            model_name = entry["model"]
            confidence = entry["k_amount"]
            max_labels = entry["max_labels"]

            model_path = AI_FOLDER / model_name
            ai_make_predtioction(model_path,confidence,max_labels)
