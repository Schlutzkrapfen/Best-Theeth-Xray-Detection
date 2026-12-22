
import os
from pathlib import Path


import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from ai import ai_make_predtioction
from mapping import load_ai_labels
from json_maker import dump_json, outer_json
from task_item import TaskItem

AI_FOLDER:Path =Path("Ai_Models")
INPUT_FOLDER:Path =Path("input")

if __name__ == "__main__":
    dic:dict[str,list[dict[str,str]]] =  load_ai_labels()
    task:list[TaskItem] = []
    for user_id, filename in  enumerate(os.listdir(INPUT_FOLDER)):

        if filename.lower().endswith((".png", ".jpg", ".jpeg")):
            image_path = Path(os.path.join(INPUT_FOLDER, filename))


            for labels in dic.values():
                if labels == None:
                    continue

                for label_id,entry in enumerate(labels):

                    model_name = entry["model"]
                    confidence = entry["k_amount"]
                    max_labels = entry["max_labels"]

                    model_path = AI_FOLDER / model_name
                    try:
                        inner_json = ai_make_predtioction(model_path,image_path,float(confidence),int(max_labels))
                    except ValueError as e:
                        print(e)
                        continue
                    task.append(outer_json(user_id,image_path,str(label_id+user_id),inner_json))


    dump_json(task)
