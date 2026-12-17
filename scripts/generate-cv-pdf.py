from __future__ import annotations

from pathlib import Path
from shutil import copyfile
from urllib.parse import quote
import json

from PIL import Image, ImageDraw
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase.pdfmetrics import registerFont, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from cv_tags import CVTags


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TMP = ROOT / "tmp" / "pdfs"
PHOTO = PUBLIC / "paolo.png"
LOGOS = PUBLIC / "logos"
DATA = json.loads((ROOT / "content" / "site" / "cv.json").read_text(encoding="utf-8"))
PROFILE = DATA["profile"]
SITE = PROFILE["siteUrl"].rstrip("/")
LINKEDIN = PROFILE["linkedinUrl"]

W, H = A4
M = 30
RIGHT = W - M
NAVY = colors.HexColor("#11151f")
SKY = colors.HexColor("#b7d6ff")
BLUE = colors.HexColor("#215bb4")
TEXT = colors.HexColor("#182335")
MUTED = colors.HexColor("#415069")
BODY = 9.5
REGULAR, BOLD = "Vera", "VeraBold"
# Both fonts ship with ReportLab. Embedded subsets include Unicode mappings.
registerFont(TTFont(REGULAR, "Vera.ttf"))
registerFont(TTFont(BOLD, "VeraBd.ttf"))


def tr(lang: str, it: str, en: str) -> str:
    return en if lang == "en" else it


def pick(value, lang: str) -> str:
    if isinstance(value, dict):
        return str(value.get(lang) or value.get("it") or value.get("en") or "")
    return str(value)


def make_photo() -> Path:
    TMP.mkdir(parents=True, exist_ok=True)
    target = TMP / "paolo-cv-photo.png"
    src = Image.open(PHOTO).convert("RGBA")
    side = min(src.size)
    left = (src.width - side) // 2
    top = (src.height - side) // 2
    src = src.crop((left, top, left + side, top + side)).resize((520, 520), Image.LANCZOS)

    mask = Image.new("L", src.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, src.width, src.height), fill=255)

    bg = Image.new("RGBA", src.size, (17, 21, 31, 255))
    bg.alpha_composite(src)
    bg.putalpha(mask)
    target.parent.mkdir(parents=True, exist_ok=True)
    bg.save(target)
    return target


def muted_logo(path: Path) -> Path:
    TMP.mkdir(parents=True, exist_ok=True)
    target = TMP / f"muted-{path.stem}.png"
    if target.exists() and target.stat().st_mtime >= path.stat().st_mtime:
        return target

    img = Image.open(path).convert("RGBA")
    alpha = img.getchannel("A")
    rgb = img.convert("RGB")
    src = rgb.load()
    if alpha.getextrema() == (255, 255):
        alpha = Image.new("L", img.size, 0)
        dst = alpha.load()
        for yy in range(img.height):
            for xx in range(img.width):
                r, g, b = src[xx, yy]
                distance_from_white = max(0, 255 - min(r, g, b))
                dst[xx, yy] = 0 if distance_from_white < 18 else min(150, int(distance_from_white * 0.62))
    else:
        src_alpha = alpha.load()
        alpha = Image.new("L", img.size, 0)
        dst = alpha.load()
        for yy in range(img.height):
            for xx in range(img.width):
                r, g, b = src[xx, yy]
                if r > 238 and g > 238 and b > 238:
                    dst[xx, yy] = 0
                else:
                    dst[xx, yy] = int(src_alpha[xx, yy] * 0.5)

    out = Image.new("RGBA", img.size, (74, 84, 104, 0))
    out.putalpha(alpha)
    out.save(target)
    return target


def logo_path(provider: str) -> Path | None:
    key = {
        "CompTIA": "comptia",
        "Google Cloud": "googlecloud",
        "Google": "google",
        "AWS": "aws",
        "Splunk": "splunk",
        "Cisco": "cisco",
        "IBM": "ibm",
        "Intel": "intel",
        "EC-Council": "ec-council",
    }.get(provider)
    if not key:
        return None
    path = LOGOS / f"{key}.png"
    return path if path.exists() else None


def draw_logo(c: canvas.Canvas, provider: str, x: float, y: float, max_w: float, max_h: float) -> None:
    path = logo_path(provider)
    if not path:
        return
    logo = muted_logo(path)
    with Image.open(logo) as img:
        iw, ih = img.size
    scale = min(max_w / iw, max_h / ih)
    w = iw * scale
    h = ih * scale
    c.drawImage(ImageReader(str(logo)), x + (max_w - w) / 2, y + (max_h - h) / 2, width=w, height=h, mask="auto")


def cert_pdf_url(file_name: str) -> str:
    return f"{SITE}/certificati/{quote(file_name)}"


class Resume:
    """One linear flow. Baselines are measured from the top of the A4 page."""

    def __init__(self, c: canvas.Canvas, lang: str):
        self.c = c
        self.lang = lang
        self.tags = CVTags(c)
        self.y = 0

    def local(self, value):
        return pick(value, self.lang)

    def write(self, value, x=M, size=BODY, color=TEXT, font=REGULAR, limit=RIGHT):
        end = x + stringWidth(value, font, size)
        if end > limit + 0.1 or self.y > H - 15:
            raise ValueError(f"CV {self.lang}: text outside available space: {value}")
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        self.c.drawString(x, H - self.y, value)
        return end

    def linked(self, label, url, x, color=BLUE):
        end = x + stringWidth(label, REGULAR, BODY)
        with self.tags.link(url, (x, H - self.y - 2, end, H - self.y + BODY), label):
            return self.write(label, x, color=color)

    def header(self):
        c = self.c
        with self.tags.decoration():
            c.setFillColor(NAVY)
            c.rect(0, H - 132, W, 132, stroke=0, fill=1)
            c.setFillColor(colors.HexColor("#619eff"))
            c.rect(M, H - 4, 105, 4, stroke=0, fill=1)
            c.drawImage(ImageReader(str(make_photo())), RIGHT - 100, H - 108,
                        width=100, height=100, mask="auto")
        self.y = 34
        with self.tags.text("H1"):
            self.write(PROFILE["name"], size=25, color=colors.white, font=BOLD)
        self.y = 51
        with self.tags.text():
            self.write(self.local(PROFILE["role"]), size=11, color=SKY, font=BOLD)
        self.y = 57
        with self.tags.text():
            lines = simpleSplit(self.local(PROFILE["summary"]), REGULAR, BODY, RIGHT - M - 110)
            for line in lines:
                self.y += 12
                # Preserve word boundaries when a reader joins marked text runs.
                self.write(line + " ", color=colors.white, limit=RIGHT - 106)
        if self.y > 99:
            raise ValueError("CV summary too long for the header")

        self.y = 117
        with self.tags.group("P"):
            x = M
            for key, url in [("email", "mailto:" + PROFILE["email"]),
                             ("siteLabel", SITE), ("linkedinLabel", LINKEDIN)]:
                x = self.linked(PROFILE[key], url, x, SKY) + 12
            with self.tags.text("Span"):
                self.write(self.local(PROFILE["location"]), x, color=colors.white)
        self.y = 132

    def heading(self, it, en, skills_link=False):
        self.y += 21
        with self.tags.text("H2"):
            end = self.write(tr(self.lang, it, en).upper(), size=11, font=BOLD, color=BLUE)
        if skills_link:
            label = PROFILE["siteLabel"] + "/skills"
            with self.tags.group("P"):
                end = self.linked(label, SITE + "/skills/", end + 10)
        with self.tags.decoration():
            self.c.setLineWidth(0.65)
            self.c.setStrokeColor(colors.HexColor("#cfdbee"))
            self.c.line(end + 12, H - self.y + 4, RIGHT, H - self.y + 4)
        self.y += 17

    def dated_entry(self, title, detail, period, description):
        with self.tags.group("Div"):
            with self.tags.text("H3"):
                x = self.write(title, size=10, font=BOLD)
                x = self.write("  —  " + detail, x)
            with self.tags.text():
                self.write("  ·  " + period, x, color=BLUE)
            self.y += 12
            with self.tags.text():
                self.write(description, color=MUTED)

    def experience(self):
        self.heading("Esperienza professionale", "Professional experience")
        for i, job in enumerate(DATA["experience"]):
            if i:
                self.y += 18
            self.dated_entry(
                self.local(job["role"]), self.local(job.get("pdfOrg", job["org"])),
                self.local(job.get("pdfPeriod", job["period"])), self.local(job["description"]),
            )

    def skills(self):
        self.heading("Competenze tecniche", "Technical skills", skills_link=True)
        rows = [(item["title"], self.local(item["description"])) for item in DATA["focus"]]
        for group in DATA["skills"]:
            tools = [tool for row in group["rows"] for tool in row]
            rows.append((group["name"], ", ".join(tools)))
        for i, (label, detail) in enumerate(rows):
            if i:
                self.y += 12.5
            with self.tags.text():
                x = self.write(label, font=BOLD)
                self.write("  —  " + detail, x, color=MUTED)

    def education(self):
        self.heading("Formazione", "Education")
        for i, item in enumerate(DATA["education"]):
            if i:
                self.y += 15
            self.dated_entry(self.local(item["type"]), self.local(item["title"]),
                             item["period"], self.local(item["org"]))

    def languages(self):
        self.heading("Lingue", "Languages")
        with self.tags.text():
            x = M
            for item in DATA["languages"]:
                x = self.write(self.local(item["name"]), x, font=BOLD)
                x = self.write("  —  " + self.local(item["level"]) + " ", x, color=MUTED) + 10

    def certifications(self):
        self.heading("Certificazioni e formazione", "Certifications and training")
        with self.tags.group("L"):
            for i, item in enumerate(DATA["certifications"]):
                if i:
                    self.y += 12
                provider = item["provider"]
                title = self.local(item["name"])
                with self.tags.decoration():
                    if i % 2 == 0:
                        self.c.setFillColor(colors.HexColor("#f3f6fb"))
                        self.c.rect(M - 5, H - self.y - 2.5, RIGHT - M + 10, 12, stroke=0, fill=1)
                    draw_logo(self.c, provider, RIGHT - 44, H - self.y - 1, 44, 9)
                rect = (M, H - self.y - 2.5, RIGHT, H - self.y + 9.5)
                with self.tags.group("LI"), self.tags.group("LBody"):
                    with self.tags.link(cert_pdf_url(item["file"]), rect, f"{provider} — {title}"):
                        x = self.write(provider, font=BOLD)
                        self.write("  —  " + title, x, limit=RIGHT - 50)

    def render(self):
        with self.tags.group("Document"):
            self.header()
            for section in (self.experience, self.skills, self.education, self.languages, self.certifications):
                with self.tags.group("Sect"):
                    section()
        self.tags.finish()


def generate(lang: str, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output), pagesize=A4, pdfVersion=(1, 7), lang=lang,
                      initialFontName=REGULAR)
    c.setCreator("paoloronco.it")
    c.setSubject(tr(lang, "Curriculum professionale", "Professional resume"))
    c.setTitle(f"Paolo Ronco - CV {lang.upper()}")
    c.setAuthor("Paolo Ronco")
    Resume(c, lang).render()
    c.save()


def main() -> None:
    it = PUBLIC / "cv-it.pdf"
    en = PUBLIC / "cv-en.pdf"
    generate("it", it)
    generate("en", en)
    copyfile(it, PUBLIC / "cv.pdf")
    print(it)
    print(en)
    print(PUBLIC / "cv.pdf")


if __name__ == "__main__":
    main()
