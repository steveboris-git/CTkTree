
from typing import Any, TypedDict

from typehints import Template


class Shapes:
    class Row:
        def __init__(self,
                     pos: int,
                     indent: int | float,
                     spacing: int | float,
                     itemheight: int | float,
                     canvaswidth: int | float,
                     text: str,
                     text_color: str,
                     highlight_color: str
                     ):

            halfheight = itemheight / 2

            self.RowBorder: Template = {
                "coords": [indent, itemheight * pos + spacing, canvaswidth - indent, itemheight * pos + itemheight],
                "options": {}
            }

            self.RowText: Template = {
                "coords": [indent + 10, itemheight * pos + spacing / 2 + halfheight],
                "options": {"text":text, "anchor":"w", "fill":text_color}
            }
