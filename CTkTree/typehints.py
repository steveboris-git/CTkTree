
from typing import Any, Literal, TypedDict, TYPE_CHECKING

if TYPE_CHECKING:
    from .Shapes import Shapes


type IID = str | int
type RowId = str | int
type POS = int


class Template(TypedDict):
    coords: list
    options: dict[str, Any]


class Row(TypedDict):
    row_id: int | None
    text_id: int | None
    icon_id: int | None
    child_line_id: int | None
    arrow_id: int | None
    text: str
    icon: str | None
    pos: POS
    depth: int
    parent: IID
    children: list[IID]
    numchildren: int
    showchildren: bool
    visiblechildren: int
    drawn: bool


class SpecialRow(TypedDict):
    bg: int
    NW: int
    NE: int
    SW: int
    SE: int
    Shape: "Shapes.Highlighter|Shapes.Selector"
    hovering: RowId

