
from pathlib import Path

import cv2
from ultralytics import YOLO

from json_maker import inner_json
from mapping import  load_label_mapping
from task_item import InnerAnnotation


def ai_make_predtioction(ai_path: Path, image_path:Path,  confidence:float=0.3,max_labels:int=10000000000,) -> list[InnerAnnotation]:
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
    mapping = load_label_mapping()
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Failed to read image: {image_path}")

    img_h, img_w = img.shape[:2]

    results = model.predict(source=image_path, conf=confidence, iou=0.5)

    boxes = results[0].boxes
    if not boxes or len(boxes) == 0:
        raise ValueError(f"No boxes found in image: {image_path}")
    max_labels = (min(max_labels, len(boxes))+1)
    sorted_idx = (-boxes.conf).argsort()
    top_k_boxes = boxes[sorted_idx][:max_labels]
    results[0].boxes = top_k_boxes

    results[0].save(filename="input/output.jpg")
    result_item: list[InnerAnnotation] = []
    for i in range(len(top_k_boxes)):
        box = top_k_boxes[i]
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        conf = float(box.conf[0])
        x = x1 / img_w * 100
        y = y1 / img_h * 100
        width = (x2 - x1) / img_w * 100
        height = (y2 - y1) / img_h * 100
        label_name = model.names[int(box.cls[0])]
        name, label_cotegory = convert_label_with_mapping(mapping,label_name)
        if name == "":
            print(f"info: {label_name} is not used")
            continue
        #TODO: find a better way to make the id
        result_item.append(inner_json(label=name, x=x, y=y, w=width, h=height, sub_index=  i, prozent=str(f"{conf*100}%"),
            label_catorgie=label_cotegory, option="", thoot_id="0000", rle=None))
    if len(result_item) == 0:
        raise ValueError("resultItem is null")

    return result_item

def convert_label_with_mapping(mapping:dict[str,list[dict[str,str]]],name:str)-> tuple[str,str]:

    for labels in mapping.values():
        if labels == None:
            continue
        for entry in labels:
            if name == entry["label"]:
                code = entry["code"]
                category = entry["label_category"]
                return code,category
    return "",""
