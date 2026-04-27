from pathlib import Path
from datetime import datetime


SUBFOLDERS = [
    "01_Raw_Downloads",
    "02_Technical_Draft",
    "03_Financial_Draft",
    "04_Final_Submission",
    "05_Archive",
    "logs",
]


def create_tender_workspace(base_dir: str, tender_id: str, client_name: str) -> Path:
    safe_client = "".join(
        c for c in client_name if c.isalnum() or c in (" ", "_", "-")
    ).strip().replace(" ", "_")
    date_str = datetime.now().strftime("%Y%m%d")
    root_name = f"{date_str}_{tender_id}_{safe_client}"
    root_path = Path(base_dir) / root_name

    root_path.mkdir(parents=True, exist_ok=True)
    for folder in SUBFOLDERS:
        (root_path / folder).mkdir(exist_ok=True)

    return root_path
