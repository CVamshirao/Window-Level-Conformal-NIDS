import xml.etree.ElementTree as ET

tree = ET.parse("scripts/pmc_bigflow.xml")
root = tree.getroot()

def get_text(elem):
    return "".join(elem.itertext())

out_lines = []

title_elem = root.find(".//article-title")
out_lines.append("=== ARTICLE TITLE ===")
if title_elem is not None:
    out_lines.append(get_text(title_elem))

abstract_elem = root.find(".//abstract")
out_lines.append("\n=== ABSTRACT ===")
if abstract_elem is not None:
    out_lines.append(get_text(abstract_elem))

out_lines.append("\n=== TABLES ===")
for table_wrap in root.findall(".//table-wrap"):
    caption = table_wrap.find(".//caption")
    c_str = get_text(caption) if caption is not None else "No Caption"
    out_lines.append(f"\n--- Table: {c_str} ---")
    for tr in table_wrap.findall(".//tr"):
        row = [get_text(td).strip().replace("\n", " ") for td in tr.findall(".//td") + tr.findall(".//th")]
        out_lines.append(" | ".join(row))

out_lines.append("\n=== SECTIONS ===")
for sec in root.findall(".//sec"):
    title = sec.find("title")
    t_str = get_text(title) if title is not None else "No Title"
    out_lines.append(f"\n--- SECTION: {t_str} ---")
    for p in sec.findall(".//p"):
        out_lines.append(get_text(p))

with open("scripts/bigflow_full_paper_extracted.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(out_lines))

print("Successfully wrote full extracted text to scripts/bigflow_full_paper_extracted.txt")
