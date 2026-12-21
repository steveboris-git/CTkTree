from pytest import raises
from unittest.mock import MagicMock
import customtkinter as CTk
from CTkTree import CTkTree, EXTENSIONS


def test_rows():
    App = CTk.CTk()
    Tree = CTkTree(App)
    Tree.pack()
    App.update()

    # Tree.create_row
    row = Tree.create_row("Root", "1")
    assert row in Tree._rows
    with raises(KeyError):
        Tree.create_row("Root", 1)
    with raises(ValueError):
        Tree.create_row("Root", "Root")

    # Tree.delete_row
    treelength = len(Tree.rows)
    Tree.delete_row(row)
    assert row not in Tree._rows
    assert len(Tree.rows) == treelength - 1

    with raises(KeyError):
        Tree.delete_row("does_not_exist")
    with raises(ValueError):
        Tree.delete_row("Root")

    Tree.create_row("Root", 0, "children")
    for i in range(10):
        Tree.create_row(i, i + 1, str(i + 1))

    assert Tree.cget_row("0", "numchildren") == 10

    Tree.delete_row("0")
    assert len(Tree.rows) == 0
    assert Tree.cget_row("Root", "numchildren") == 0
    assert Tree.cget_row("Root", "visiblechildren") == 0

    # Tree.configure_row and cget_row
    for i in range(10):
        Tree.create_row("Root", i, str(i))
    Tree.configure_row("0", text="new_text")
    assert Tree.cget_row("0", "text") == "new_text"
    Tree.configure_row("1", icon="py")
    assert Tree.cget_row("1", "icon") in EXTENSIONS
    Tree.configure_row("2", parent="3")
    assert len(Tree.get_children("Root")) == 9
    assert len(Tree.get_children("3")) == 1
    Tree.configure_row("3", showchildren=True)
    assert Tree.cget_row("3", "showchildren") == True
    assert Tree.cget_row("3", "visiblechildren") > 0 # pyright: ignore[reportOperatorIssue]

    # Tree.select and Tree.unselect
    mock = MagicMock()
    Tree.configure(command=mock)
    Tree.select("4", call_command=True)
    mock.assert_called_once_with("4")
    mock.reset_mock()
    Tree.select("4", call_command=False)
    mock.assert_not_called()

    with raises(KeyError):
        Tree.select("does_not_exist")
    with raises(KeyError):
        Tree.unselect("1")
    assert Tree.select("4") == ["4"]
    assert Tree.select("5", add=True) == ["4", "5"]
    Tree.unselect("4")
    assert Tree.selected == ["5"]
    Tree.select("2")
    Tree.unselect("*")
    assert Tree.selected == []

    for row in Tree.rows:
        Tree.delete_row(row)

    # Tree.unfold
    Tree.create_row("Root", 0, "children")
    for i in range(10):
        Tree.create_row(i, i + 1, str(i + 1))
    Tree.unfold("1")
    assert Tree.cget_row("0", "showchildren")
    assert not Tree.cget_row("1", "showchildren")
    Tree.unfold("10")
    assert Tree.cget_row("0", "visiblechildren") == 10 # pyright: ignore[reportOperatorIssue]
    Tree.mainloop()

