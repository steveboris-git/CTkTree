# CTkTree
A Scrollable list with foldable rows. Each row has an unique iid. Rows with children become foldable that shows or hide all of their decendants.

<img width="1600" height="700" alt="CTkTree" src="https://github.com/user-attachments/assets/7a3c3fe4-6318-47c8-b3b6-23b731c28c0b"/>

## Installation

```bash
pip install CTkTree
```

## Usage
```python
import customtkinter
from CTkTree import CTkTree

App = customtkinter.CTk()

def callback(iid):
    print(iid)

Tree = CTkTree(App, command=callback)
Tree.pack(expand=True, fill="both")

Tree.create_row(parent="Root", iid="FirstRow", text="Row")
Tree.create_row(parent="FirstRow", iid="Child", text="Child of Row", icon="python")

App.mainloop()
```

## Methods
- **.create_row(parent, iid, text, icon, do_draw)**: Creates a new Row
- **.delete_row(iid)**: Deletes the row
- **.configure_row(attribute=value, ...)**: Configures the attributes of the row
- **.cget_row(attribute_name)**: Get the current value of the attribute of the row
- **.generate_tree():** Regenerates the Tree. Only neede when creating rows with do_draw=False
- **.get_children(iid)**: Get all children of the row as a list of iids
- **.select(iid, call_command, add)**: Moves or adds the selection to the row. Jumps to selection if it is not visible
- **.unselect(iid)**: Removes the selection from the row
- **.unfold(iid)**: Unfolds all parents so that the row is visible
- **.configure(attribute=value, ...)**: Configures the Treewidget
- **.cget(attribute_name)**: Get the current value of the attribute of the Treewidget

## Arguments
### Widget Arguments

| argument | value |
| --- | --- |
| padx | left side padding in px |
| pady | space between rows in px |
| rowheight | rowheight in px |
| command | function will be called when row is selected/clicked |
| hovercommand | function will be called when row is hovered |
| font | row text font as CTkFont |
| text_color | row text color, tuple: (light_color, dark_color) or single color  |
| row_color | row bg color, tuple: (light_color, dark_color) or single color |
| highlight_color | hovered color, tuple: (light_color, dark_color) or single color |
| selection_color | selected color, tuple: (light_color, dark_color) or single color |
| row_radius | row corner radius in px |
| rootalias | alias as str |
| multi_row_selection          | bool             |
| other parameters of CTkScrollableFrame | see [Official Documentation](https://customtkinter.tomschimansky.com/documentation/widgets/scrollableframe) |

### Row Arguments

| argument | value |
| --- | --- |
| parent | parent of row, str or int |
| iid | unique id of row, str or int |
| text | string |
| icon | name of icon, see [icons](CTkTree\icons\icons.json) or [extensions](CTkTree\icons\extensions.json) |
| showchildren | bool |
| do_draw | bool |

