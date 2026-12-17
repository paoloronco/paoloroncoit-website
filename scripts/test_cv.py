"""Run python scripts/test_cv.py with pypdf, pdfminer.six, Pillow and Poppler."""

import io
import json
import re
import subprocess
import unittest
from math import ceil
from pathlib import Path
from urllib.parse import unquote, urlsplit

from pdfminer.high_level import extract_pages, extract_text
from pdfminer.layout import LTFigure, LTTextBox
from PIL import Image
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
DATA = json.loads((ROOT / "content/site/cv.json").read_text(encoding="utf-8"))


class TestCV(unittest.TestCase):
    def test_default_language(self):
        self.assertEqual((PUBLIC / "cv.pdf").read_bytes(), (PUBLIC / "cv-it.pdf").read_bytes())

    def test_print_margins(self):
        dpi = 300
        block = 16
        margin = ceil(10 * dpi / 25.4 / block)  # Keep content 10 mm from the edges.
        for lang in ("it", "en"):
            path = PUBLIC / f"cv-{lang}.pdf"
            color = subprocess.check_output(["pdftoppm", "-singlefile", "-r", "72", str(path)])
            with Image.open(io.BytesIO(color)) as page:
                self.assertEqual(page.getpixel((10, 10)), (249, 250, 251))
            for mode in ("-gray", "-mono"):
                with self.subTest(lang=lang, mode=mode):
                    raster = subprocess.check_output([
                        "pdftoppm", "-singlefile", "-r", str(dpi), mode,
                        str(path),
                    ])
                    with Image.open(io.BytesIO(raster)) as page:
                        # Average out monochrome dithering of the light page background.
                        size = (page.width // block, page.height // block)
                        gray = page.convert("L").resize(size, Image.Resampling.BOX)
                        ink = gray.point(lambda level: 255 if level < 220 else 0)
                        bounds = ink.getbbox()
                        self.assertIsNotNone(bounds)
                        left, top, right, bottom = bounds
                        self.assertGreaterEqual(min(left, top, ink.width - right, ink.height - bottom), margin)

    def test_profile_and_google_layout(self):
        for lang in ("it", "en"):
            with self.subTest(lang=lang):
                page = next(extract_pages(PUBLIC / f"cv-{lang}.pdf"))
                portrait = next(part for part in page if isinstance(part, LTFigure))
                lines = [line for box in page if isinstance(box, LTTextBox) for line in box]
                prototype = next(line for line in lines if "Amazon Bedrock" in line.get_text())
                self.assertIn("n8n", prototype.get_text())
                self.assertLess(prototype.x1, portrait.x0)

                google = next(line for line in lines if "Technical Support Fundamentals" in line.get_text())
                titles = [item["name"] for item in DATA["certifications"] if item["provider"] == "Google"]
                for title in titles:
                    self.assertIn(title[lang] if isinstance(title, dict) else title, google.get_text())

    def test_reading_order(self):
        for lang in ("it", "en"):
            with self.subTest(lang=lang):
                path = PUBLIC / f"cv-{lang}.pdf"
                pdf = PdfReader(path, strict=True)
                self.assertEqual(len(pdf.pages), 1)
                self.assertAlmostEqual(float(pdf.pages[0].mediabox.width), 595.28, places=2)
                self.assertAlmostEqual(float(pdf.pages[0].mediabox.height), 841.89, places=2)
                root = pdf.root_object
                self.assertEqual(root["/Lang"], lang)
                self.assertTrue(root["/MarkInfo"]["/Marked"])
                nums = root["/StructTreeRoot"]["/ParentTree"]["/Nums"]
                parents = dict(zip(nums[::2], nums[1::2]))
                for page in pdf.pages:
                    self.assertEqual(page["/Tabs"], "/S")
                    for font in page["/Resources"]["/Font"].values():
                        self.assertIn("/ToUnicode", font.get_object())
                        self.assertIn("/FontFile2", font.get_object()["/FontDescriptor"])
                    for ref in parents[page["/StructParents"]]:
                        self.assertEqual(ref.get_object()["/Pg"].indirect_reference, page.indirect_reference)

                # Compare the tagged tree, the content stream and geometric extraction.
                tree = subprocess.check_output(
                    ["pdfinfo", "-struct-text", "-enc", "UTF-8", str(path)], encoding="utf-8"
                )
                tagged = " ".join(re.findall(r'^\s*"(.*)"$', tree, re.MULTILINE)).split()
                words = " ".join(page.extract_text() for page in pdf.pages).split()
                self.assertEqual(words, tagged)
                self.assertEqual(words, extract_text(path).split())
                text = " ".join(words)
                self.assertTrue(text.startswith(DATA["profile"]["name"]))
                self.assertIn(" ".join(DATA["profile"]["summary"][lang].split()), text)
                self.assertIn(DATA["profile"]["email"], text)
                self.assertNotRegex(text, "[–—]")

                def local(value):
                    return value[lang] if isinstance(value, dict) else value

                for job in DATA["experience"]:
                    org = local(job.get("pdfOrg", job["org"]))
                    date = local(job["period"])
                    self.assertIn(f"{date} {local(job['role'])} · {org}", text)
                    self.assertNotIn(local(job["description"]), text)
                for skill in DATA["skills"]:
                    self.assertIn(f"{local(skill['title'])} {local(skill['description'])}", text)
                for course in DATA["education"]:
                    self.assertIn(f"{local(course['org'])} · {course['period']}", text)
                for language in DATA["languages"]:
                    self.assertIn(f"{local(language['name'])} {local(language['level'])}", text)

                links = [ref for page in pdf.pages for ref in page["/Annots"]]
                self.assertEqual(len(links), 4 + len(DATA["certifications"]))
                certificates = {}
                for ref in links:
                    link = ref.get_object()
                    tag = parents[link["/StructParent"]].get_object()
                    self.assertEqual(tag["/S"], "/Link")
                    self.assertEqual(tag["/K"][1]["/Obj"].indirect_reference, ref)
                    url = urlsplit(link["/A"]["/URI"])
                    self.assertIn(url.scheme, ("http", "https", "mailto"))
                    if url.path.startswith("/certificati/"):
                        certificates[unquote(url.path.split("/")[-1])] = link["/Contents"]
                self.assertEqual(certificates, {item["file"]: local(item["name"]) for item in DATA["certifications"]})


if __name__ == "__main__":
    unittest.main()
