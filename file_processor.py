from langchain_community.document_loaders import (
    PyPDFLoader,
    CSVLoader,
    UnstructuredWordDocumentLoader,
    TextLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os

# Initialize splitter once at module level
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " ", ""]
)


def get_loader(file_path: str):
    """
    Returns (loader, skip_splitter) tuple based on file extension.
    CSV skips the splitter since each row is already a document.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return PyPDFLoader(file_path), False
    elif ext == ".csv":
        return CSVLoader(file_path), True
    elif ext == ".docx":
        return UnstructuredWordDocumentLoader(file_path), False
    elif ext == ".txt":
        return TextLoader(file_path, encoding="utf-8"), False
    else:
        raise ValueError(
            f"Unsupported file type: '{ext}'. "
            f"Supported: .pdf, .csv, .docx, .txt"
        )


def process_file(file_paths: list) -> list:
    """
    Loads and splits documents from a list of file paths.
    Skips failed files instead of crashing the entire upload.
    """
    all_docs = []
    failed_files = []

    for file_path in file_paths:
        try:
            loader, skip_splitter = get_loader(file_path)

            documents = loader.load()

            if not documents:
                failed_files.append((file_path, "No content extracted"))
                continue

            # Filter out near-empty pages (e.g. scanned PDFs)
            documents = [
                doc for doc in documents
                if len(doc.page_content.strip()) > 20
            ]

            if not documents:
                failed_files.append((file_path, "All pages empty — possibly a scanned PDF"))
                continue

            # Split if needed
            if skip_splitter:
                docs = documents
            else:
                docs = splitter.split_documents(documents)

            # Add clean metadata
            clean_filename = os.path.basename(file_path)
            for doc in docs:
                doc.metadata["source"] = clean_filename
                doc.metadata["file_type"] = os.path.splitext(file_path)[1].lower()

            all_docs.extend(docs)

        except ValueError as e:
            failed_files.append((file_path, str(e)))

        except Exception as e:
            failed_files.append((file_path, str(e)))

    # If ALL files failed, raise so the API returns a proper error
    if not all_docs and file_paths:
        failed_summary = "; ".join(
            [f"{os.path.basename(p)}: {r}" for p, r in failed_files]
        )
        raise ValueError(f"No content could be extracted. Details: {failed_summary}")

    return all_docs