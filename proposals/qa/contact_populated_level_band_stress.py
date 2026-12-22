"""Make lossless two-page contact sheets for internal visual inspection."""

from pathlib import Path
import pyvips as vips
from html import escape


ROOT = Path(__file__).resolve().parent / "template_populated_stress"


def main() -> None:
    for product in ("SalINTEL", "SalTHIRA", "SalOPS", "SalCAPA"):
        folder = ROOT / f"render_final_{product}"
        pages = sorted(folder.glob("page-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        for offset in range(0, len(pages), 2):
            pair = pages[offset:offset + 2]
            images = [vips.Image.new_from_file(str(path)).colourspace("srgb").extract_band(0, n=3) for path in pair]
            width = sum(image.width for image in images) + 40 * (len(images) + 1)
            height = max(image.height for image in images) + 70
            canvas = vips.Image.black(width,height,bands=3).new_from_image([184]*3)
            x = 40
            for path, image in zip(pair, images):
                canvas = canvas.draw_mask([0]*3, vips.Image.text(escape(f"{product} {path.stem}")), x, 14)
                canvas = canvas.insert(image, x, 50)
                x += image.width + 40
            target = folder / f"contact-{offset // 2 + 1:02d}.png"
            canvas.write_to_file(str(target))
            print(target)


if __name__ == "__main__":
    main()
