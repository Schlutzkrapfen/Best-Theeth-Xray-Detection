
from task_item import BrushValue, InnerAnnotation, Value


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
