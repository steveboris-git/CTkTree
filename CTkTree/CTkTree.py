import customtkinter as CTk
from tkinter import Event
from typing import Literal
from collections.abc import Callable
import math

from .Shapes import Shapes
from .typehints import Template, Row, SpecialRow, IID, RowId, POS
from .icons import *


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 padx: int = 2,
                 pady: int = 5,
                 rowheight: int = 30,
                 command: Callable | None = None,
                 hovercommand: Callable | None = None,

                 font: CTk.CTkFont | None = None,
                 text_color: str | tuple[str, str] | None = None,
                 row_color: str | tuple[str, str] | None = None,
                 highlight_color: str | tuple[str, str] | None = None,
                 selection_color: str | tuple[str, str] | None = None,
                 row_radius: int | None = None,

                 rootalias: str = "Root",
                 multi_row_selection: bool = True,
                 **kwargs
                 ):
        super().__init__(master, **kwargs)

        self._padx = self._apply_widget_scaling(padx)
        self._pady = self._apply_widget_scaling(pady)
        self._rowheight = self._apply_widget_scaling(rowheight)
        self._rowwidth = self._apply_widget_scaling(self._parent_frame.winfo_width())
        self._command = command
        self._hovercommand = hovercommand
        self._rootalias = rootalias
        self._multi_row_selection = multi_row_selection
        self._font = font if font else CTk.CTkFont(size=15)
        self._text_color = self._apply_appearance_mode(text_color if text_color else CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(highlight_color if highlight_color else CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._row_color = self._apply_appearance_mode(row_color if row_color else self._parent_frame._fg_color)
        self._selection_color = self._apply_appearance_mode(selection_color if selection_color else CTk.ThemeManager.theme["CTkButton"]["fg_color"])
        self._row_radius = row_radius if row_radius else CTk.ThemeManager.theme["CTkFrame"]["corner_radius"]

        self.unbind("<Configure>")
        self._parent_canvas.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._parent_canvas.bind("<Button-1>", self._check_selected, add="+")
        self._parent_canvas.bind("<Control-Button-1>", self._check_add_select, add="+")
        # self._parent_canvas.bind("<Shift-Button-1>", self._check_multi_select, add="+") #Unreliable
        self._scrollbar.configure(command=self._on_scroll)
        self._rows: dict[IID, Row] = {self._rootalias: self._new_row_dict(parent="RootEnd", depth=-1, showchildren=True)}
        self._iid_from_row_id: dict[RowId, IID] = {}
        self._iid_from_pos: dict[POS, IID] = {}
        self._iid_drawn: list[IID] = []
        self._parent_row: dict[IID, IID] = {}
        self.selected: list[IID] = []
        self._iid = 0

        self._init_highlighters()
        self.update()

    @property
    def rows(self):
        return [row for row in self._rows if row != self._rootalias]

    def _gen_iid(self):
        while str(self._iid) in self._rows:
            self._iid += 1

        return str(self._iid)

    def _new_row_dict(self, text="", icon=None, parent: IID | None = None, depth=0, showchildren=False):
        return Row(
            row_id=None,
            text=text,
            icon=icon,
            child_line_id=None,
            text_id=None,
            icon_id=None,
            arrow_id=None,
            pos=-1,
            depth=depth,
            parent=parent or self._rootalias,
            children=[],
            numchildren=0,
            showchildren=showchildren,
            visiblechildren=0,
            drawn=False
        )

    def _generate_tree(self):
        if len(self._rows) <= 1:
            return
        height = math.floor(self._rowheight)
        RESERVE = 5

        # Initialize the start and end in Rownumbers
        canvasstart = max(math.floor(self._parent_canvas.canvasy(0) / height) - RESERVE, 0)
        canvasend = canvasstart + math.ceil(self._apply_widget_scaling(self._parent_frame._current_height) / height) + RESERVE
        # print(canvasstart, canvasend, height)
        # print("-" * 100)

        # Undraw the old rows
        def undraw():
            copy = self._iid_from_pos.copy()
            for pos, iid in copy.items():
                if self._rows[iid]["drawn"] and canvasstart <= pos <= canvasend:
                    self._hide_row(iid)
            # self.update_idletasks()

        # Get the topmost row of the visible canvas
        def topmost(iid: IID, summe: int, depth: int):
            if summe >= canvasstart:
                return iid
            if not self._rows[iid]["showchildren"]:
                return iid

            nextstep = summe
            for child in self._rows[iid]["children"]:
                child_row = self._rows[child]
                child_row["pos"] = nextstep

                nextstep += child_row["visiblechildren"] + 1

                if nextstep > canvasstart:
                    return topmost(child, summe + 1, depth + 1)
                if nextstep == canvasstart:
                    return child
                summe = nextstep
            return iid

        # Initialize all the positions of roots children
        def init_root():

            topmost_iid = topmost(self._rootalias, 0, 1)
            if topmost_iid is None:
                raise Exception()
            return topmost_iid

        # Loop to draw all the children and subchildren
        def draw_children(iid: IID, pos: POS, skipuntil: IID | None = None):
            for child in self._rows[iid]["children"]:
                if skipuntil:
                    if child != skipuntil:
                        continue
                    skipuntil = None
                    continue
                child_row = self._rows[child]
                pos += 1

                # end when below canvas
                if pos + child_row["visiblechildren"] < canvasstart:
                    pos += child_row["visiblechildren"]
                    continue
                if pos > canvasend:
                    return pos

                child_row["pos"] = pos

                if len(child_row["children"]) > 0 and child_row["showchildren"]:
                    pos = draw_children(child, pos)
                if not child_row["drawn"]:
                    self._draw_row(child)
                    # print(child, child_row["pos"], child_row["visiblechildren"], child_row["depth"])
            return pos

        # Draw parents for the Childlines
        def draw_parents(parent: IID):
            while parent != self._rootalias:
                parent_row = self._rows[parent]
                # print(parent, parent_row["pos"], parent_row["visiblechildren"])
                self._draw_row(parent)
                parent = self._rows[parent]["parent"]

        undraw()
        topmost_iid = init_root()
        topmost_row = self._rows[topmost_iid]
        distance = 0
        # print(canvasstart, topmost_iid, topmost_row["pos"], topmost_row["visiblechildren"], topmost_row["depth"], "\n\n")

        # Draw topmost's Siblings
        if topmost_iid == self._rootalias:
            parent = self._rootalias
        else:
            parent = topmost_row["parent"]

        previous_parent = None
        parent_row = self._rows[parent]
        pos = parent_row["pos"]
        depth = parent_row["depth"] + 1

        # When there arent enough children, start drawing the siblings
        while distance < canvasend:
            pos = draw_children(parent, pos, previous_parent)
            previous_parent = parent
            parent = parent_row["parent"]
            if parent == "RootEnd":
                break
            parent_row = self._rows[parent]
            depth -= 1

        # print("-" * 5, self._rows[self._rootname]["visiblechildren"])
        draw_parents(topmost_iid)

        add = False
        for i in self.selected:
            row_id = self._rows[i]["row_id"]
            if row_id:
                self._move_selector(row_id, add)
                add = True

        self._update_layers()
        self._parent_canvas.configure(scrollregion=(0, 0, 0, self._rows[self._rootalias]["visiblechildren"] * (self._rowheight)))
        self.update_idletasks()

    def _hide_row(self, iid: IID):
        row = self._rows[iid]

        if not row["drawn"]:
            return

        row_id = row["row_id"]
        text = row["text"]
        icon = row["icon"]
        pos = row["pos"]
        depth = row["depth"]
        numchildren = row["numchildren"]
        text_id = row["text_id"]
        icon_id = row["icon_id"]
        child_line_id = row["child_line_id"]
        arrow_id = row["arrow_id"]
        showchildren = row["showchildren"]

        if row_id:
            self._parent_canvas.itemconfigure(row_id, state="hidden")
        if text_id:
            self._parent_canvas.itemconfigure(text_id, state="hidden")
        if child_line_id:
            self._parent_canvas.itemconfigure(child_line_id, state="hidden")
        if arrow_id:
            self._parent_canvas.itemconfigure(arrow_id, state="hidden")
        if icon_id:
            self._parent_canvas.itemconfigure(icon_id, state="hidden")
        row["drawn"] = False
        self._iid_from_pos.pop(pos)

    def _draw_row(self, iid: IID):

        row = self._rows[iid]

        row_id = row["row_id"]
        text = row["text"]
        icon = row["icon"]
        pos = row["pos"]
        depth = row["depth"]
        visiblechildren = row["visiblechildren"]
        text_id = row["text_id"]
        icon_id = row["icon_id"]
        child_line_id = row["child_line_id"]
        arrow_id = row["arrow_id"]
        showchildren = row["showchildren"]

        if pos == -1:
            raise Exception(f"position of {iid} is -1")
        if pos in self._iid_from_pos and iid != self._iid_from_pos[pos]:
            raise Exception(f"{self._iid_from_pos[pos]} is already at position {pos} but {iid} was written")

        self._iid_from_pos[pos] = iid

        if not row_id:
            row_id = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
            row["row_id"] = row_id
            self._iid_from_row_id[row_id] = iid
        if not text_id:
            text_id = self._parent_canvas.create_text(0, 0, state="hidden")
            row["text_id"] = text_id
        if not icon_id:
            icon_id = self._parent_canvas.create_text(0, 0, state="hidden")
            row["icon_id"] = icon_id
        if not child_line_id:
            child_line_id = self._parent_canvas.create_line(0, 0, 0, 0, state="hidden")
            row["child_line_id"] = child_line_id
        if not arrow_id:
            arrow_id = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
            row["arrow_id"] = arrow_id

        if len(row["children"]) > 0:
            if showchildren:
                icon = "ArrowDown"
            else:
                icon = "ArrowRight"

        Shape = Shapes.Row(pos, self._padx, depth, visiblechildren, self._pady, self._rowheight, self._rowwidth, text, self._text_color, self._row_color, font=self._font, icon=icon)
        self._reconfigure_item(row_id, Shape.RowBackground)
        self._reconfigure_item(text_id, Shape.RowText)
        if icon:
            self._reconfigure_item(icon_id, Shape.Icon)
        if len(row["children"]) > 0:
            self._reconfigure_item(child_line_id, Shape.ChildLine)
            p = self._parent_canvas.coords(child_line_id)
            self._reconfigure_item(arrow_id, Shape.ArrowBox)
        if visiblechildren == 0:
            self._parent_canvas.itemconfigure(child_line_id, state="hidden")
        row["drawn"] = True

        # self.update_idletasks()

    def _show_children(self, show: bool, iid: IID):
        row = self._rows[iid]
        visiblechildren = 0
        children = row["children"]
        deltachildren = 0

        row["showchildren"] = show
        if show:
            for child in children:
                visiblechildren += self._rows[child]["visiblechildren"]
            visiblechildren += len(children)
            deltachildren = visiblechildren - row["visiblechildren"]
            row["visiblechildren"] = visiblechildren

        else:
            deltachildren = -row["visiblechildren"]
            row["visiblechildren"] = 0

        parent = row["parent"]

        while parent != "RootEnd":
            parent_row = self._rows[parent]
            parent_row["visiblechildren"] += deltachildren
            parent = parent_row["parent"]

    def _get_hovered(self, event: Event, tag="BG") -> RowId | None:
        x, y = self._parent_canvas.canvasx(event.x), self._parent_canvas.canvasy(event.y)
        overlapping = self._parent_canvas.find_overlapping(x, y, x, y)

        # filter = self._parent_canvas.find_withtag(tag)
        row_id = [o for o in overlapping if tag in self._parent_canvas.itemcget(o, "tag")]

        if row_id:
            return row_id[0]
        return None

    def _check_highlight(self, event: Event):
        row_id = self._get_hovered(event)
        if not row_id:
            return

        self._highlight(row_id)

    def _check_selected(self, event: Event):
        row_id = self._get_hovered(event)
        if not row_id:
            return

        arrow_id = self._get_hovered(event, "Arrow")
        if arrow_id:
            iid = self._iid_from_row_id[row_id]
            row = self._rows[iid]
            if iid:
                self._show_children(not (row["showchildren"]), iid)
                self._generate_tree()
            return

        self.select(self._iid_from_row_id[row_id])

    def _check_add_select(self, event):
        if not self._multi_row_selection:
            return
        row_id = self._get_hovered(event)
        if not row_id:
            return
        self.select(self._iid_from_row_id[row_id], add=True)

    def _check_multi_select(self, event):  # Unused
        if not self.selected:
            return
        start = self.selected[-1]
        row_id = self._get_hovered(event)
        if not row_id:
            return
        end = self._iid_from_row_id[row_id]
        startpos = self._rows[start]["pos"]
        endpos = self._rows[end]["pos"]

        if startpos < endpos:
            for pos in range(startpos + 1, endpos + 1, 1):
                self.select(self._iid_from_pos[pos], call_command=False, add=True)
        elif startpos > endpos:
            for pos in range(startpos - 1, endpos - 1, -1):
                self.select(self._iid_from_pos[pos], call_command=False, add=True)
        else:
            return

        if self._command:
            self._command(self.selected)

    def _on_scroll(self, *args):
        self._parent_canvas.yview(*args)
        self._generate_tree()

    def _mouse_wheel_all(self, event):
        self._generate_tree()
        return super()._mouse_wheel_all(event)

    def _new_highlighter(self, highlighter: bool) -> SpecialRow:
        if highlighter:
            return {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden"),
                    "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "Shape": Shapes.Highlighter([0, 0, 0, 0], self._highlight_color, radius=self._row_radius),
                    "hovering": 0
                    }
        else:
            return {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden", tags="Selector"),
                    "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "Shape": Shapes.Selector([0, 0, 0, 0], self._selection_color, radius=self._row_radius),
                    "hovering": 0
                    }

    def _init_highlighters(self):
        self._row_highlighter: SpecialRow = self._new_highlighter(True)

        self._row_selector: SpecialRow = self._new_highlighter(False)

        self._multi_row_selectors: list[SpecialRow] = []

        self._child_line_placeholder = self._parent_canvas.create_rectangle(0, 0, 0, 0, fill="", outline="", tags=("ChildLine"))

    def _delete_highlighter(self, highlighter: SpecialRow):
        self._parent_canvas.delete(highlighter["bg"])
        self._parent_canvas.delete(highlighter["NW"])
        self._parent_canvas.delete(highlighter["NE"])
        self._parent_canvas.delete(highlighter["SW"])
        self._parent_canvas.delete(highlighter["SE"])

    def _update_layers(self):
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("ChildLine", "Text")
        self._parent_canvas.tag_lower("Selector", "ChildLine")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

    def _highlight(self, row_id: RowId):
        pos = self._parent_canvas.coords(row_id)
        highlighter = self._row_highlighter
        highlighter["Shape"].calculate(pos)

        self._reconfigure_special_row(highlighter)
        highlighter["hovering"] = row_id
        self._update_layers()
        if self._hovercommand:
            iid = self._iid_from_row_id[row_id]
            self._hovercommand(iid)

    def _move_selector(self, row_id: RowId, add=False, move_canvas=False):
        pos = self._parent_canvas.coords(row_id)

        if add:
            selector = self._new_highlighter(False)
            self._multi_row_selectors.append(selector)
        else:
            selector = self._row_selector
            for sel in self._multi_row_selectors:
                self._delete_highlighter(sel)
            self._multi_row_selectors = []

        canvasstart = self._parent_canvas.canvasy(0)
        canvasend = self._parent_canvas.canvasy(self._apply_widget_scaling(self._parent_frame._current_height))
        if move_canvas and (not canvasstart < pos[1] < canvasend):
            totalheigth = self._rows[self._rootalias]["visiblechildren"]
            row = self._iid_from_row_id[row_id]
            self._parent_canvas.yview_moveto(max(self._rows[row]["pos"] - 1, 0) / totalheigth)
            self.update_idletasks()
            self._generate_tree()

        selector["Shape"].calculate(pos)
        self._reconfigure_special_row(selector)
        selector["hovering"] = row_id

        self._update_layers()

    def _unselect(self, row_id: RowId):
        selector = None
        if self._row_selector["hovering"] == row_id:
            selector = self._row_selector
            if len(self._multi_row_selectors) > 0:
                self._row_selector = self._multi_row_selectors[0]
                self._multi_row_selectors.remove(self._row_selector)
            else:
                self._row_selector = self._new_highlighter(False)
        else:
            for sel in self._multi_row_selectors:
                if sel["hovering"] == row_id:
                    selector = sel
                    self._multi_row_selectors.remove(sel)
                    break

        if selector:
            self._delete_highlighter(selector)

    def _reconfigure_item(self, id: int, Shape: Template):
        self._parent_canvas.coords(id, Shape["coords"])
        self._parent_canvas.itemconfigure(id, **Shape["options"])

    def _reconfigure_special_row(self, id: SpecialRow):
        Shape = id["Shape"]
        self._reconfigure_item(id["bg"], Shape.RowHighlight)
        self._reconfigure_item(id["NW"], Shape.HighlightCornerNW)
        self._reconfigure_item(id["NE"], Shape.HighlightCornerNE)
        self._reconfigure_item(id["SW"], Shape.HighlightCornerSW)
        self._reconfigure_item(id["SE"], Shape.HighlightCornerSE)

    def _resize(self, event: Event):
        self._generate_tree()
        self._rowwidth = event.width - self._padx
        for row in self._rows.values():
            if not row["row_id"]:
                continue
            pos = self._parent_canvas.coords(row["row_id"])
            if len(pos) == 4:
                pos[2] = self._rowwidth
                self._parent_canvas.coords(row["row_id"], pos)

        self._row_highlighter["Shape"].resize(event.width)
        self._reconfigure_special_row(self._row_highlighter)
        if self.selected:
            self._row_selector["Shape"].resize(event.width)
            self._reconfigure_special_row(self._row_selector)

    def create_row(self, parent: Literal["Root"] | IID | int, iid: IID | int | None = None, text: str | None = None, icon: str | None = None, showchildren: bool = False, do_draw: bool = True):
        """Creates a new row inside the tree. The row is placed after the last child of the selected parent

        Args:
            parent (Rootalias 'Root' | IID): The parent of the row. Use rootalias, defaults to "Root" on tree init, to place at topmost level
            iid (IID | int, optional): The unique id of the row. Can be string or int that gets converted to str. Defaults to rising number.
            text (str, optional): The shown text of the row. Defaults to no text.
            icon (str, optional): The shown icon of the row based on icons.json or extensions.json or via ICONS or EXTENSIONS. Defaults to no icon unless, or arrow if it has children.
            do_draw (bool, optional): Redraw the tree after creation. Use False when bulk importing. Defaults to True.

        Raises:
            KeyError: The iid already existing in the tree

        Returns:
            IID: The given iid to the row
        """

        if parent == self._rootalias or parent == "Root":
            parent = self._rootalias

        if iid is None:
            iid = self._gen_iid()

        parent = str(parent)
        iid = str(iid)

        if iid == self._rootalias:
            raise ValueError(f"{iid} is the Root and cannot be created")

        if iid in self._rows:
            raise KeyError(f"{iid} exists already")

        if text is None:
            text = ""

        newrow = self._new_row_dict(text, icon, parent, 0, showchildren)

        self._rows[iid] = newrow
        self._parent_row[iid] = parent

        self._rows[parent]["children"].append(iid)

        if self._rows[parent]["showchildren"]:
            self._show_children(True, parent)

        depth = 0
        while parent != "RootEnd":
            depth += 1
            self._rows[parent]["numchildren"] += 1
            parent = self._rows[parent]["parent"]

        newrow["depth"] = depth

        if do_draw:
            self._generate_tree()

        return iid

    def delete_row(self, iid: IID):
        """Deletes the row from the tree with all their children

        Args:
            iid (IID): The iid of the row

        Raises:
            KeyError: iid not existing inside the tree
            ValueError: rootalias aka "Root" cannot be deleted
        """

        if iid == self._rootalias:
            raise ValueError(f"{iid} is the Root and cannot be deleted")

        if iid not in self._rows:
            raise KeyError(f"{iid} does not exist")

        row = self._rows[iid]
        parent = row["parent"]
        self._rows[parent]["children"].remove(iid)

        def delete_children(iid):
            for child in self._rows[iid]["children"]:
                delete_children(child)
                if child in self.selected:
                    self.unselect(child)
                self._hide_row(child)
                self._rows.pop(child)

        delete_children(iid)

        while parent != "RootEnd":
            self._rows[parent]["numchildren"] -= row["numchildren"] + 1
            if self._rows[parent]["showchildren"]:
                self._rows[parent]["visiblechildren"] -= row["visiblechildren"] + 1
            parent = self._rows[parent]["parent"]

        if row["row_id"]:
            self._iid_from_row_id.pop(row["row_id"])
        if iid in self.selected:
            self.unselect(iid)
        self._hide_row(iid)
        self._rows.pop(iid)

        self._generate_tree()

    def configure_row(self, iid: IID, **kwargs):
        if iid not in self._rows:
            raise KeyError(f"{iid} does not exist")

        if iid == self._rootalias:
            raise ValueError(f"{iid} is the Root and cannot be modified")

        row = self._rows[iid]
        require_regen = False
        if "text" in kwargs:
            row["text"] = kwargs.pop("text")
            self._draw_row(iid)

        if "icon" in kwargs:
            row["icon"] = kwargs.pop("icon")
            self._draw_row(iid)

        if "parent" in kwargs:
            prevparent = row["parent"]
            self._rows[prevparent]["children"].remove(iid)
            row["parent"] = kwargs.pop("parent")
            self._rows[row["parent"]]["children"].append(iid)
            require_regen = True

        if "showchildren" in kwargs:
            self._show_children(kwargs.pop("showchildren"), iid)
            require_regen = True

        if len(kwargs) > 0:
            raise ValueError(f"{list(kwargs.keys())} are not supported arguments. Look at the documentation for supported arguments.")

        if require_regen:
            self._generate_tree()

    def cget_row(self, iid: IID, attribute_name: str):
        if iid not in self._rows:
            raise KeyError(f"{iid} does not exist")

        row = self._rows[iid]
        if "text" == attribute_name:
            return row["text"]
        elif "icon" == attribute_name:
            return row["icon"]
        elif "parent" == attribute_name:
            return row["parent"]
        elif "children" == attribute_name:
            return row["children"]
        elif "showchildren" == attribute_name:
            return row["showchildren"]
        elif "numchildren" == attribute_name:
            return row["numchildren"]
        elif "visiblechildren" == attribute_name:
            return row["visiblechildren"]
        else:
            raise ValueError(f"{attribute_name} is not a supported argument")

    def generate_tree(self):
        """A way to manually regenerate the tree. Only useful when creating rows with do_draw=False
        """
        self._generate_tree()

    def get_children(self, iid: IID):
        """Returns the children of the row with the given iid

        Args:
            iid (IID): iid of the row

        Raises:
            KeyError: The iid does not exist

        Returns:
            list[IID]: The list of all the children. Can be empty
        """
        if iid not in self._rows:
            raise KeyError(f"{iid} does not exist")

        return self._rows[iid]["children"]

    def select(self, iid: IID, call_command=True, add=False):
        """Selects the row based on the given iid  by adding it to self.selected and moving the selector. Returns the current selection. If iid is not given only returns current selection.

        Args:
            iid (IID): The iid of the row.
            call_command (bool, optional): Call the function that was supplied via command on init. Defaults to True.
            add (bool, optional): True if the row should be added to selection, False if it replaces the selection. Defaults to False.

        Raises:
            KeyError: The iid does not exist

        Returns:
            list[IID]: The current selection
        """

        if iid:
            if iid not in self._rows:
                raise KeyError(f"iid: {iid} is not in rows")

            self.unfold(iid)
            row_id = self._rows[iid]["row_id"]

        else:
            return self.selected

        if add:
            if iid in self.selected:
                self.selected.remove(iid)
                if row_id:
                    self._unselect(row_id)
                return
            else:
                self.selected.append(iid)
        else:
            self.selected = [iid]

        if row_id:
            self._move_selector(row_id, add=add, move_canvas=True)
        if self._command and call_command:
            self._command(iid)
        return self.selected

    def unselect(self, iid: IID | Literal["*"]):
        """Unselects the row with the provided iid. Use "*" to unselect all.

        Args:
            iid (IID | "*"): The iid of the row or "*" for all
        """
        if iid == "*":
            for selection in self.selected:
                row_id = self._rows[selection]["row_id"]
                if row_id:
                    self._unselect(row_id)
            self.selected = []
        elif iid in self.selected:
            self.selected.remove(iid)
            row_id = self._rows[iid]["row_id"]
            if row_id:
                self._unselect(row_id)

        else:
            raise KeyError(f"{iid} is not selected")

    def unfold(self, iid: IID):
        """Unfolds all the parent of the row with the iid

        Args:
            iid (IID): The iid of the row
        """
        parent = self._parent_row[iid]
        iid_row = self._rows[iid]

        while parent != self._rootalias:
            self._show_children(True, parent)
            parent = self._parent_row[parent]

        self._generate_tree()

    def configure(self, **kwargs):
        require_regen = False
        if "command" in kwargs:
            self._command = kwargs.pop("command")

        if "hovercommand" in kwargs:
            self._hovercommand = kwargs.pop("hovercommand")

        if "padx" in kwargs:
            self._padx = kwargs.pop("padx")
            require_regen = True

        if "rowheight" in kwargs:
            self._rowheight = kwargs.pop("rowheight")
            require_regen = True

        if "pady" in kwargs:
            self._pady = kwargs.pop("pady")
            require_regen = True

        if "font" in kwargs:
            self._font = kwargs.pop("font")
            require_regen = True

        if "text_color" in kwargs:
            self._text_color = kwargs.pop("text_color")
            require_regen = True

        if "highlight_color" in kwargs:
            self._highlight_color = kwargs.pop("highlight_color")
            require_regen = True

        if "row_color" in kwargs:
            self._row_color = kwargs.pop("row_color")
            require_regen = True

        if "selection_color" in kwargs:
            self._selection_color = kwargs.pop("selection_color")
            require_regen = True

        if "row_radius" in kwargs:
            self._row_radius = kwargs.pop("row_radius")
            require_regen = True

        if "multi_row_selection" in kwargs:
            self._multi_row_selection = kwargs.pop("multi_row_selection")

        super().configure(**kwargs)
        if require_regen:
            self._generate_tree()

    def cget(self, attribute_name: str):
        if attribute_name == "command":
            return self._command
        elif attribute_name == "hovercommand":
            return self._hovercommand
        elif attribute_name == "padx":
            return self._padx
        elif attribute_name == "rowheight":
            return self._rowheight
        elif attribute_name == "pady":
            return self._pady
        elif attribute_name == "font":
            return self._font
        elif attribute_name == "text_color":
            return self._text_color
        elif attribute_name == "highlight_color":
            return self._highlight_color
        elif attribute_name == "cell_color":
            return self._row_color
        elif attribute_name == "selection_color":
            return self._selection_color
        elif attribute_name == "cell_radius":
            return self._row_radius
        elif attribute_name == "multi_row_selection":
            return self._multi_row_selection
        else:
            return super().cget(attribute_name)


if __name__ == "__main__":
    App = CTk.CTk()
    App.update()
    Tree = CTkTree(App)
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    App.mainloop()

CTk.CTkFrame
