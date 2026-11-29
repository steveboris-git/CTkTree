
from typing import Any, TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from Shapes import Shapes


class Template(TypedDict):
    coords: list
    options: dict[str, Any]

class Row(TypedDict):
    id: int
    text: str
    pos: int
    text_id: int

class SpecialRow(TypedDict):
    bg: int
    NW: int
    NE: int
    SW: int
    SE: int
    Shape: "Shapes.Highlighter|Shapes.Selector"