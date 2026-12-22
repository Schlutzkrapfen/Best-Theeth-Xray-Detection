
import os
from pathlib import Path


import sys


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from ai import ai_make_predtioction
from mapping import load_ai_labels

AI_FOLDER:Path =Path("Ai_Models")
INPUT_FOLDER:Path =Path("input")

if __name__ == "__main__":
    dic:dict[str,list[dict[str,str]]] =  load_ai_labels()
    for filename in os.listdir(INPUT_FOLDER):
        if filename.lower().endswith((".png", ".jpg", ".jpeg")):
            image_path = Path(os.path.join(INPUT_FOLDER, filename))

            for labels in dic.values():
                if labels == None:
                    continue

                for entry in labels:

                    model_name = entry["model"]
                    confidence = entry["k_amount"]
                    max_labels = entry["max_labels"]

                    model_path = AI_FOLDER / model_name
                    print(ai_make_predtioction(model_path,image_path,float(confidence),int(max_labels)))
