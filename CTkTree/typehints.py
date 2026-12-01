
from typing import Any, Literal, TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from .Shapes import Shapes


class Template(TypedDict):
    coords: list
    options: dict[str, Any]

class Row(TypedDict):
    row_id: int
    text_id: int
    child_line_id: int
    arrow_id: int
    text: str
    pos: int
    depth: int
    parent: str | int
    children: list[str | int]
    numchildren: int
    showchildren: bool
    visible: bool


class SpecialRow(TypedDict):
    bg: int
    NW: int
    NE: int
    SW: int
    SE: int
    Shape: "Shapes.Highlighter|Shapes.Selector"