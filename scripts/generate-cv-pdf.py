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
DATA = json.loads((ROOT / "content" / "site" / "cv.json").read_text(encoding="utf-8"))
PROFILE = DATA["profile"]
SITE = PROFILE["siteUrl"].rstrip("/")
LINKEDIN = PROFILE["linkedinUrl"]

W, H = A4
M = 32
RIGHT = W - M
NAVY = colors.HexColor("#11151f")
SKY = colors.HexColor("#b7d6ff")
BLUE = colors.HexColor("#215bb4")
TEXT = colors.HexColor("#182335")
MUTED = colors.HexColor("#415069")
BODY = 9.75
LEADING = 12.5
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


def cert_pdf_url(file_name: str) -> str:
    return f"{SITE}/certificati/{quote(file_name)}"


class Resume:
    """Baselines are measured from the top of each A4 page."""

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
        height = 153 + LEADING
        portrait = 96
        text_right = RIGHT - portrait - 12
        with self.tags.decoration():
            c.setFillColor(NAVY)
            c.rect(0, H - height, W, height, stroke=0, fill=1)
            c.drawImage(ImageReader(str(make_photo())), RIGHT - portrait, H - (height + portrait) / 2,
                        width=portrait, height=portrait, mask="auto")
        self.y = 31
        with self.tags.text("H1"):
            self.write(PROFILE["name"], size=23, color=colors.white, font=BOLD)
        self.y = 48
        with self.tags.text():
            self.write(self.local(PROFILE["role"]), size=11, color=SKY, font=BOLD)
        self.y = 54
        professional, personal = self.local(PROFILE["summary"]).split("\n\n")
        self.paragraph(professional, text_right, colors.white)
        self.y += 6
        # Start the prototype sentence on a fresh line in both languages.
        self.paragraph(personal.replace(". ", ".\n", 1), text_right, colors.white)
        if self.y > height - 30:
            raise ValueError("CV summary too long for the header")

        self.y = height - 13
        with self.tags.group("P"):
            x = M
            for key, url in [("email", "mailto:" + PROFILE["email"]),
                             ("siteLabel", SITE), ("linkedinLabel", LINKEDIN)]:
                x = self.linked(PROFILE[key], url, x, SKY) + 15
            with self.tags.text("Span"):
                self.write(self.local(PROFILE["location"]), x, color=colors.white)
        self.y = height

    def heading(self, it, en, skills_link=False, inline=False):
        self.y += 24 if inline else 22
        with self.tags.text("H2"):
            end = self.write(tr(self.lang, it, en), size=12.5, font=BOLD, color=BLUE)
        if inline:
            return end + 12
        if skills_link:
            with self.tags.group("P"):
                self.linked(PROFILE["siteLabel"] + "/skills", SITE + "/skills/", end + 14)
        self.y += 17

    def subject(self, value):
        with self.tags.text("H3"):
            return self.write(value, size=10, font=BOLD)

    def paragraph(self, value, limit=RIGHT, color=MUTED, x=M):
        with self.tags.text():
            for line in simpleSplit(value, REGULAR, BODY, limit - x):
                self.y += LEADING
                # Preserve word boundaries when a reader joins marked text runs.
                self.write(line + " ", x, color=color, limit=limit + stringWidth(" ", REGULAR, BODY))

    def experience(self):
        self.heading("Esperienza professionale", "Professional experience")
        jobs = DATA["experience"]
        # A hanging indent keeps each description aligned beneath its role.
        role_x = M + max(stringWidth(self.local(job["period"]), REGULAR, BODY) for job in jobs) + 12
        for i, job in enumerate(jobs):
            if i:
                self.y += 18
            with self.tags.group("Div"):
                with self.tags.text("H3"):
                    self.write(self.local(job["period"]) + "  ", color=BLUE)
                    end = self.write(self.local(job["role"]), role_x, size=10, font=BOLD)
                with self.tags.text():
                    self.write(" · " + self.local(job.get("pdfOrg", job["org"])), end)
                self.paragraph(self.local(job["description"]), x=role_x)

    def skills(self):
        self.heading("Competenze tecniche", "Technical skills", skills_link=True)
        for i, skill in enumerate(DATA["skills"]):
            if i:
                self.y += 16
            with self.tags.group("Div"):
                self.subject(self.local(skill["title"]))
                self.paragraph(self.local(skill["description"]))

    def education(self):
        self.heading("Formazione", "Education")
        for i, item in enumerate(DATA["education"]):
            if i:
                self.y += 16
            kind, title = self.local(item["type"]), self.local(item["title"])
            if self.lang == "en":
                label = f"{title} {kind}" if kind == "Course" else f"{kind} in {title}"
            else:
                label = f"{kind} di {title}" if kind == "Corso" else f"{kind} in {title}"
            with self.tags.group("Div"):
                self.subject(label)
                self.y += LEADING
                with self.tags.text():
                    end = self.write(self.local(item["org"]))
                    self.write("  ·  " + item["period"], end, color=BLUE)

    def languages(self):
        x = self.heading("Lingue", "Languages", inline=True)
        with self.tags.text():
            for item in DATA["languages"]:
                x = self.write(self.local(item["name"]), x, font=BOLD)
                x = self.write("  " + self.local(item["level"]) + " ", x, color=MUTED) + 18

    def certifications(self):
        self.heading("Certificazioni e corsi", "Certifications and training")
        by_provider = {}
        for cert in DATA["certifications"]:
            by_provider.setdefault(cert["provider"], []).append(cert)
        for i, (provider, items) in enumerate(by_provider.items()):
            if i:
                self.y += 13.5
            with self.tags.group("Div"):
                first_title = self.subject(provider) + 8
                x = first_title
                with self.tags.group("P"):
                    for j, cert in enumerate(items):
                        title = self.local(cert["name"])
                        if j:
                            separator = "  ·  "
                            if x + stringWidth(separator + title, REGULAR, BODY) > RIGHT:
                                self.y += LEADING
                                x = first_title
                            else:
                                with self.tags.text("Span"):
                                    x = self.write(separator, x, color=MUTED)
                        x = self.linked(title, cert_pdf_url(cert["file"]), x)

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
