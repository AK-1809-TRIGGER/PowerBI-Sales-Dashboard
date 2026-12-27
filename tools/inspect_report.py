"""Read a PBIX's report-definition metadata, never its embedded data model."""
import argparse
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

DEFINITION = "Report/definition/pages/"


def read_pages(path):
    """Return page names, visual types and projected field labels."""
    with ZipFile(path) as archive:
        names = archive.namelist()
        if DEFINITION + "pages.json" in names:
            order = json.loads(archive.read(DEFINITION + "pages.json"))["pageOrder"]
            pages = []
            for page_id in order:
                prefix = DEFINITION + page_id + "/"
                page = json.loads(archive.read(prefix + "page.json"))
                visuals = []
                for member in sorted(names):
                    if member.startswith(prefix + "visuals/") and member.endswith("/visual.json"):
                        visual = json.loads(archive.read(member)).get("visual", {})
                        fields = [
                            p.get("nativeQueryRef") or p.get("queryRef")
                            for role in visual.get("query", {}).get("queryState", {}).values()
                            for p in role.get("projections", [])
                        ]
                        visuals.append((visual.get("visualType", "unknown"), fields))
                pages.append((page["displayName"], visuals))
            return "PBIR report definition", pages

        if "Report/Layout" not in names:
            raise ValueError("No supported report definition in the PBIX")
        report = json.loads(archive.read("Report/Layout").decode("utf-16-le"))
        pages = []
        for page in report["sections"]:
            visuals = []
            for container in page["visualContainers"]:
                visual = json.loads(container["config"]).get("singleVisual", {})
                select = visual.get("prototypeQuery", {}).get("Select", [])
                labels = {
                    item.get("Name"): item.get("NativeReferenceName")
                    for item in select
                }
                fields = [
                    labels.get(p["queryRef"]) or p["queryRef"]
                    for role in visual.get("projections", {}).values()
                    for p in role if p.get("queryRef")
                ]
                visuals.append((visual.get("visualType", "unknown"), fields))
            pages.append((page["displayName"], visuals))
        return "legacy report layout", pages


def markdown(path):
    format_name, pages = read_pages(path)
    lines = [
        "# Report-definition audit",
        "",
        f"- **File:** `{Path(path).name}`",
        f"- **Definition:** {format_name}",
        f"- **Pages:** {len(pages)}",
        f"- **Visual objects:** {sum(len(v) for _, v in pages)} (including labels and filters)",
        "",
        "This inventory is generated from report layout metadata only. It does not read data rows, evaluate DAX, render visuals or verify dashboard values.",
        "",
    ]
    for page, visuals in pages:
        counts = Counter(kind for kind, _ in visuals)
        lines.extend([f"## {page}", "", f"**Objects:** {len(visuals)} — " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())), "", "| Visual type | Projected field labels |", "| --- | --- |"])
        for kind, fields in visuals:
            cleaned = [str(f).replace("|", "\\|") for f in fields if f]
            lines.append(f"| {kind} | {', '.join(cleaned) or '—'} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbix", type=Path)
    args = parser.parse_args()
    print(markdown(args.pbix))
