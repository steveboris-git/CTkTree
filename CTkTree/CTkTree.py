from typing import Literal

import customtkinter as CTk
from tkinter import Event

from Shapes import Shapes
from typehints import Template, Row, SpecialRow


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent: int = 2,
                 spacing: int = 5,
                 itemheight: int = 30,
                 command=None
                 ):
        super().__init__(master)

        self._indent = self._apply_widget_scaling(indent)
        self._spacing = self._apply_widget_scaling(spacing)
        self._itemheight = self._apply_widget_scaling(itemheight)
        self._command = command
        self._font = CTk.CTkFont(size=15)
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._bg_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["fg_color"])
        self._selection_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkButton"]["fg_color"])
        self._corner_radius = CTk.ThemeManager.theme["CTkFrame"]["corner_radius"]

        self.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._parent_canvas.bind("<Button-1>", self._check_selected, add="+")
        self._parent_canvas.bind("<Button-3>", self._test, add="+")
        self._rows: dict[int | str, Row] = {}
        self._selected: int | str | None = None
        self._iid = 0

        self._init_highlighter()

        for i in range(10):
            self.create_row(str(i), "Root", i)
            self.master.update()
        self.create_row("parent", "Root")
        for i in range(5):
            self.create_row(f"child: {i}", i+10)
            self.master.update()
    
    def _test(self, e):
        print(self._parent_canvas.canvasx(e.x), self._parent_canvas.canvasy(e.y))
    def _gen_iid(self):
        while self._iid in self._rows:
            self._iid += 1

        return self._iid

    def create_row(self, text: str, parent: Literal["Root"] | str | int, iid: str | int | None = None):
        row_id = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
        text_id = self._parent_canvas.create_text(0, 0, state="hidden")
        child_line_id = self._parent_canvas.create_line(0,0,0,0, state="hidden")
        if iid is None:
            iid = self._gen_iid()
        self._rows[iid] = Row(row_id=row_id, text=text, child_line_id=child_line_id, text_id=text_id, pos=0, depth=0, parent=parent, children=[], numchildren=0)
        if parent != "Root":
            self._rows[parent]["children"].append(iid)
        self._generate_tree()

    def _generate_tree(self):
        pos = 0
        globalpos = 0

        def _draw_children(child, depth):
            nonlocal pos
            nonlocal globalpos
            row = self._rows[child]
            start = globalpos
            row["pos"] = pos
            row["depth"] = depth
            pos += 1
            globalpos += 1
            for subchild in row["children"]:
                _draw_children(subchild, depth + 1)
            row["numchildren"] =  globalpos - start - 1
            print(row["text"], row["numchildren"])
            self._draw_row(child)

        for child in self._rows:
            row = self._rows[child]
            if row["parent"] == "Root":
                _draw_children(child, 0)
                
                
    def _draw_row(self, iid: int | str):
        width = self._apply_widget_scaling(self._desired_width)
        row = self._rows[iid]

        row_id = row["row_id"]
        text = row["text"]
        pos = row["pos"]
        depth = row["depth"]
        numchildren = row["numchildren"]
        text_id = row["text_id"]
        child_line_id = row["child_line_id"]

        Shape = Shapes.Row(pos, self._indent, depth, numchildren, self._spacing,  self._itemheight, width, text, self._text_color, self._bg_color, font=self._font)
        self._reconfigure_item(row_id, Shape.RowBackground)
        self._reconfigure_item(text_id, Shape.RowText)
        if numchildren > 0:
            self._reconfigure_item(child_line_id, Shape.ChildLine)
            p = self._parent_canvas.coords(child_line_id)
            #print(p, p[1]-p[2])
            
        self._parent_canvas.tag_raise("ChildLine")

    def _get_hovered(self, event: Event):
        x, y = self._parent_canvas.canvasx(event.x), self._parent_canvas.canvasy(event.y)
        overlapping = self._parent_canvas.find_overlapping(x, y, x, y)

        filter = self._parent_canvas.find_withtag("BG")
        row_id = [o for o in overlapping if o in filter]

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

        self._select(row_id)

    def _init_highlighter(self):
        self._row_highlighter: SpecialRow = {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden"),
                                             "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                             "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                             "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                             "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                             "Shape": Shapes.Highlighter([0, 0, 0, 0], self._highlight_color, radius=self._corner_radius)
                                             }

        self._row_selector: SpecialRow = {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden", tags="Selector"),
                                          "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                          "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                          "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                          "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                          "Shape": Shapes.Selector([0, 0, 0, 0], self._selection_color, radius=self._corner_radius)
                                          }

    def _highlight(self, row_id: int):
        pos = self._parent_canvas.coords(row_id)
        highlighter = self._row_highlighter
        highlighter["Shape"].calculate(pos)

        self._reconfigure_special_row(highlighter)
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("ChildLine", "Text")
        self._parent_canvas.tag_lower("Selector", "ChildLine")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

    def _select(self, row_id: int):
        pos = self._parent_canvas.coords(row_id)
        selector = self._row_selector
        selector["Shape"].calculate(pos)

        self._reconfigure_special_row(selector)
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("ChildLine", "Text")
        self._parent_canvas.tag_lower("Selector", "ChildLine")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

    def select(self, iid: int | str | None, row_id: int | None, call_function=True):
        if not (iid or row_id):
            return self._selected

        if row_id:
            for k, v in self._rows.items():
                if row_id == v["row_id"]:
                    iid = k
                    break

            if not iid:
                raise KeyError(f"row_id: {row_id} is not in rows")

        if iid not in self._rows:
            raise KeyError(f"iid: {iid} is not in rows")

        self._selected = iid
        if self._command and call_function:
            self._command(iid)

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
        for row in self._rows.values():
            pos = self._parent_canvas.coords(row["row_id"])
            if len(pos) == 4:
                pos[2] = event.width - self._indent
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
