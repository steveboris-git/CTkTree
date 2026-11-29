import customtkinter as CTk
from tkinter import Event

from Shapes import Shapes
from typehints import Template

class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent=2,
                 spacing=5,
                 itemheight=30
                 ):
        super().__init__(master)

        self._indent = self._apply_widget_scaling(indent)
        self._spacing = self._apply_widget_scaling(spacing)
        self._itemheight = self._apply_widget_scaling(itemheight)
        self._font = CTk.CTkFont()
        self._text_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
        self._highlight_color = self._apply_appearance_mode(CTk.ThemeManager.theme["CTkFrame"]["top_fg_color"])

        self.bind("<Configure>", self._resize, add="+")
        self._rows = {}
        print(self.bind("<Configure>"))

        for i in range(10):
            self._create_row(str(i), i)

    def _create_row(self, name: str, pos: int):
        print(name)
        row = self._parent_canvas.create_rectangle(0,0,0,0)
        text_id = self._parent_canvas.create_text(0,0)
        self._rows[row] = {"name":name, "pos":pos, "text_id":text_id}
        self._draw_row(row)

    def _draw_row(self, row_id):
        width = self._apply_widget_scaling(self._desired_width)
        row = self._rows[row_id]
        name = row["name"]
        pos = row["pos"]
        text_id = row["text_id"]

        Shape = Shapes.Row(pos, self._indent, self._spacing, self._itemheight, width, name, self._text_color, self._highlight_color)
        self._reconfigure_item(row_id, Shape.RowBorder)
        self._reconfigure_item(text_id, Shape.RowText)
        self._get_appearance_mode()
        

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
            import os, sys
            os.execv(sys.executable, ['python'] + sys.argv)

    restart_button = CTk.CTkButton(App, height=50, command=_restart, text="Restart")
    restart_button.grid(row=1, column=0)
    App.grid_rowconfigure(1,weight=0,minsize=50)

    

    App.mainloop()
