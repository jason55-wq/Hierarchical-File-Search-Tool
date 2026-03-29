import os
from typing import Callable, Iterable, List, Optional


OutputHandler = Callable[[str], None]

SUPPORTED_CODE_EXTENSIONS = [".txt", ".py", ".ino", ".c", ".cpp", ".h", ".hpp"]
SUPPORTED_DOCUMENT_EXTENSIONS = [".pdf", ".doc", ".docx", ".ppt", ".pptx", ".txt"]
DOCUMENT_TYPE_NAMES = {
    ".pdf": "PDF檔案",
    ".doc": "WORD檔案",
    ".docx": "WORD檔案",
    ".ppt": "PPT檔案",
    ".pptx": "PPT檔案",
    ".txt": "文字檔案",
}


def emit(output: Optional[OutputHandler], message: str) -> None:
    """統一處理輸出，方便 CLI 與 GUI 共用。"""
    if output is not None:
        output(message)


def find_folders_with_keyword(
    base_path: str,
    folder_keyword: str,
    output: Optional[OutputHandler] = None,
) -> List[str]:
    """在指定路徑下搜尋包含關鍵字的資料夾。"""
    matching_folders: List[str] = []

    try:
        items = os.listdir(base_path)
        folder_keyword_lower = folder_keyword.lower()

        for item in items:
            item_path = os.path.join(base_path, item)
            if os.path.isdir(item_path) and folder_keyword_lower in item.lower():
                matching_folders.append(item_path)

    except PermissionError:
        emit(output, f"沒有權限存取路徑：{base_path}")
    except Exception as exc:
        emit(output, f"搜尋資料夾時發生錯誤：{exc}")

    return matching_folders


def search_hierarchical_folders(
    base_path: str,
    folder_keywords: Iterable[str],
    output: Optional[OutputHandler] = None,
) -> List[str]:
    """按階層搜尋資料夾。"""
    current_paths = [base_path]

    for index, keyword in enumerate(folder_keywords, start=1):
        emit(output, "")
        emit(output, f"第 {index} 層搜尋：尋找包含 '{keyword}' 的資料夾")
        emit(output, "-" * 50)

        next_paths: List[str] = []
        for current_path in current_paths:
            emit(output, f"在路徑 '{current_path}' 中搜尋...")
            matching_folders = find_folders_with_keyword(current_path, keyword, output)

            if matching_folders:
                emit(output, f"  找到 {len(matching_folders)} 個符合的資料夾：")
                for folder in matching_folders:
                    folder_name = os.path.basename(folder)
                    emit(output, f"    - {folder_name} ({folder})")
                    next_paths.append(folder)
            else:
                emit(output, f"  沒有找到包含 '{keyword}' 的資料夾")

        current_paths = next_paths
        if not current_paths:
            emit(output, "")
            emit(output, f"搜尋中斷：在第 {index} 層沒有找到任何符合條件的資料夾")
            return []

    return current_paths


def read_text_file_with_fallback(file_path: str) -> Optional[str]:
    """依序以常見編碼讀取文字檔。"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, "r", encoding="big5") as file:
                return file.read()
        except Exception:
            try:
                with open(file_path, "r", encoding="latin-1") as file:
                    return file.read()
            except Exception:
                return None


def search_code_files_in_folder(
    folder_path: str,
    content_keyword: str,
    output: Optional[OutputHandler] = None,
) -> bool:
    """在指定資料夾中搜尋包含關鍵字的程式碼檔案內容。"""
    emit(output, "")
    emit(output, f"--- 搜尋資料夾：{folder_path} ---")

    try:
        all_files = os.listdir(folder_path)
        code_files: List[str] = []

        for file_name in all_files:
            file_path = os.path.join(folder_path, file_name)
            if os.path.isfile(file_path):
                _, ext = os.path.splitext(file_name)
                if ext.lower() in SUPPORTED_CODE_EXTENSIONS:
                    code_files.append(file_name)

    except PermissionError:
        emit(output, f"沒有權限存取資料夾：{folder_path}")
        return False
    except Exception as exc:
        emit(output, f"讀取資料夾時發生錯誤：{exc}")
        return False

    if not code_files:
        emit(
            output,
            "此資料夾中沒有找到程式碼檔案 "
            f"(支援類型: {', '.join(SUPPORTED_CODE_EXTENSIONS)})",
        )
        return False

    emit(output, f"找到 {len(code_files)} 個程式碼檔案")

    content_keyword_lower = content_keyword.lower()
    found = False

    for code_file in code_files:
        file_path = os.path.join(folder_path, code_file)
        try:
            content = read_text_file_with_fallback(file_path)
            if content is None:
                raise UnicodeDecodeError("unknown", b"", 0, 1, "無法使用支援的編碼讀取")

            if content_keyword_lower in content.lower():
                found = True
                emit(output, "")
                emit(output, f"★ 找到關鍵字：'{content_keyword}' 於檔案：{file_path}")
                emit(output, "-" * 80)
                emit(output, "檔案完整內容：")
                emit(output, "-" * 80)
                emit(output, content)
                emit(output, "-" * 80)
                emit(output, "檔案結束")
                emit(output, "")

        except UnicodeDecodeError as exc:
            emit(output, f"讀取檔案 {code_file} 時發生編碼錯誤：{exc}")
        except Exception as exc:
            emit(output, f"讀取檔案 {code_file} 時發生錯誤：{exc}")

    return found


def search_specific_filetypes(
    base_path: str,
    keyword: str,
    output: Optional[OutputHandler] = None,
) -> bool:
    """搜尋包含關鍵字的資料夾，並列出特定類型檔案。"""
    emit(output, "")
    emit(output, "=" * 80)
    emit(output, f"搜尋包含 '{keyword}' 的資料夾或檔案")
    emit(output, f"基礎路徑：{base_path}")
    emit(output, "=" * 80)

    keyword_lower = keyword.lower()
    found = False
    printed_files = set()

    try:
        for root, _, files in os.walk(base_path):
            folder_name = os.path.basename(root)
            if keyword_lower in folder_name.lower():
                emit(output, "")
                emit(output, f"★ 找到包含關鍵字的資料夾：{root}")
                found = True

                for file_name in files:
                    file_path = os.path.join(root, file_name)
                    if os.path.isfile(file_path):
                        _, ext = os.path.splitext(file_name)
                        ext_lower = ext.lower()
                        if ext_lower in SUPPORTED_DOCUMENT_EXTENSIONS and file_path not in printed_files:
                            emit(output, f"  - {DOCUMENT_TYPE_NAMES.get(ext_lower, ext.upper())}: {file_path}")
                            printed_files.add(file_path)

            for file_name in files:
                file_path = os.path.join(root, file_name)
                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(file_name)
                    ext_lower = ext.lower()

                    if ext_lower in SUPPORTED_DOCUMENT_EXTENSIONS and keyword_lower in file_name.lower():
                        if file_path not in printed_files:
                            if not found:
                                emit(output, "")
                                emit(output, "★ 找到包含關鍵字的檔案：")
                                found = True
                            emit(output, f"  - {DOCUMENT_TYPE_NAMES.get(ext_lower, ext.upper())}: {file_path}")
                            printed_files.add(file_path)

    except PermissionError as exc:
        emit(output, f"沒有權限存取路徑：{exc}")
    except Exception as exc:
        emit(output, f"搜尋檔案時發生錯誤：{exc}")

    return found


def hierarchical_search(
    base_path: str,
    folder_keywords: List[str],
    content_keyword: str,
    output: Optional[OutputHandler] = None,
) -> bool:
    """執行階層式搜尋，回傳是否有找到符合內容的程式碼檔案。"""
    emit(output, "")
    emit(output, "=" * 80)
    emit(output, "階層式資料夾搜尋")
    emit(output, f"基礎路徑：{base_path}")
    emit(output, f"搜尋階層：{' -> '.join(folder_keywords)}")
    emit(output, f"內容關鍵字：{content_keyword}")
    emit(output, "=" * 80)

    final_folders = search_hierarchical_folders(base_path, folder_keywords, output)
    if not final_folders:
        emit(output, "")
        emit(output, "沒有找到符合所有階層條件的資料夾")
        return False

    emit(output, "")
    emit(output, "=" * 80)
    emit(output, f"階層搜尋完成！找到 {len(final_folders)} 個最終資料夾：")
    for folder in final_folders:
        emit(output, f"  - {folder}")

    emit(output, "")
    emit(output, "=" * 80)
    emit(output, f"開始在最終資料夾中搜尋包含 '{content_keyword}' 的程式碼檔案")
    emit(output, "=" * 80)

    overall_found = False
    for folder_path in final_folders:
        found_in_folder = search_code_files_in_folder(folder_path, content_keyword, output)
        if found_in_folder:
            overall_found = True

    if not overall_found:
        emit(output, "")
        emit(output, f"在所有最終資料夾中都沒有找到包含 '{content_keyword}' 的程式碼檔案")

    return overall_found
