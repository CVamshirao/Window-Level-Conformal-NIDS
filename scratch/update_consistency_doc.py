with open("14_FINAL_AUDIT/PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md", "r", encoding="utf-8") as f:
    text = f.read()

# Replace old corrected zip details
old_table = """| **Compressed Size** | **380,386,951 bytes** (362.77 MB) | **22,871 bytes** (22.33 KB) |
| **Uncompressed Size** | **456,812,490 bytes** (435.65 MB) | **51,570 bytes** (50.36 KB) |
| **Exact File Count** | **84 files** | **13 files** |
| **SHA-256 Checksum** | `7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910` | `f474cfae19ca8e8d86c3bedac0f4c6a0a23a9040ffcdb97eb6fe4170432eca48` |"""

new_table = """| **Compressed Size** | **380,386,951 bytes** (362.77 MB) | **36,638 bytes** (35.78 KB) |
| **Uncompressed Size** | **456,812,490 bytes** (435.65 MB) | **81,642 bytes** (79.73 KB) |
| **Exact File Count** | **84 files** | **21 files** |
| **SHA-256 Checksum** | `7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910` | `1f8b1a266170713dc4f771d56e423b8767b5572259d8a348561a8c12732d14a3` |"""

if old_table in text:
    text = text.replace(old_table, new_table)
    print("Replaced archive summary table successfully.")
else:
    print("Old archive table not found directly, checking partial replacement...")

# Also update any other mentions of f474cfae...
text = text.replace("f474cfae19ca8e8d86c3bedac0f4c6a0a23a9040ffcdb97eb6fe4170432eca48", "1f8b1a266170713dc4f771d56e423b8767b5572259d8a348561a8c12732d14a3")
text = text.replace("22,871 bytes", "36,638 bytes")

with open("14_FINAL_AUDIT/PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md", "w", encoding="utf-8") as f:
    f.write(text)

with open("audit_workspace/phase4_final_audit/PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md in both audit dirs.")
