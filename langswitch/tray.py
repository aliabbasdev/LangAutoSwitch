"""The system tray icon and its context menu."""
import pystray
from PIL import Image, ImageDraw, ImageFont

from . import theme

_PRIMARY_RGBA = (67, 97, 238, 255)  # matches theme.PRIMARY


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """Tries a few common bold system fonts before falling back to the PIL default."""
    for name in ("seguisb.ttf", "segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _generate_icon_image() -> Image.Image:
    """Renders the icon at 4x resolution then downsamples it, for crisp anti-aliased edges."""
    scale = 4
    size = 64 * scale
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    margin = 3 * scale
    draw.rounded_rectangle(
        (margin, margin, size - margin, size - margin),
        radius=18 * scale,
        fill=_PRIMARY_RGBA,
    )

    font = _load_font(30 * scale)
    text = "Aa"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((size - text_w) / 2 - bbox[0], (size - text_h) / 2 - bbox[1]),
        text,
        fill=(255, 255, 255, 255),
        font=font,
    )

    return img.resize((64, 64), Image.LANCZOS)


def build_tray_icon(on_open_settings, on_quit) -> pystray.Icon:
    menu = pystray.Menu(
        pystray.MenuItem("Settings", lambda: on_open_settings(), default=True),
        pystray.MenuItem("Exit", lambda: on_quit()),
    )
    return pystray.Icon(
        "LangAutoSwitch", _generate_icon_image(), "LangAutoSwitch", menu
    )
