import customtkinter as CTk
from tkinter import Event

from Shapes import Shapes
from typehints import Template, Row, SpecialRow


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent: int = 2,
                 spacing: int = 5,
                 itemheight: int = 30
                 ):
        super().__init__(master)

        self._indent = self._apply_widget_scaling(indent)
        self._spacing = self._apply_widget_scaling(spacing)
        self._itemheight = self._apply_widget_scaling(itemheight)
        self._font = CTk.CTkFont()
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._bg_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["fg_color"])
        self._selection_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkButton"]["fg_color"])
        self._corner_radius = CTk.ThemeManager.theme["CTkFrame"]["corner_radius"]

        self.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._parent_canvas.bind("<Button-1>", self._check_selected, add="+")
        self._rows: dict[int, Row] = {}
        self._selected: int | None = None

        self._init_highlighter()

        for i in range(10):
            self._create_row(str(i), i)

    def _create_row(self, text: str, pos: int):
        row = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
        text_id = self._parent_canvas.create_text(0, 0, state="hidden")
        self._rows[row] = Row(id=pos, text=text, pos=pos, text_id=text_id)
        self._draw_row(row)

    def _draw_row(self, row_id: int):
        width = self._apply_widget_scaling(self._desired_width)
        row = self._rows[row_id]
        text = row["text"]
        pos = row["pos"]
        text_id = row["text_id"]

        Shape = Shapes.Row(pos, self._indent, self._spacing, self._itemheight, width, text, self._text_color, self._bg_color)
        self._reconfigure_item(row_id, Shape.RowBackground)
        self._reconfigure_item(text_id, Shape.RowText)
        self._get_appearance_mode()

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
        if row_id:
            print(row_id)
            self._highlight(row_id)

    def _check_selected(self, event: Event):
        row_id = self._get_hovered(event)
        if row_id:
            self._select(row_id)

    def _init_highlighter(self):
        self._row_highlighter: SpecialRow = {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden"),
                                 "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                 "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                 "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                 "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                                 "Shape": Shapes.Highlighter([0,0,0,0], self._highlight_color, radius=self._corner_radius)
                                 }

        self._row_selector: SpecialRow = {"bg": self._parent_canvas.create_polygon(0, 0, 0, 0, state="hidden", tags="Selector"),
                              "NW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                              "NE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                              "SW": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                              "SE": self._parent_canvas.create_oval(0, 0, 0, 0, state="hidden"),
                              "Shape": Shapes.Selector([0,0,0,0], self._selection_color, radius=self._corner_radius)
                              }

    def _highlight(self, row_id: int):
        pos = self._parent_canvas.coords(row_id)
        highlighter = self._row_highlighter
        Shape = highlighter["Shape"]
        Shape.calculate(pos)

        self._reconfigure_item(highlighter["bg"], Shape.RowHighlight)
        self._reconfigure_item(highlighter["NW"], Shape.HighlightCornerNW)
        self._reconfigure_item(highlighter["NE"], Shape.HighlightCornerNE)
        self._reconfigure_item(highlighter["SW"], Shape.HighlightCornerSW)
        self._reconfigure_item(highlighter["SE"], Shape.HighlightCornerSE)
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("Selector", "Text")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

    def _select(self, row_id: int):
        pos = self._parent_canvas.coords(row_id)
        selector = self._row_selector
        Shape = selector["Shape"]
        Shape.calculate(pos)

        self._reconfigure_item(selector["bg"], Shape.RowHighlight)
        self._reconfigure_item(selector["NW"], Shape.HighlightCornerNW)
        self._reconfigure_item(selector["NE"], Shape.HighlightCornerNE)
        self._reconfigure_item(selector["SW"], Shape.HighlightCornerSW)
        self._reconfigure_item(selector["SE"], Shape.HighlightCornerSE)
        self._parent_canvas.tag_raise("Text")
        self._parent_canvas.tag_lower("Selector", "Text")
        self._parent_canvas.tag_lower("Highlighter", "Selector")

        self._selected = row_id

    def _reconfigure_item(self, id: int, Shape: Template):
        self._parent_canvas.coords(id, Shape["coords"])
        self._parent_canvas.itemconfigure(id, **Shape["options"])

    def _resize(self, event: Event):
        print(event)
        for row in self._rows:
            pos = self._parent_canvas.coords(row)
            pos[2] = event.width - self._indent
            self._parent_canvas.coords(row, pos)

        


if __name__ == "__main__":
    App = CTk.CTk()
    Tree = CTkTree(App)
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)

    def _restart():
        import os
        import sys
        os.execv(sys.executable, ['python'] + sys.argv)

    restart_button = CTk.CTkButton(App, height=50, command=_restart, text="Restart")
    restart_button.grid(row=1, column=0)
    App.grid_rowconfigure(1, weight=0, minsize=50)

    App.mainloop()

CTk.CTkFrame
