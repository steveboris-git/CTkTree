import customtkinter as CTk
from pathlib import Path
import json
import threading


def _apply_appearance_mode(color):  # from Original CTk
    if isinstance(color, (tuple, list)):
        return color[CTk.AppearanceModeTracker.appearance_mode]
    else:
        return color


def _get_icons():
    with open(Path(__file__).parent / "icons" / "icons.json") as f:
        return json.load(f)


def _get_extensions():
    extensions = {}
    with open(Path(__file__).parent / "icons" / "extensions.json") as f:
        file = json.load(f)
        for ext, icondef in file["fileExtensions"].items():
            icon = file["iconDefinitions"][icondef]
            font = file["fonts"][icon["fontId"]]
            char = icon["fontCharacter"].replace("\\", "\\u").encode().decode("unicode_escape")
            if "fontColor" in icon:
                text_color = icon["fontColor"]
            else:
                text_color = _apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])

            extensions[ext] = {"font": font, "char": char, "text_color": text_color}
    return extensions


ICONS: dict[str, dict[str, str]] = _get_icons()
EXTENSIONS: dict[str, dict[str, str]] = _get_extensions()

fonts = (Path(__file__).parent / "icons").glob("*.otf")
for font in fonts:
    CTk.FontManager.load_font(font.as_posix())

def translate_icon(icon: str, size: int = 20):
    if icon in EXTENSIONS:
        font = EXTENSIONS[icon]["font"]
        char = EXTENSIONS[icon]["char"]
        text_color = EXTENSIONS[icon]["text_color"]
    else:
        font = ICONS[icon]["font"]
        char = ICONS[icon]["char"]
        text_color = _apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
    font = CTk.CTkFont(font, size=size)
    return {"font": font, "text": char, "fill": text_color}
