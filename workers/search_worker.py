from typing import List

from PyQt6.QtCore import QThread, pyqtSignal

from core.search_logic import hierarchical_search, search_specific_filetypes


class SearchWorker(QThread):
    """將搜尋工作放到背景執行，避免 GUI 卡住。"""

    output_signal = pyqtSignal(str)
    status_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str, bool)

    def __init__(self, mode: str, base_path: str, keywords: List[str], content_keyword: str = ""):
        super().__init__()
        self.mode = mode
        self.base_path = base_path
        self.keywords = keywords
        self.content_keyword = content_keyword

    def emit_output(self, message: str) -> None:
        self.output_signal.emit(message)

    def run(self) -> None:
        try:
            if self.mode == "hierarchical":
                self.status_signal.emit("正在執行階層搜尋...")
                found = hierarchical_search(
                    self.base_path,
                    self.keywords,
                    self.content_keyword,
                    output=self.emit_output,
                )
                message = "搜尋完成，已找到符合條件的內容。" if found else "搜尋完成，未找到符合條件的內容。"
                self.finished_signal.emit(found, message, False)
                return

            if self.mode == "filetypes":
                self.status_signal.emit("正在執行特定檔案類型搜尋...")
                found = search_specific_filetypes(
                    self.base_path,
                    self.keywords[0],
                    output=self.emit_output,
                )
                message = "搜尋完成，已找到符合條件的資料夾或檔案。" if found else "搜尋完成，未找到符合條件的資料夾或檔案。"
                self.finished_signal.emit(found, message, False)
                return

            self.finished_signal.emit(False, f"不支援的搜尋模式：{self.mode}", True)
        except Exception as exc:
            self.finished_signal.emit(False, f"執行搜尋時發生錯誤：{exc}", True)
