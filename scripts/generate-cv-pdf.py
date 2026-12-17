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
M = 38
RIGHT = W - M
NAVY = colors.HexColor("#11151f")
SKY = colors.HexColor("#b7d6ff")
BLUE = colors.HexColor("#215bb4")
TEXT = colors.HexColor("#182335")
MUTED = colors.HexColor("#415069")
BODY = 10.5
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
        with self.tags.decoration():
            c.setFillColor(NAVY)
            c.rect(0, H - 192, W, 192, stroke=0, fill=1)
            c.drawImage(ImageReader(str(make_photo())), RIGHT - 104, H - 117,
                        width=104, height=104, mask="auto")
        self.y = 40
        with self.tags.text("H1"):
            self.write(PROFILE["name"], size=26, color=colors.white, font=BOLD)
        self.y = 62
        with self.tags.text():
            self.write(self.local(PROFILE["role"]), size=12, color=SKY, font=BOLD)
        self.y = 68
        professional, personal = self.local(PROFILE["summary"]).split("\n\n")
        self.paragraph(professional, RIGHT - 118, 14.5, colors.white)
        # The second paragraph spans the full width below the portrait.
        self.y = max(self.y + 8, 119)
        self.paragraph(personal, RIGHT, 14.5, colors.white)
        if self.y > 153:
            raise ValueError("CV summary too long for the header")

        self.y = 171
        with self.tags.group("P"):
            x = M
            for key, url in [("email", "mailto:" + PROFILE["email"]),
                             ("siteLabel", SITE), ("linkedinLabel", LINKEDIN)]:
                x = self.linked(PROFILE[key], url, x, SKY) + 15
            with self.tags.text("Span"):
                self.write(self.local(PROFILE["location"]), x, color=colors.white)
        self.y = 192

    def heading(self, it, en, skills_link=False):
        self.y += 33
        with self.tags.text("H2"):
            end = self.write(tr(self.lang, it, en), size=15, font=BOLD, color=BLUE)
        if skills_link:
            with self.tags.group("P"):
                self.linked(PROFILE["siteLabel"] + "/skills", SITE + "/skills/", end + 14)
        self.y += 25

    def subject(self, value):
        with self.tags.text("H3"):
            self.write(value, size=11.5, font=BOLD)

    def paragraph(self, value, limit=RIGHT, leading=16, color=MUTED):
        with self.tags.text():
            for line in simpleSplit(value, REGULAR, BODY, limit - M):
                self.y += leading
                # Preserve word boundaries when a reader joins marked text runs.
                self.write(line + " ", color=color, limit=limit + stringWidth(" ", REGULAR, BODY))

    def dated_entry(self, title, org, period, description=None):
        with self.tags.group("Div"):
            self.subject(title)
            self.y += 16
            with self.tags.text():
                x = self.write(org)
                self.write("  ·  " + period, x, color=BLUE)
            if description:
                self.paragraph(description)

    def experience(self):
        self.heading("Esperienza professionale", "Professional experience")
        for i, job in enumerate(DATA["experience"]):
            if i:
                self.y += 26
            self.dated_entry(
                self.local(job["role"]), self.local(job.get("pdfOrg", job["org"])),
                self.local(job["period"]), self.local(job["description"]),
            )

    def skills(self):
        self.heading("Competenze tecniche", "Technical skills", skills_link=True)
        for i, skill in enumerate(DATA["skills"]):
            if i:
                self.y += 24
            with self.tags.group("Div"):
                self.subject(self.local(skill["title"]))
                self.paragraph(self.local(skill["description"]))

    def education(self):
        self.heading("Formazione", "Education")
        for i, item in enumerate(DATA["education"]):
            if i:
                self.y += 28
            kind, title = self.local(item["type"]), self.local(item["title"])
            if self.lang == "en":
                label = f"{title} {kind}" if kind == "Course" else f"{kind} in {title}"
            else:
                label = f"{kind} di {title}" if kind == "Corso" else f"{kind} in {title}"
            self.dated_entry(label, self.local(item["org"]), item["period"])

    def languages(self):
        self.heading("Lingue", "Languages")
        with self.tags.text():
            x = M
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
                self.y += 25
            with self.tags.group("Div"):
                self.subject(provider)
                with self.tags.group("L"):
                    for cert in items:
                        self.y += 17
                        title = self.local(cert["name"])
                        with self.tags.group("LI"), self.tags.group("LBody"):
                            self.linked(title, cert_pdf_url(cert["file"]), M)

    def render(self):
        with self.tags.group("Document"):
            self.header()
            for section in (self.experience, self.skills, self.languages):
                with self.tags.group("Sect"):
                    section()
            self.tags.next_page()
            self.y = 13
            for section in (self.education, self.certifications):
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
