
from typing import Any, TypedDict
import math

from .icons import translate_icon

from .typehints import Template


class Shapes:
    class Row:
        def __init__(self,
                     pos: int,
                     indent: int | float,
                     depth: int | float,
                     numchildren: int,
                     spacing: int | float,
                     itemheight: int | float,
                     rowwidth: int | float,
                     text: str,
                     text_color: str,
                     bg_color: str,
                     font,
                     icon: str | None
                     ):

            halfheight = itemheight / 2

            self.RowBackground: Template = {
                "coords": [indent, itemheight * pos + spacing, rowwidth, itemheight * pos + itemheight],
                "options": {"fill": bg_color, "outline": bg_color, "state": "normal", "tags": ("BG")}
            }

            self.RowText: Template = {
                "coords": [indent + 30 + depth * 10, itemheight * pos + spacing / 2 + halfheight],
                "options": {"text": text, "anchor": "w", "state": "normal", "fill": text_color, "font": font, "tags": ("Text")}
            }

            self.ChildLine: Template = {
                "coords": [indent + 10 + depth * 10, itemheight * (pos + 1) + spacing, indent + 10 + depth * 10, itemheight * (pos + 1) + numchildren * (itemheight)],
                "options": {"fill": "gray50", "state": "normal", "tags": ("ChildLine")}
            }

            midx = indent + 15 + depth * 10
            midy = itemheight * pos + spacing / 2 + halfheight - 1
            self.ArrowBox: Template = {
                "coords": [midx - 7, midy - 7, midx + 7, midy + 7],
                "options": {"state": "normal", "fill": "", "width": 0, "tags": ("Text", "Arrow")}
            }

            if icon:
                self.Icon: Template = {
                    "coords": [midx, midy],
                    "options": {**translate_icon(icon), "state": "normal", "tags": ("Text")}
                }

    class Highlighter:
        def __init__(self,
                     pos: list[float],
                     highlight_color: str,
                     radius: int
                     ):

            self.pos = pos
            self.highlight_color = highlight_color
            self.radius = radius

            self.calculate(self.pos)

        def calculate(self, pos):

            self.pos = pos

            x1, y1, x2, y2 = self.pos

            radius = min(self.radius, math.floor((y2 - y1 - 2) / 2))
            diameter = 2 * radius

            self.RowHighlight: Template = {
                "coords": [(x1 + radius, y1), (x2 - radius, y1), (x2, y1 + radius), (x2, y2 - radius), (x2 - radius, y2), (x1 + radius, y2), (x1, y2 - radius), (x1, y1 + radius)],
                "options": {"fill": self.highlight_color, "width": 0, "outline": "", "state": "normal", "tags": ("Highlighter")}
            }

            x2 -= 1
            y2 -= 1

            self.HighlightCornerNW: Template = {
                "coords": [x1, y1, x1 + diameter, y1 + diameter],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Highlighter", "HL_Corner")}
            }

            self.HighlightCornerNE: Template = {
                "coords": [x2 - diameter, y1, x2, y1 + diameter],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Highlighter", "HL_Corner")}
            }

            self.HighlightCornerSW: Template = {
                "coords": [x1, y2 - diameter, x1 + diameter, y2],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Highlighter", "HL_Corner")}
            }

            self.HighlightCornerSE: Template = {
                "coords": [x2 - diameter, y2 - diameter, x2, y2],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Highlighter", "HL_Corner")}
            }

        def resize(self, new_width: int):
            self.pos[2] = new_width
            self.calculate(self.pos)

    class Selector:
        def __init__(self,
                     pos: list[float],
                     highlight_color: str,
                     radius: int
                     ):

            self.pos = pos
            self.highlight_color = highlight_color
            self.radius = radius

            self.calculate(self.pos)

        def calculate(self, pos):

            self.pos = pos

            x1, y1, x2, y2 = self.pos

            radius = min(self.radius, math.floor((y2 - y1 - 2) / 2))
            diameter = 2 * radius

            self.RowHighlight: Template = {
                "coords": [(x1 + radius, y1), (x2 - radius, y1), (x2, y1 + radius), (x2, y2 - radius), (x2 - radius, y2), (x1 + radius, y2), (x1, y2 - radius), (x1, y1 + radius)],
                "options": {"fill": self.highlight_color, "width": 0, "outline": "", "state": "normal", "tags": ("Selector")}
            }

            x2 -= 1
            y2 -= 1

            self.HighlightCornerNW: Template = {
                "coords": [x1, y1, x1 + diameter, y1 + diameter],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Selector", "SL_Corner")}
            }

            self.HighlightCornerNE: Template = {
                "coords": [x2 - diameter, y1, x2, y1 + diameter],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Selector", "SL_Corner")}
            }

            self.HighlightCornerSW: Template = {
                "coords": [x1, y2 - diameter, x1 + diameter, y2],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Selector", "SL_Corner")}
            }

            self.HighlightCornerSE: Template = {
                "coords": [x2 - diameter, y2 - diameter, x2, y2],
                "options": {"fill": self.highlight_color, "width": 0, "state": "normal", "tags": ("Selector", "SL_Corner")}
            }

        def resize(self, new_width: int):
            self.pos[2] = new_width
            self.calculate(self.pos)
