"""Run python scripts/test_cv.py with pypdf, pdfminer.six and Poppler's pdfinfo."""

import json
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from pdfminer.high_level import extract_text
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
DATA = json.loads((ROOT / "content/site/cv.json").read_text(encoding="utf-8"))


class TestCV(unittest.TestCase):
    def test_default_language(self):
        self.assertEqual((PUBLIC / "cv.pdf").read_bytes(), (PUBLIC / "cv-it.pdf").read_bytes())

    def test_reading_order(self):
        for lang in ("it", "en"):
            with self.subTest(lang=lang):
                path = PUBLIC / f"cv-{lang}.pdf"
                pdf = PdfReader(path, strict=True)
                self.assertEqual(len(pdf.pages), 1)
                page = pdf.pages[0]
                root = pdf.root_object
                self.assertEqual(root["/Lang"], lang)
                self.assertTrue(root["/MarkInfo"]["/Marked"])
                self.assertEqual(page["/Tabs"], "/S")
                for font in page["/Resources"]["/Font"].values():
                    self.assertIn("/ToUnicode", font.get_object())
                    self.assertIn("/FontFile2", font.get_object()["/FontDescriptor"])

                # Compare the tagged tree, the content stream and geometric extraction.
                tree = subprocess.check_output(
                    ["pdfinfo", "-struct-text", "-enc", "UTF-8", str(path)], encoding="utf-8"
                )
                tagged = " ".join(re.findall(r'^\s*"(.*)"$', tree, re.MULTILINE)).split()
                words = page.extract_text().split()
                self.assertEqual(words, tagged)
                self.assertEqual(words, extract_text(path).split())
                text = " ".join(words)
                self.assertTrue(text.startswith(DATA["profile"]["name"]))
                self.assertIn(DATA["profile"]["email"], text)
                def local(value):
                    return value[lang] if isinstance(value, dict) else value

                for job in DATA["experience"]:
                    org = local(job.get("pdfOrg", job["org"]))
                    date = local(job.get("pdfPeriod", job["period"]))
                    self.assertIn(f"{local(job['role'])} — {org} · {date} {local(job['description'])}", text)

                nums = root["/StructTreeRoot"]["/ParentTree"]["/Nums"]
                parents = dict(zip(nums[::2], nums[1::2]))
                self.assertIn(page["/StructParents"], parents)
                self.assertEqual(len(page["/Annots"]), 4 + len(DATA["certifications"]))
                certificates = []
                for ref in page["/Annots"]:
                    link = ref.get_object()
                    tag = parents[link["/StructParent"]].get_object()
                    self.assertEqual(tag["/S"], "/Link")
                    self.assertEqual(tag["/K"][1]["/Obj"].indirect_reference, ref)
                    url = urlsplit(link["/A"]["/URI"])
                    self.assertIn(url.scheme, ("http", "https", "mailto"))
                    if url.path.startswith("/certificati/"):
                        certificates.append(unquote(url.path.split("/")[-1]))
                self.assertEqual(certificates, [item["file"] for item in DATA["certifications"]])


if __name__ == "__main__":
    unittest.main()
