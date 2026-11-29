import customtkinter as CTk
from tkinter import Event

from Shapes import Shapes
from typehints import Template


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent: int = 2,
                 spacing: int = 5,
                 itemheight: int = 200
                 ):
        super().__init__(master)

        self._indent = self._apply_widget_scaling(indent)
        self._spacing = self._apply_widget_scaling(spacing)
        self._itemheight = self._apply_widget_scaling(itemheight)
        self._font = CTk.CTkFont()
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])
        self._bg_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["fg_color"])

        self.bind("<Configure>", self._resize, add="+")
        self._parent_canvas.bind("<Motion>", self._check_highlight, add="+")
        self._rows = {}

        self._init_highlighter()
        

        for i in range(10):
            self._create_row(str(i), i)

    def _create_row(self, name: str, pos: int):
        row = self._parent_canvas.create_rectangle(0, 0, 0, 0, state="hidden")
        text_id = self._parent_canvas.create_text(0, 0, state="hidden")
        self._rows[row] = {"name": name, "pos": pos, "text_id": text_id}
        self._draw_row(row)

    def _draw_row(self, row_id: int):
        width = self._apply_widget_scaling(self._desired_width)
        row = self._rows[row_id]
        name = row["name"]
        pos = row["pos"]
        text_id = row["text_id"]

        Shape = Shapes.Row(pos, self._indent, self._spacing, self._itemheight, width, name, self._text_color, self._bg_color)
        self._reconfigure_item(row_id, Shape.RowBackground)
        self._reconfigure_item(text_id, Shape.RowText)
        self._get_appearance_mode()

    def _check_highlight(self, event: Event):
        #print(event.x, event.y)
        x,y = self._parent_canvas.canvasx(event.x), self._parent_canvas.canvasy(event.y)
        overlapping = self._parent_canvas.find_overlapping(x,y,x,y)
        print(overlapping)
        filter = self._parent_canvas.find_withtag("BG")
        item_background = [o for o in overlapping if o in filter]
        if item_background:
            #self._parent_canvas.itemconfigure(item_background[0], fill="red")
            self._highlight(item_background[0])

    def _init_highlighter(self):
        self._row_highlighter = {"bg":self._parent_canvas.create_polygon(0,0,0,0, state="hidden"),
                                 "NW":self._parent_canvas.create_oval(0,0,0,0, state="hidden"),
                                 "NE":self._parent_canvas.create_oval(0,0,0,0, state="hidden"),
                                 "SW":self._parent_canvas.create_oval(0,0,0,0, state="hidden"),
                                 "SE":self._parent_canvas.create_oval(0,0,0,0, state="hidden")
                                 }

    def _highlight(self, row_id: int):
        pos = self._parent_canvas.coords(row_id)
        Shape = Shapes.Highlighter(pos, self._highlight_color)
        self._reconfigure_item(self._row_highlighter["bg"], Shape.RowHighlight)
        self._reconfigure_item(self._row_highlighter["NW"], Shape.HighlightCornerNW)
        self._reconfigure_item(self._row_highlighter["NE"], Shape.HighlightCornerNE)
        self._reconfigure_item(self._row_highlighter["SW"], Shape.HighlightCornerSW)
        self._reconfigure_item(self._row_highlighter["SE"], Shape.HighlightCornerSE)
        self._parent_canvas.tag_raise("Highlighter")
        self._parent_canvas.tag_raise("HL_Corner")
        self._parent_canvas.tag_raise("Text", "Highlighter")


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