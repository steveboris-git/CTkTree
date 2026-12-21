import customtkinter as CTk
from pathlib import Path
import json
from tkinter import font as TkFont
import threading


def _apply_appearance_mode(color):  # from Original CTk
    if isinstance(color, (tuple, list)):
        return color[CTk.AppearanceModeTracker.appearance_mode]
    else:
        return color


def _get_icons():
    icons = {}
    with open(Path(__file__).parent / "icons" / "icons.json") as f:
        content = json.load(f)
        for icon in content:
            icons[icon.lower()] = content[icon]
        return icons


def _get_extensions():
    extensions = {}
    with open(Path(__file__).parent / "icons" / "extensions.json") as f:
        file = json.load(f)
        for ext, icondef in file["fileExtensions"].items():
            ext = ext.lower()
            icon = file["iconDefinitions"][icondef]
            font = file["fonts"][icon["fontId"]]
            char = icon["fontCharacter"].replace("\\", "\\u").encode().decode("unicode_escape")
            if "fontColor" in icon:
                text_color = icon["fontColor"]
            else:
                text_color = _apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])

            extensions[ext] = {"font": font, "char": char, "text_color": text_color}
    return extensions


def _get_fonts():
    fonts = (Path(__file__).parent / "icons").glob("*.otf")
    iconfonts: dict[str, CTk.CTkFont] = {}
    for font in fonts:
        CTk.FontManager.load_font(font.as_posix())
    for font in ["devopicons", "mfixx", "file-icons", "fontawesome", "octicons"]:
        iconfonts[font] = CTk.CTkFont(font, 15)
    return iconfonts


ICONS: dict[str, dict[str, str]] = _get_icons()
EXTENSIONS: dict[str, dict[str, str]] = _get_extensions()
FONTS: dict[str, CTk.CTkFont] | None = None


def translate_icon(icon: str):
    global FONTS
    icon = icon.lower()
    if FONTS is None:
        FONTS = _get_fonts()
    if icon in EXTENSIONS:
        font = EXTENSIONS[icon]["font"]
        char = EXTENSIONS[icon]["char"]
        text_color = EXTENSIONS[icon]["text_color"]
    elif icon in ICONS:
        font = ICONS[icon]["font"]
        char = ICONS[icon]["char"]
        text_color = _apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
    else:
        font = "octicons"
        char = "\uf011"
        text_color = _apply_appearance_mode(CTk.ThemeManager.theme["CTkLabel"]["text_color"])
    return {"font": FONTS[font], "text": char, "fill": text_color}
