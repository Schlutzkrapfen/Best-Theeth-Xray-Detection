
import json
from pathlib import Path

from task_item import BrushValue, InnerAnnotation, Prediction, TaskItem, Value


def inner_json(
    label: str,
    x: float,
    y: float,
    w: float,
    h: float,
    sub_index:int,
    prozent:str,
    label_catorgie:str,
    option:str,thoot_id:str,
    rle:list | None,
)->InnerAnnotation:
    """Creates an individual annotation object for a labeled region.

        Builds a brush (RLE mask) annotation if `rle` is given, otherwise a
        rectangle annotation.

        Args:
            label: The specific label text (e.g., "Füllung").
            x: The horizontal starting coordinate of the bounding box.
            y: The vertical starting coordinate of the bounding box.
            w: The width of the bounding box.
            h: The height of the bounding box.
            sub_index: A unique index used to generate the annotation ID.
            prozent: The prediction confidence as a percentage string (e.g., "96%").
            label_catorgie: The category identifier, used as the annotation's `from_name`.
            option: Additional option value to store with the annotation.
            thoot_id: Identifier required for the option.
            rle: Run-length-encoded mask. If not None, a brush annotation is
                created and the box coordinates are ignored.

        Returns:
            InnerAnnotation: A dictionary representing a single formatted annotation
                ready for Label Studio.
        """
    task:InnerAnnotation
    type:str = ""
    if rle is not None :
        values:Value | BrushValue = {
           "brushlabels" : [label],
           "format": "rle",
           "rle": rle
        }
        type = "brushlabels"

    else:
        values: Value | BrushValue = {
            "rotation": 0,
            "rectanglelabels": [label],
            "x": x,
            "y": y,
            "width": w,
            "height": h,
        }
        type = "rectanglelabels"

    task =  (
        {
            "from_name":  str(label_catorgie),
            "to_name": "image",
            "type": type,
            "id": "ann" + str(sub_index),
            "value": values,
            "score": to_confidence(prozent),
            "options":option,
            "thoot_id": thoot_id
        }
    )
    return task
def to_confidence(value: str)->float:
        """Converts a percentage string to a float value (e.g., "50%" -> 0.5).

            Args:
                value: The percentage string to convert (e.g., "96%").

            Returns:
                float: A value between 0.0 and 1.0, or 0.0 if the conversion fails.
        """

        if "%" not in value:
            print(f"Warning: '{value}' is not a percentage!")
            return 0.0
        cleaned: str = value.strip("%").strip()
        try:
            return float(cleaned) / 100
        except ValueError:
            print(f"Warning: '{value}' could not be converted!")
            return 0.0
def outer_json(user_id: int, image_path: Path, id: str, inner_json: list[InnerAnnotation])->TaskItem:

    """Makes the outer JSON file that is needed once per person/X-ray.

        Args:
            user_id: ID for the User/X-ray.
            id: The ID for the prediction in str format.
            inner_json: All the predictions without ID and Model_version name.

        Returns:
            TaskItem: An item formatted for Label Studio.+Option settings
        """
    predictions:Prediction = {"id": id, "result": inner_json, "model_version": "Diagnocat"}

    task:TaskItem = {
            "id": user_id,
            "data": {
                "image": f"/data/local-files/?d=/Dignocat-to-LabelStudio-Converter/{image_path}"
            },
            "predictions": [predictions],
        }

    return task
def dump_json(task: list[TaskItem],output_path:Path=Path("output.json")):
    """Save the task list to a JSON file, excluding internal-only fields.

    Removes the "combine" and "thoot_id" keys (used only internally)
    before writing the output, since TypedDict has no built-in way to
    exclude fields at serialization time.

    Args:
        task: The list of TaskItem objects to save.
        output_path: The path to save the JSON file to.
    """
    cleaned = strip_keys(task, { "thoot_id","options"})
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(cleaned, f, indent=2)
    print(f"saved json to {output_path}")
def strip_keys(obj, keys_to_remove: set[str]):
        """Recursively remove the given keys from nested dicts and lists.

        Args:
            obj: The object to clean (dict, list, or any other value).
            keys_to_remove: Set of key names to strip out at any nesting level.

        Returns:
            A new object with the same structure as `obj`, but without the
            specified keys.
        """
        if isinstance(obj, dict):
            return {
                k: strip_keys(v, keys_to_remove)
                for k, v in obj.items()
                if k not in keys_to_remove
            }
        elif isinstance(obj, list):
            return [strip_keys(item, keys_to_remove) for item in obj]
        else:
            return obj
