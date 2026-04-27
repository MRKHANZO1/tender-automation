from pathlib import Path


def classify_file(file_path: Path) -> str:
    ext = file_path.suffix.lower()
    name = file_path.stem.lower()

    if ext in [".xlsx", ".xls", ".csv"]:
        return "Financial"
    if ext in [".docx", ".doc", ".pdf"]:
        if "financial" in name or "price" in name or "boq" in name:
            return "Financial"
        return "Technical"
    return "Other"


def standardize_name(
    tender_id: str, category: str, original_file: Path, version: str = "v1"
) -> str:
    ext = original_file.suffix.lower()
    return f"{tender_id}_{category}_{version}{ext}"


def rename_downloaded_files(raw_folder: Path, tender_id: str) -> list[tuple[str, str]]:
    """
    Returns list of (old_name, new_name)
    """
    results = []
    used_names = set()

    for file_path in raw_folder.iterdir():
        if not file_path.is_file():
            continue

        category = classify_file(file_path)
        new_name = standardize_name(tender_id, category, file_path, version="v1")

        base = Path(new_name).stem
        ext = Path(new_name).suffix
        counter = 1
        while new_name in used_names or (raw_folder / new_name).exists():
            counter += 1
            new_name = f"{base}_{counter}{ext}"

        old_name = file_path.name
        file_path.rename(raw_folder / new_name)
        used_names.add(new_name)
        results.append((old_name, new_name))

    return results
