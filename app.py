from pathlib import Path

import streamlit as st

from modules.classifier import rename_downloaded_files
from modules.intake import create_tender_workspace
from modules.pdf_tools import convert_docx_to_pdf, merge_pdfs, remove_pages, split_pdf


st.set_page_config(page_title="Tender Automation - Phase 1", layout="wide")
st.title("Tender Automation - Phase 1")

st.markdown(
    "This starter app handles: folder creation, file renaming, Word->PDF, and PDF editing."
)

# Section 1: Tender Intake
st.header("1) Create Tender Workspace")
col1, col2, col3 = st.columns(3)

with col1:
    base_dir = st.text_input("Base Directory", value=str(Path.cwd() / "data"))
with col2:
    tender_id = st.text_input("Tender ID", value="Tender123")
with col3:
    client_name = st.text_input("Client Name", value="UN_Project")

if st.button("Create Workspace"):
    try:
        root = create_tender_workspace(base_dir, tender_id, client_name)
        st.success(f"Workspace created: {root}")
        st.session_state["workspace"] = str(root)
    except Exception as e:
        st.error(str(e))

st.subheader("Quick Action")
st.caption(
    "Use one click to create workspace, then rename/classify files in 01_Raw_Downloads."
)
if st.button("Run Full Phase 1"):
    try:
        with st.spinner("Running Phase 1..."):
            root = create_tender_workspace(base_dir, tender_id, client_name)
            st.session_state["workspace"] = str(root)

            raw_folder = root / "01_Raw_Downloads"
            results = rename_downloaded_files(raw_folder, tender_id=tender_id)

        st.success(f"Workspace ready: {root}")
        if results:
            st.success(f"Renamed {len(results)} file(s) in {raw_folder}.")
            st.table([{"Old Name": o, "New Name": n} for o, n in results])
        else:
            st.info(
                "Phase 1 completed. No files found in 01_Raw_Downloads yet. "
                "Add files and click Run Rename/Classification."
            )
    except Exception as e:
        st.error(f"Full Phase 1 failed: {e}")

workspace = st.text_input(
    "Current Workspace Path",
    value=st.session_state.get("workspace", ""),
    help="Set this if you already created a workspace earlier.",
)

workspace_path = Path(workspace) if workspace else None

st.divider()

# Section 2: File Renaming
st.header("2) Rename Downloaded Files")
if workspace_path:
    raw_folder_default = workspace_path / "01_Raw_Downloads"
else:
    raw_folder_default = Path.cwd()

raw_folder_input = st.text_input("Raw Downloads Folder", value=str(raw_folder_default))

if st.button("Run Rename/Classification"):
    try:
        raw_folder = Path(raw_folder_input)
        if not raw_folder.exists():
            raise FileNotFoundError(f"Folder not found: {raw_folder}")

        results = rename_downloaded_files(raw_folder, tender_id=tender_id)
        if results:
            st.success(f"Renamed {len(results)} file(s).")
            st.table([{"Old Name": o, "New Name": n} for o, n in results])
        else:
            st.info("No files found to rename.")
    except Exception as e:
        st.error(str(e))

st.divider()

# Section 3: Word -> PDF
st.header("3) Convert Word to PDF")
docx_file = st.text_input("DOCX file path", value="")
pdf_out_dir = st.text_input(
    "Output PDF folder",
    value=str((workspace_path / "04_Final_Submission") if workspace_path else Path.cwd()),
)

if st.button("Convert DOCX -> PDF"):
    try:
        docx_path = Path(docx_file)
        out_dir = Path(pdf_out_dir)
        pdf_path = convert_docx_to_pdf(docx_path, out_dir)
        st.success(f"PDF created: {pdf_path}")
    except Exception as e:
        st.error(str(e))

st.divider()

# Section 4: PDF Tools
st.header("4) PDF Tools")

tab1, tab2, tab3 = st.tabs(["Split PDF", "Remove Pages", "Merge PDFs"])

with tab1:
    split_input = st.text_input("Input PDF (Split)", value="")
    split_start = st.number_input("Start Page", min_value=1, value=1)
    split_end = st.number_input("End Page", min_value=1, value=1)
    split_output = st.text_input("Output PDF (Split)", value="split_output.pdf")

    if st.button("Run Split"):
        try:
            out_path = split_pdf(
                Path(split_input),
                int(split_start),
                int(split_end),
                Path(split_output),
            )
            st.success(f"Split PDF created: {out_path}")
        except Exception as e:
            st.error(str(e))

with tab2:
    remove_input = st.text_input("Input PDF (Remove Pages)", value="")
    pages_text = st.text_input("Pages to Remove (example: 2,5,9)", value="")
    remove_output = st.text_input(
        "Output PDF (Remove Pages)", value="removed_pages_output.pdf"
    )

    if st.button("Run Remove Pages"):
        try:
            pages = [int(x.strip()) for x in pages_text.split(",") if x.strip()]
            out_path = remove_pages(
                Path(remove_input),
                pages,
                Path(remove_output),
            )
            st.success(f"Output PDF created: {out_path}")
        except Exception as e:
            st.error(str(e))

with tab3:
    merge_inputs = st.text_area(
        "PDF paths to merge (one path per line)",
        value="",
        height=120,
    )
    merge_output = st.text_input("Output PDF (Merge)", value="merged_output.pdf")

    if st.button("Run Merge"):
        try:
            pdf_paths = [Path(x.strip()) for x in merge_inputs.splitlines() if x.strip()]
            if len(pdf_paths) < 2:
                raise ValueError("Please provide at least 2 PDF files to merge.")
            out_path = merge_pdfs(pdf_paths, Path(merge_output))
            st.success(f"Merged PDF created: {out_path}")
        except Exception as e:
            st.error(str(e))
