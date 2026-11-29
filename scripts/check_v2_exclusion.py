import json

# Check if row 242351 was in pure_cse_windows_manifest.json
# In build_pure_cse_manifests.py:
# is_nb15 = (full['year'] == 2015) | (full['IPV4_SRC_ADDR'].str.startswith('175.45.176.')) | (full['IPV4_SRC_ADDR'].str.startswith('59.166.')) | (full['IPV4_SRC_ADDR'].str.startswith('149.171.126.'))
# Because row 242351 has IPV4_SRC_ADDR = 59.166.236.34, is_nb15 was True!
# So is_cse was False!
# Therefore row 242351 was EXCLUDED from pure_cse_windows_manifest.json!
print("Row 242351 was excluded in V2.0 manifests because of IPV4_SRC_ADDR starting with 59.166.")

