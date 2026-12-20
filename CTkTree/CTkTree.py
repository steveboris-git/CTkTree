import customtkinter as CTk
from tkinter import Event
from typing import Literal, cast
from collections.abc import Callable
import math

from .Shapes import Shapes
from .typehints import Template, Row, SpecialRow, IID, RowId, POS
from .profiler import Profiler
from .icons import *


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent: int = 2,
                 spacing: int = 5,
                 itemheight: int = 30,
                 command: Callable | None = None,

                 rootalias: str = "Root"
                 ):
        super().__init__(master)

        self._indent = self._apply_widget_scaling(indent)
        self._spacing = self._apply_widget_scaling(spacing)
        self._itemheight = self._apply_widget_scaling(itemheight)
        self._rowwidth = self._apply_widget_scaling(self._parent_frame.winfo_width())
        self._command = command
        self._rootname = rootalias
        self._font = CTk.CTkFont(size=15)
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._bg_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["fg_color"])
        self._selection_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkButton"]["fg_color"])
        self._corner_radius = CTk.ThemeManager.theme["CTkFrame"]["corner_radius"]

        self.unbind("<Configure>")
        self._parent_canvas.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._parent_canvas.bind("<Button-1>", self._check_selected, add="+")
        self._parent_canvas.bind("<Control-Button-1>", self._check_add_select, add="+")
        self._parent_canvas.bind("<Shift-Button-1>", self._check_multi_select, add="+")
        # self._parent_canvas.configure(yscrollcommand=self._on_scroll)
        self._scrollbar.configure(command=self._on_scroll)
        self._rows: dict[IID, Row] = {"Root": self._new_row_dict(parent="RootEnd", depth=-1, showchildren=True)}
        self._iid_from_row_id: dict[RowId, IID] = {}
        self._iid_from_pos: dict[POS, IID] = {}
        self._iid_drawn: list[IID] = []
        self._parent_row: dict[IID, IID] = {}
        self.selected: list[IID] = []
        self._iid = 0

        self._init_highlighters()
        self.update()

    def _gen_iid(self):
        while self._iid in self._rows:
            self._iid += 1

        return self._iid

    def _new_row_dict(self, text="", icon=None, parent: IID = "Root", depth=0, showchildren=False):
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
            parent=parent,
            children=[],
            numchildren=0,
            showchildren=showchildren,
            visiblechildren=0,
            drawn=False
        )

    def create_row(self, parent: Literal["Root"] | IID, iid: IID | None = None, text: str | None = None, icon: str | None = None, do_draw: bool = True):

        if parent == self._rootname:
            parent = "Root"

        if iid is None:
            iid = self._gen_iid()

        if iid in self._rows:
            raise KeyError(f"{iid} exists already")

        if text is None:
            text = ""

        newrow = self._new_row_dict(text, icon, parent)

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

    # @Profiler
    def _generate_tree(self):
        if len(self._rows) <= 1:
            return
        height = math.floor(self._itemheight)
        RESERVE = 5 * height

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
        self._parent_canvas.configure(scrollregion=(0, 0, 0, self._rows[self._rootalias]["visiblechildren"] * (self._itemheight)))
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

        if not icon and len(row["children"]) > 0:
            icon = "folder"

        Shape = Shapes.Row(pos, self._indent, depth, visiblechildren, self._spacing, self._itemheight, self._rowwidth, text, self._text_color, self._bg_color, font=self._font, icon=icon)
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
            iid = self.get_row_from_id(row_id)
            row = self._rows[iid]
            if iid:
                self._show_children(not (row["showchildren"]), iid)
                self._generate_tree()
            return

        self.select(row_id=row_id)

    def _check_add_select(self, event):
        row_id = self._get_hovered(event)
        if not row_id:
            return
        self.select(row_id=row_id, add=True)

    def _check_multi_select(self, event):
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
                self.select(self._iid_from_pos[pos], call_function=False, add=True)
        elif startpos > endpos:
            for pos in range(startpos - 1, endpos - 1, -1):
                self.select(self._iid_from_pos[pos], call_function=False, add=True)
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
                    "Shape": Shapes.Highlighter([0, 0, 0, 0], self._highlight_color, radius=self._corner_radius),
                    "hovering": 0
                    }
        else:
            return {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden", tags="Selector"),
                    "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                    "Shape": Shapes.Selector([0, 0, 0, 0], self._selection_color, radius=self._corner_radius),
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

    def _move_selector(self, row_id: RowId, add=False, move_canvas=False):
        pos = self._parent_canvas.coords(row_id)

        if add:
            selector = self._new_highlighter(False)
            self._multi_row_selectors.append(selector)
        else:
            selector = self._row_selector
            for sel in self._multi_row_selectors:
                self._delete_highlighter(sel)
        canvasstart = self._parent_canvas.canvasy(0)
        canvasend = self._parent_canvas.canvasy(self._apply_widget_scaling(self._parent_frame._current_height))
        if move_canvas and (not canvasstart < pos[1] < canvasend):
            totalheigth = self._rows["Root"]["visiblechildren"]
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
            else:
                self._row_selector = self._new_highlighter(False)
        else:
            for sel in self._multi_row_selectors:
                if sel["hovering"] == row_id:
                    selector = sel

        if selector:
            self._delete_highlighter(selector)

    def select(self, iid: IID | None = None, row_id: RowId | None = None, call_function=True, add=False):

        if iid:
            if iid not in self._rows:
                raise KeyError(f"iid: {iid} is not in rows")

            self.unfold(iid)
            row_id = self._rows[iid]["row_id"]

        elif row_id:
            iid = self.get_row_from_id(row_id)
            self.unfold(iid)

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
        if self._command and call_function:
            self._command(iid)

    def get_row_from_id(self, row_id: RowId) -> IID:
        return self._iid_from_row_id[row_id]

    def unfold(self, iid: IID):
        parent = self._parent_row[iid]
        iid_row = self._rows[iid]

        while parent != "Root":
            self._show_children(True, parent)
            parent = self._parent_row[parent]

        self._generate_tree()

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
        self._rowwidth = event.width - self._indent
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


if __name__ == "__main__":
    App = CTk.CTk()
    App.update()
    Tree = CTkTree(App)
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    App.mainloop()

CTk.CTkFrame
