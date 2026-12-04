"""Import the owner's Draw.io stack without rearranging its nodes or labels."""

import argparse
import base64
import hashlib
import json
import re
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/design-references/Tech-Stack-fixed.drawio"
OUTPUT = ROOT / "src/data/tech-stack.json"
PAGE = "Stack editabile"

# These two loose ends are visible in the supplied drawing. Existing attached
# ends always take precedence if the owner subsequently corrects the source.
LOOSE_ENDS = {
    "e12": {"source": "n8"},  # 3D Modeling -> NVIDIA
    "oDDsaFRL9bDpp3HCWGr5-14": {"target": "n19"},  # Proxmox -> Splunk
}


def style(cell):
    return dict(item.split("=", 1) for item in cell.get("style", "").split(";") if "=" in item)


def build_data():
    source_bytes = SOURCE.read_bytes()
    document = ET.fromstring(source_bytes)
    page = next(item for item in document.findall("diagram") if item.get("name") == PAGE)
    if len(page):
        model = page[0]
    else:
        decoded = zlib.decompress(base64.b64decode(page.text), -15).decode("utf-8")
        model = ET.fromstring(urllib.parse.unquote(decoded))
    cells = {cell.get("id"): cell for cell in model.iter("mxCell")}
    groups = {key: cell for key, cell in cells.items() if cell.get("style") == "group;" and cell.get("parent") == "1"}

    def box(cell_id):
        cell = cells[cell_id]
        geometry = cell.find("mxGeometry")
        x, y = float(geometry.get("x", 0)), float(geometry.get("y", 0))
        parent = cell.get("parent")
        if parent not in (None, "0", "1"):
            parent_x, parent_y, _, _ = box(parent)
            x, y = x + parent_x, y + parent_y
        return x, y, float(geometry.get("width", 0)), float(geometry.get("height", 0))

    # Some labels were deliberately detached and placed elsewhere on the page.
    # Their original cell IDs identify their owner; proximity is never used.
    label_owners = {}
    labels = {}
    for cell_id, cell in cells.items():
        if not cell.get("value") or cell.get("vertex") != "1":
            continue
        owner = cell.get("parent")
        if owner not in groups:
            original_label = re.fullmatch(r"(n\d+)label", cell_id)
            if original_label:
                owner = original_label.group(1)
            else:
                prefix, suffix = cell_id.rsplit("-", 1)
                owner = f"{prefix}-{int(suffix) - 5}"
        if owner not in groups or owner in labels:
            raise ValueError(f"Unresolved or duplicate label: {cell_id}")
        label_owners[cell_id] = owner
        labels[owner] = cell
    if labels.keys() != groups.keys():
        raise ValueError("Every stack node must have exactly one label")

    nodes = []
    for owner in groups:
        label = labels[owner]
        label_style = style(label)
        if label_style.get("fontFamily") != "Courier New" or label_style.get("fontSize") != "23":
            raise ValueError(f"Review changed typography before importing {owner}")
        x, y, width, height = box(owner)
        if width != 30 or height != 30:
            raise ValueError(f"Review changed node dimensions before importing {owner}")
        dot = next(cell for cell in cells.values() if cell.get("parent") == owner and style(cell).get("opacity") == "100")
        label_x, label_y, label_width, label_height = box(label.get("id"))
        align = label_style.get("align", "center")
        label_x += label_width if align == "right" else 0 if align == "left" else label_width / 2
        nodes.append({
            "id": owner,
            "label": label.get("value"),
            "x": x + width / 2,
            "y": y + height / 2,
            "color": style(dot)["fillColor"],
            "labelX": label_x,
            "labelY": label_y + label_height / 2,
            "labelAnchor": {"left": "start", "center": "middle", "right": "end"}[align],
        })

    def owner_of(cell_id):
        if cell_id in label_owners:
            return label_owners[cell_id]
        while cell_id and cell_id not in groups:
            cell_id = cells[cell_id].get("parent")
        return cell_id

    edges, internal_edges, repaired_ends, straightened_edges = [], [], [], []
    connections = set()
    for cell_id, cell in cells.items():
        if cell.get("edge") != "1":
            continue
        ends = {}
        for end in ("source", "target"):
            attached = cell.get(end)
            if not attached:
                attached = LOOSE_ENDS.get(cell_id, {}).get(end)
                if attached:
                    repaired_ends.append({"edge": cell_id, "end": end, "node": attached})
            ends[end] = owner_of(attached)
        a, b = ends["source"], ends["target"]
        if not a or not b:
            raise ValueError(f"Unresolved edge endpoint: {cell_id}")
        if a == b:
            internal_edges.append(cell_id)
            continue
        pair = tuple(sorted((a, b)))
        if pair in connections:
            raise ValueError(f"Duplicate connection: {cell_id}")
        connections.add(pair)
        if cell.find("mxGeometry/Array[@as='points']/mxPoint") is not None:
            straightened_edges.append(cell_id)
        edges.append({"id": cell_id, "a": a, "b": b})

    return {
        "source": {
            "file": SOURCE.relative_to(ROOT).as_posix(),
            "page": PAGE,
            "sha256": hashlib.sha256(source_bytes).hexdigest(),
        },
        "viewBox": [0, 0, float(model.get("pageWidth")), float(model.get("pageHeight"))],
        "nodes": nodes,
        "edges": edges,
        "cleanup": {
            "removedInternalEdges": internal_edges,
            "repairedEndpoints": repaired_ends,
            "straightenedEdges": straightened_edges,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify that the committed data still matches the Draw.io source")
    args = parser.parse_args()
    data = build_data()
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != rendered:
            raise SystemExit("Stack data differs from Draw.io: run python scripts/import-stack-drawio.py")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(rendered, encoding="utf-8")
    print(f"Draw.io: {len(data['nodes'])} nodes, {len(data['edges'])} connections; positions and labels preserved.")


if __name__ == "__main__":
    main()
