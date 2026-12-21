from CTkTree import CTkTree
import customtkinter as CTk

App = CTk.CTk()
App.title("CTkTree Demo")
App.rowconfigure(0, weight=1)
App.columnconfigure(0, weight=1)
Tree = CTkTree(App)
Tree.grid(sticky="news")

DemoWindow = CTk.CTkToplevel(App)
DemoWindow.rowconfigure((0,1),weight=1)
DemoWindow.columnconfigure((0,1), weight=1)
currentname = CTk.StringVar(DemoWindow)
currentparent = CTk.StringVar(DemoWindow, value="Root")
Rowentry = CTk.CTkEntry(DemoWindow, textvariable=currentname)
Rowentry.grid(row=0,column=0)
ParentEntry = CTk.CTkEntry(DemoWindow, textvariable=currentparent)
ParentEntry.grid(row=0, column=1)
Tree.configure(command=Rowentry.set)
def create():
    name = currentname.get()
    try:
        parent = currentparent.get()
        parent = parent if parent in Tree.rows else "Root"
        Tree.create_row(currentparent.get(), name, name)
    except KeyError:
        return
CreateButton = CTk.CTkButton(DemoWindow, text="Create", command=create)
CreateButton.grid(row=1,column=0)
def delete():
    name = currentname.get()
    try:
        Tree.delete_row(name)
    except KeyError:
        return
DeleteButton = CTk.CTkButton(DemoWindow, text="Delete", command=delete)
DeleteButton.grid(row=1, column=1)


App.mainloop()