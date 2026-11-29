import customtkinter as CTk
from tkinter import Event


class CTkTree(CTk.CTkScrollableFrame):
    def __init__(self,
                 master,
                 indent=5,
                 spacing=5,
                 itemheight=30
                 ):
        super().__init__(master)

        self._indent = 5
        self._spacing = 5
        self._itemheight = 30

        self.bind("<Configure>", self._resize, add="+")
        self._rows = []
        print(self.bind("<Configure>"))

        for i in range(10):
            self._create_row(str(i), i)

    def _create_row(self, name: str, pos: int):
        print(name)
        width = self._apply_widget_scaling(self._desired_width)
        frame = self._parent_canvas.create_rectangle(self._indent, self._itemheight * pos + self._spacing, width - self._indent, self._itemheight * pos + self._itemheight + self._spacing)
        self._rows.append(frame)

    def _resize(self, event: Event):
        print(event)
        for row in self._rows:
            pos = self._parent_canvas.coords(row)
            pos[2] = event.width - 5
            self._parent_canvas.coords(row, pos)


if __name__ == "__main__":
    App = CTk.CTk()
    Tree = CTkTree(App)
    Tree.grid(row=0, column=0, sticky="news")
    App.grid_columnconfigure(0, weight=1)
    App.grid_rowconfigure(0, weight=1)
    App.mainloop()
