"""Logical structure for the one-page ReportLab CV, in drawing order."""

from contextlib import contextmanager

from reportlab.pdfbase.pdfdoc import PDFArray, PDFDictionary, PDFName, PDFString, PDFtrue


class CVTags:
    def __init__(self, canvas):
        self.canvas = canvas
        self.doc = canvas._doc
        self.page = self.doc.thisPageRef()
        self.root = PDFDictionary({"Type": PDFName("StructTreeRoot"), "K": PDFArray([])})
        self.parent = self.root
        self.content = []
        self.links = []
        self.doc.Catalog.StructTreeRoot = self.root
        self.doc.Catalog.MarkInfo = PDFDictionary({"Marked": PDFtrue})

    @contextmanager
    def group(self, role):
        parent = self.parent
        node = PDFDictionary({
            "Type": PDFName("StructElem"), "S": PDFName(role), "Pg": self.page,
            "P": self.doc.Reference(parent), "K": PDFArray([]),
        })
        parent["K"].sequence.append(self.doc.Reference(node))
        self.parent = node
        try:
            yield node
        finally:
            self.parent = parent

    @contextmanager
    def text(self, role="P"):
        with self.group(role) as node:
            mcid = len(self.content)
            self.content.append(self.doc.Reference(node))
            node["K"].sequence.append(mcid)
            self.canvas.addLiteral(f"/{role} <</MCID {mcid}>> BDC")
            yield
            self.canvas.addLiteral("EMC")

    @contextmanager
    def decoration(self):
        self.canvas.addLiteral("/Artifact BMC")
        yield
        self.canvas.addLiteral("EMC")

    @contextmanager
    def link(self, url, rect, label):
        with self.text("Link"):
            yield
            # A Link owns both its visible text and the clickable annotation.
            self.links.append(self.doc.Reference(self.parent))
            self.canvas.linkURL(url, rect, StructParent=len(self.links), Contents=PDFString(label))
            self.parent["K"].sequence.append(PDFDictionary({
                "Type": PDFName("OBJR"), "Obj": self.canvas._annotationrefs[-1], "Pg": self.page,
            }))

    def finish(self):
        # Parent tree key 0 maps page MCIDs. Keys 1..n map link annotations.
        nums = [0, PDFArray(self.content)]
        for key, link in enumerate(self.links, 1):
            nums.extend([key, link])
        self.root["ParentTree"] = self.doc.Reference(PDFDictionary({"Nums": PDFArray(nums)}))
        self.root["ParentTreeNextKey"] = len(self.links) + 1
        self.canvas.showPage()
        page = self.doc.Pages.pages[0]
        # ReportLab only serializes fields listed on the page object.
        page.__NoDefault__ = [*page.__NoDefault__, "StructParents", "Tabs"]
        page.StructParents = 0
        page.Tabs = PDFName("S")
