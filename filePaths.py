from pathlib import Path

def get_file_paths(folder):
    paths = {}
    for file in Path(folder).iterdir():

        name = file.name.lower()

        if name.endswith(".csv") or name.endswith(".xlsx"):
            keyword = "cary"
        elif name.startswith("water_direct_"):
            keyword = "water_direct"
        elif name.startswith("water_indirect_"):
            keyword = "water_indirect"
        elif "_direct_" in name:
            keyword = "sample_direct"
        elif "_indirect_" in name:
            keyword = "sample_indirect"

        else:
            continue

        if keyword in paths:
            raise ValueError(f"Duplicate file: {keyword}")

        paths[keyword] = file

    required = {
        "cary",
        "water_direct",
        "water_indirect",
        "sample_direct",
        "sample_indirect"
    }

    if paths.keys() != required:
        raise ValueError("Missing or incorrect experimental files")

    return paths
