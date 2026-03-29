import os
from typing import List, Optional

from PyQt6.QtWidgets import (
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QStatusBar,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from workers.search_worker import SearchWorker


class MainWindow(QMainWindow):
    """主視窗。"""

    def __init__(self) -> None:
        super().__init__()
        self.current_worker: Optional[SearchWorker] = None
        self.setWindowTitle("階層式檔案搜尋工具")
        self.resize(980, 720)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.hierarchical_tab = QWidget()
        self.filetype_tab = QWidget()
        self.tabs.addTab(self.hierarchical_tab, "階層搜尋")
        self.tabs.addTab(self.filetype_tab, "特定檔案類型搜尋")

        self._build_hierarchical_tab()
        self._build_filetype_tab()

        status_bar = QStatusBar()
        status_bar.showMessage("就緒")
        self.setStatusBar(status_bar)

    def _build_hierarchical_tab(self) -> None:
        layout = QVBoxLayout()

        form_layout = QFormLayout()
        self.h_base_path_input = QLineEdit(os.getcwd())
        self.h_base_path_input.setPlaceholderText("請輸入基礎搜尋路徑")
        browse_layout = self._build_path_row(self.h_base_path_input, self.choose_hierarchical_directory)
        form_layout.addRow("基礎搜尋路徑：", browse_layout)

        self.h_folder_keywords_input = QTextEdit()
        self.h_folder_keywords_input.setPlaceholderText("請輸入階層關鍵字，每行一個，例如：\nhello\nworld")
        self.h_folder_keywords_input.setMinimumHeight(120)
        form_layout.addRow("階層關鍵字：", self.h_folder_keywords_input)

        self.h_content_keyword_input = QLineEdit()
        self.h_content_keyword_input.setPlaceholderText("請輸入要搜尋的檔案內容關鍵字")
        form_layout.addRow("內容關鍵字：", self.h_content_keyword_input)

        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.h_search_button = QPushButton("開始搜尋")
        self.h_search_button.clicked.connect(self.start_hierarchical_search)
        self.h_clear_button = QPushButton("清除結果")
        self.h_clear_button.clicked.connect(self.clear_hierarchical_results)
        button_layout.addWidget(self.h_search_button)
        button_layout.addWidget(self.h_clear_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        layout.addWidget(QLabel("搜尋結果："))
        self.h_result_output = QPlainTextEdit()
        self.h_result_output.setReadOnly(True)
        layout.addWidget(self.h_result_output)

        self.hierarchical_tab.setLayout(layout)

    def _build_filetype_tab(self) -> None:
        layout = QVBoxLayout()

        form_layout = QFormLayout()
        self.f_base_path_input = QLineEdit(os.getcwd())
        self.f_base_path_input.setPlaceholderText("請輸入基礎搜尋路徑")
        browse_layout = self._build_path_row(self.f_base_path_input, self.choose_filetype_directory)
        form_layout.addRow("基礎搜尋路徑：", browse_layout)

        self.f_keyword_input = QLineEdit()
        self.f_keyword_input.setPlaceholderText("請輸入要搜尋的關鍵字（資料夾或檔案名稱）")
        form_layout.addRow("關鍵字：", self.f_keyword_input)
        layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        self.f_search_button = QPushButton("開始搜尋")
        self.f_search_button.clicked.connect(self.start_filetype_search)
        self.f_clear_button = QPushButton("清除結果")
        self.f_clear_button.clicked.connect(self.clear_filetype_results)
        button_layout.addWidget(self.f_search_button)
        button_layout.addWidget(self.f_clear_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        layout.addWidget(QLabel("搜尋結果："))
        self.f_result_output = QPlainTextEdit()
        self.f_result_output.setReadOnly(True)
        layout.addWidget(self.f_result_output)

        self.filetype_tab.setLayout(layout)

    def _build_path_row(self, line_edit: QLineEdit, callback) -> QWidget:
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        browse_button = QPushButton("瀏覽")
        browse_button.clicked.connect(callback)
        layout.addWidget(line_edit)
        layout.addWidget(browse_button)
        return container

    def choose_hierarchical_directory(self) -> None:
        self._select_directory(self.h_base_path_input)

    def choose_filetype_directory(self) -> None:
        self._select_directory(self.f_base_path_input)

    def _select_directory(self, target_input: QLineEdit) -> None:
        directory = QFileDialog.getExistingDirectory(self, "選擇資料夾", target_input.text() or os.getcwd())
        if directory:
            target_input.setText(directory)

    def start_hierarchical_search(self) -> None:
        if self.current_worker is not None:
            QMessageBox.information(self, "搜尋進行中", "目前已有搜尋工作正在執行，請等待完成。")
            return

        base_path = self.h_base_path_input.text().strip()
        content_keyword = self.h_content_keyword_input.text().strip()
        folder_keywords = self._parse_folder_keywords(self.h_folder_keywords_input.toPlainText())

        if not self._validate_directory(base_path):
            return
        if not folder_keywords:
            QMessageBox.warning(self, "輸入不足", "請至少輸入一個階層關鍵字。")
            return
        if not content_keyword:
            QMessageBox.warning(self, "輸入不足", "請輸入要搜尋的檔案內容關鍵字。")
            return

        self.h_result_output.clear()
        self._start_worker(
            mode="hierarchical",
            base_path=base_path,
            keywords=folder_keywords,
            content_keyword=content_keyword,
            output_widget=self.h_result_output,
        )

    def start_filetype_search(self) -> None:
        if self.current_worker is not None:
            QMessageBox.information(self, "搜尋進行中", "目前已有搜尋工作正在執行，請等待完成。")
            return

        base_path = self.f_base_path_input.text().strip()
        keyword = self.f_keyword_input.text().strip()

        if not self._validate_directory(base_path):
            return
        if not keyword:
            QMessageBox.warning(self, "輸入不足", "請輸入要搜尋的關鍵字。")
            return

        self.f_result_output.clear()
        self._start_worker(
            mode="filetypes",
            base_path=base_path,
            keywords=[keyword],
            content_keyword="",
            output_widget=self.f_result_output,
        )

    def _start_worker(
        self,
        mode: str,
        base_path: str,
        keywords: List[str],
        content_keyword: str,
        output_widget: QPlainTextEdit,
    ) -> None:
        self._set_controls_enabled(False)
        self.current_worker = SearchWorker(mode, base_path, keywords, content_keyword)
        self.current_worker.output_signal.connect(output_widget.appendPlainText)
        self.current_worker.status_signal.connect(self.statusBar().showMessage)
        self.current_worker.finished_signal.connect(
            lambda found, message, is_error: self._handle_search_finished(found, message, is_error)
        )
        self.current_worker.start()

    def _handle_search_finished(self, found: bool, message: str, is_error: bool) -> None:
        self._set_controls_enabled(True)
        self.statusBar().showMessage(message)

        worker = self.current_worker
        self.current_worker = None
        if worker is not None:
            worker.deleteLater()

        if is_error:
            QMessageBox.critical(self, "搜尋錯誤", message)
            return

        if found:
            QMessageBox.information(self, "搜尋完成", message)
        else:
            QMessageBox.warning(self, "搜尋完成", message)

    def _set_controls_enabled(self, enabled: bool) -> None:
        self.h_search_button.setEnabled(enabled)
        self.f_search_button.setEnabled(enabled)
        self.h_clear_button.setEnabled(enabled)
        self.f_clear_button.setEnabled(enabled)
        self.tabs.setEnabled(enabled)

    def _validate_directory(self, base_path: str) -> bool:
        if not base_path:
            QMessageBox.warning(self, "輸入不足", "請輸入基礎搜尋路徑。")
            return False
        if not os.path.isdir(base_path):
            QMessageBox.critical(self, "路徑錯誤", f"路徑 '{base_path}' 不存在或不是有效的資料夾路徑。")
            return False
        return True

    def _parse_folder_keywords(self, raw_text: str) -> List[str]:
        return [line.strip() for line in raw_text.splitlines() if line.strip()]

    def clear_hierarchical_results(self) -> None:
        self.h_result_output.clear()
        self.statusBar().showMessage("已清除階層搜尋結果")

    def clear_filetype_results(self) -> None:
        self.f_result_output.clear()
        self.statusBar().showMessage("已清除特定檔案類型搜尋結果")
