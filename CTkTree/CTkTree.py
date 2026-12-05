import customtkinter as CTk
from tkinter import Event
from typing import Literal
from collections.abc import Callable

from .Shapes import Shapes
from .typehints import Template, Row, SpecialRow, IID, RowId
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
        self._rowwidth = self._apply_widget_scaling(self._parent_frame.winfo_height())
        self._command = command
        self._rootname = rootalias
        self._font = CTk.CTkFont(size=15)
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._bg_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["fg_color"])
        self._selection_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkButton"]["fg_color"])
        self._corner_radius = CTk.ThemeManager.theme["CTkFrame"]["corner_radius"]

        self._parent_canvas.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._parent_canvas.bind("<Button-1>", self._check_selected, add="+")
        self._parent_canvas.bind("<Control-Button-1>", self._check_add_select, add="+")
        self._parent_canvas.bind("<Shift-Button-1>", self._check_multi_select, add="+")
        self._rows: dict[IID, Row] = {}
        self._iid_from_row_id: dict[RowId, IID] = {}
        self._iid_from_pos: dict[int, IID] = {}
        self._root_rows: list[IID] = []
        self._parent_row: dict[IID, IID] = {}
        self._selected: list[IID] = []
        self._iid = 0

        self._init_highlighters()

    def _gen_iid(self):
        while self._iid in self._rows:
            self._iid += 1

        return self._iid

    def create_row(self, parent: Literal["Root"] | str | int, iid: str | int | None = None, text: str | None = None, icon: str | None = None, do_draw: bool = True):

        if parent == self._rootname:
            parent = "Root"

        if iid is None:
            iid = self._gen_iid()

        if iid in self._rows:
            raise KeyError(f"{iid} exists already")

        if text == None:
            text = ""

        newrow = Row(row_id=None, text=text, icon=icon, child_line_id=None, text_id=None, icon_id=None, arrow_id=None, pos=-1, depth=0, parent=parent, children=[], numchildren=0, showchildren=False, visible=True)

        self._rows[iid] = newrow
        self._parent_row[iid] = parent

        if parent != "Root":
            self._rows[parent]["children"].append(iid)
        else:
            self._root_rows.append(iid)

        if do_draw:
            self._generate_tree()

    def _generate_tree(self):
        pos = 0
        globalpos = 0

        self._iid_from_pos = {}

        def _draw_children(child: IID, depth, visible):
            nonlocal pos
            nonlocal globalpos
            row = self._rows[child]
            start = globalpos
            row["pos"] = pos
            self._iid_from_pos[pos] = child
            row["depth"] = depth
            showchildren = row["showchildren"]
            row["visible"] = visible

            if visible:
                pos += 1
                globalpos += 1

            for subchild in row["children"]:
                if not showchildren and self._rows[subchild]["pos"] < 0:
                    continue
                _draw_children(subchild, depth + 1, showchildren and visible)
            row["numchildren"] = globalpos - start - 1
            self._draw_row(child)

        for child in self._root_rows:
            _draw_children(child, 0, True)

        self._parent_canvas.configure(scrollregion=self._parent_canvas.bbox("all"))

    def _draw_row(self, iid: int | str):
        row = self._rows[iid]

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
        visible = row["visible"]

        if not row_id:
            row_id = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
            row["row_id"] = row_id
            self._iid_from_row_id[row_id] = iid
        if not text_id:
            text_id = self._parent_canvas.create_text(0, 0, state="hidden")
            row["text_id"] = text_id
        if not icon_id:
            icon_id = self._parent_canvas.create_text(0,0, state="hidden")
            row["icon_id"] = icon_id
        if not child_line_id:
            child_line_id = self._parent_canvas.create_line(0, 0, 0, 0, state="hidden")
            row["child_line_id"] = child_line_id
        if not arrow_id:
            arrow_id = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
            row["arrow_id"] = arrow_id

        if visible:
            Shape = Shapes.Row(pos, self._indent, depth, numchildren, self._spacing, self._itemheight, self._rowwidth, text, self._text_color, self._bg_color, font=self._font, icon=icon)
            self._reconfigure_item(row_id, Shape.RowBackground)
            self._reconfigure_item(text_id, Shape.RowText)
            if icon:
                self._reconfigure_item(icon_id, Shape.Icon)
            if len(row["children"]) > 0:
                self._reconfigure_item(child_line_id, Shape.ChildLine)
                p = self._parent_canvas.coords(child_line_id)
                # print(p, p[1]-p[2])
                self._reconfigure_item(arrow_id, Shape.ArrowBox)
            if numchildren == 0:
                # self._parent_canvas.itemconfigure(arrow_id, state="hidden")
                self._parent_canvas.itemconfigure(child_line_id, state="hidden")

            self._parent_canvas.tag_raise("ChildLine")

        else:
            self._parent_canvas.itemconfigure(row_id, state="hidden")
            self._parent_canvas.itemconfigure(text_id, state="hidden")
            self._parent_canvas.itemconfigure(child_line_id, state="hidden")
            self._parent_canvas.itemconfigure(arrow_id, state="hidden")
            self._parent_canvas.itemconfigure(icon_id, state="hidden")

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
            row = self.get_row_from_id(row_id)
            if row:
                self._rows[row]["showchildren"] = not self._rows[row]["showchildren"]
                print(self._rows[row]["showchildren"])
                self._generate_tree()
            return

        self.select(row_id=row_id)

    @Profiler
    def _check_add_select(self, event):
        row_id = self._get_hovered(event)
        if not row_id:
            return
        self.select(row_id=row_id, add=True)

    def _check_multi_select(self, event):
        if not self._selected:
            return
        start = self._selected[-1]
        row_id = self._get_hovered(event)
        if not row_id:
            return
        end = self._iid_from_row_id[row_id]
        startpos = self._rows[start]["pos"]
        endpos = self._rows[end]["pos"]

        for pos in range(endpos, startpos, -1 if endpos > startpos else 1):
            self.select(self._iid_from_pos[pos], call_function=False, add=True)

        if self._command:
            self._command(self._selected)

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

    def _highlight(self, row_id: RowId):
        pos = self._parent_canvas.coords(row_id)
        highlighter = self._row_highlighter
        highlighter["Shape"].calculate(pos)

        self._reconfigure_special_row(highlighter)
        highlighter["hovering"] = row_id
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("ChildLine", "Text")
        self._parent_canvas.tag_lower("Selector", "ChildLine")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

    def _select(self, row_id: RowId, add=False):
        pos = self._parent_canvas.coords(row_id)

        if add:
            selector = self._new_highlighter(False)
            self._multi_row_selectors.append(selector)
        else:
            selector = self._row_selector
            for sel in self._multi_row_selectors:
                self._delete_highlighter(sel)
        selector["Shape"].calculate(pos)

        self._reconfigure_special_row(selector)
        selector["hovering"] = row_id
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("ChildLine", "Text")
        self._parent_canvas.tag_lower("Selector", "ChildLine")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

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
            return self._selected

        if add:
            if iid in self._selected:
                self._selected.remove(iid)
                if row_id:
                    self._unselect(row_id)
                return
            else:
                self._selected.append(iid)
        else:
            self._selected = [iid]
        if row_id:
            self._select(row_id, add=add)
        if self._command and call_function:
            self._command(iid)

    def get_row_from_id(self, row_id: RowId) -> IID:
        return self._iid_from_row_id[row_id]

    def unfold(self, iid: IID):
        parent = self._parent_row[iid]
        need_draw = False

        while parent != "Root":
            print(parent)
            showchildren = self._rows[parent]["showchildren"]
            if not showchildren:
                self._rows[parent]["showchildren"] = True
                need_draw = True
            parent = self._parent_row[parent]
        if need_draw:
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
        if self._selected:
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
