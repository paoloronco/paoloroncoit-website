"""Logical structure for the ReportLab CV, in drawing order across pages."""

from contextlib import contextmanager

from reportlab.pdfbase.pdfdoc import PDFArray, PDFDictionary, PDFName, PDFString, PDFtrue


class CVTags:
    def __init__(self, canvas):
        self.canvas = canvas
        self.doc = canvas._doc
        self.page = self.doc.thisPageRef()
        self.root = PDFDictionary({"Type": PDFName("StructTreeRoot"), "K": PDFArray([])})
        self.parent = self.root
        # Pages and annotations share the same parent-tree key space.
        self.content = PDFArray([])
        self.parents = [self.content]
        self.doc.Catalog.StructTreeRoot = self.root
        self.doc.Catalog.MarkInfo = PDFDictionary({"Marked": PDFtrue})

    @contextmanager
    def group(self, role):
        parent = self.parent
        node = PDFDictionary({
            "Type": PDFName("StructElem"), "S": PDFName(role),
            "P": self.doc.Reference(parent), "K": PDFArray([]),
        })
        if role != "Document":
            node["Pg"] = self.page
        parent["K"].sequence.append(self.doc.Reference(node))
        self.parent = node
        try:
            yield node
        finally:
            self.parent = parent

    @contextmanager
    def text(self, role="P"):
        with self.group(role) as node:
            mcid = len(self.content.sequence)
            self.content.sequence.append(self.doc.Reference(node))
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
            self.canvas.linkURL(url, rect, StructParent=len(self.parents), Contents=PDFString(label))
            self.parents.append(self.doc.Reference(self.parent))
            self.parent["K"].sequence.append(PDFDictionary({
                "Type": PDFName("OBJR"), "Obj": self.canvas._annotationrefs[-1], "Pg": self.page,
            }))

    def _end_page(self):
        self.canvas.showPage()
        page = self.doc.Pages.pages[-1]
        # ReportLab only serializes fields listed on the page object.
        page.__NoDefault__ = [*page.__NoDefault__, "StructParents", "Tabs"]
        page.StructParents = self.parents.index(self.content)
        page.Tabs = PDFName("S")

    def next_page(self):
        self._end_page()
        self.page = self.doc.thisPageRef()
        self.content = PDFArray([])
        self.parents.append(self.content)

    def finish(self):
        self._end_page()
        nums = [item for pair in enumerate(self.parents) for item in pair]
        self.root["ParentTree"] = self.doc.Reference(PDFDictionary({"Nums": PDFArray(nums)}))
        self.root["ParentTreeNextKey"] = len(self.parents)
