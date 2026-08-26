import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


REPOSITORY = Path(__file__).resolve().parents[2]
ROOT = Path(os.environ.get("SQRCD_V13_QA_ROOT", REPOSITORY / "qa"))


def page_number(path: Path) -> int:
    return int(path.stem.split("-")[-1])


def build(source: Path, output: Path, prefix: str) -> None:
    pages = sorted(source.glob("page-*.png"), key=page_number)
    output.mkdir(parents=True, exist_ok=True)
    for start in range(0, len(pages), 2):
        selected = pages[start : start + 2]
        opened = [Image.open(path).convert("RGB") for path in selected]
        width = max(image.width for image in opened)
        label_height = 42
        height = sum(image.height + label_height for image in opened) + 18 * (len(opened) + 1)
        canvas = Image.new("RGB", (width + 36, height), "#DDDDDD")
        draw = ImageDraw.Draw(canvas)
        y = 18
        for path, image in zip(selected, opened):
            x = (canvas.width - image.width) // 2
            draw.text((x + 8, y + 8), f"{prefix} page {page_number(path)}", fill="black")
            y += label_height
            canvas.paste(ImageOps.expand(image, border=1, fill="black"), (x, y))
            y += image.height + 18
        first = page_number(selected[0])
        last = page_number(selected[-1])
        canvas.save(output / f"{prefix}_{first:02d}-{last:02d}.png")


build(ROOT / "main_render", ROOT / "main_contact", "main")
build(ROOT / "supp_render", ROOT / "supp_contact", "supp")
build(ROOT / "cover_render", ROOT / "cover_contact", "cover")
build(ROOT / "guide_render", ROOT / "guide_contact", "guide")
build(ROOT / "main_render_final", ROOT / "main_contact_final", "main")
build(ROOT / "supp_render_final", ROOT / "supp_contact_final", "supp")
build(ROOT / "cover_render_final", ROOT / "cover_contact_final", "cover")
build(ROOT / "guide_render_final", ROOT / "guide_contact_final", "guide")
build(ROOT / "main_render_final4", ROOT / "main_contact_final4", "main")
build(ROOT / "supp_render_final4", ROOT / "supp_contact_final4", "supp")
