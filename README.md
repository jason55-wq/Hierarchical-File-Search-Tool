# Hierarchical File Search Tool

一個以 Python 與 PyQt6 開發的桌面版檔案搜尋工具，將原本的命令列階層式搜尋流程重構為圖形化介面，保留原有搜尋邏輯與錯誤處理方式，方便在 Windows 或其他支援 Python 3.9+ 的環境中使用。

## 專案功能介紹

本專案提供兩大核心搜尋模式：

- 階層式搜尋資料夾
  - 依照使用者輸入的多層資料夾關鍵字逐層搜尋。
  - 在最終找到的資料夾中搜尋程式碼檔案內容。
  - 顯示搜尋過程、找到的資料夾、找到的檔案與完整檔案內容。
- 特定檔案類型搜尋
  - 搜尋包含關鍵字的資料夾或檔案名稱。
  - 支援列出 PDF / DOC / DOCX / PPT / PPTX / TXT 類型檔案。

## 使用技術

- Python 3.9+
- PyQt6
- 標準函式庫：`os`、`typing`

## 安裝方式

1. 下載或複製本專案：

```bash
git clone <your-repo-url>
cd SeekerPY-main
```

2. 建議建立虛擬環境：

```bash
python -m venv .venv
```

Windows：

```bash
.venv\Scripts\activate
```

macOS / Linux：

```bash
source .venv/bin/activate
```

## requirements 安裝指令

```bash
pip install -r requirements.txt
```

## 執行方式

請於專案根目錄執行：

```bash
python main.py
```

啟動後會開啟桌面 GUI 視窗，視窗標題為「階層式檔案搜尋工具」。

## 功能說明

### 1. 階層搜尋

- 輸入基礎搜尋路徑，或使用「瀏覽」按鈕選擇資料夾。
- 在「階層關鍵字」欄位中一行輸入一個關鍵字。
- 在「內容關鍵字」欄位中輸入要搜尋的程式碼內容關鍵字。
- 按下「開始搜尋」後，系統會：
  - 逐層搜尋符合條件的資料夾
  - 在最終資料夾中搜尋支援的程式碼檔案
  - 顯示搜尋過程與符合內容的完整檔案內容

支援的程式碼檔案副檔名：

- `.txt`
- `.py`
- `.ino`
- `.c`
- `.cpp`
- `.h`
- `.hpp`

### 2. 特定檔案類型搜尋

- 輸入基礎搜尋路徑，或使用「瀏覽」按鈕選擇資料夾。
- 輸入要搜尋的關鍵字，可用於比對資料夾名稱或檔案名稱。
- 按下「開始搜尋」後，系統會列出符合條件的檔案與所在資料夾。

支援的文件類型：

- `.pdf`
- `.doc`
- `.docx`
- `.ppt`
- `.pptx`
- `.txt`

### 3. GUI 特色

- 使用 `Tab` 分頁切換不同搜尋模式
- 提供資料夾瀏覽按鈕
- 結果區可捲動，方便查看大量輸出
- 搜尋工作使用 `QThread` 背景執行，避免介面卡死
- 提供狀態列顯示目前狀態
- 提供清除結果按鈕
- 搜尋完成後以訊息視窗提示成功、未找到或錯誤狀態

## 專案資料夾結構

```text
SeekerPY-main/
├── GPC_V1.py
├── main.py
├── requirements.txt
├── README.md
├── core/
│   ├── __init__.py
│   └── search_logic.py
├── ui/
│   ├── __init__.py
│   └── main_window.py
└── workers/
    ├── __init__.py
    └── search_worker.py
```

### 結構說明

- `GPC_V1.py`
  - 原始 CLI 版本，保留不刪除，方便參考與比對。
- `main.py`
  - GUI 程式進入點。
- `core/search_logic.py`
  - 搜尋核心邏輯，集中管理原本的搜尋流程。
- `ui/main_window.py`
  - PyQt6 主視窗與介面元件配置。
- `workers/search_worker.py`
  - 背景搜尋執行緒，負責避免 UI 阻塞。

## 注意事項

- 本專案使用 PyQt6，不使用 PySide。
- 需使用 Python 3.9 以上版本。
- 搜尋內容採不區分大小寫比對。
- 讀取文字檔時，會依序嘗試 `UTF-8`、`Big5`、`latin-1` 編碼。
- 若搜尋目錄權限不足，系統會保留原本錯誤處理邏輯並顯示對應訊息。
- 當搜尋結果很多，或檔案內容很大時，結果區可能會顯示較長輸出，屬正常行為。
- 目前 GUI 版以保留原有行為為優先，因此結果輸出格式會接近原命令列版本。

## 未來可擴充方向

- 增加搜尋結果匯出功能，例如匯出成 `.txt` 或 `.csv`
- 增加可勾選的副檔名篩選器
- 增加搜尋歷史紀錄
- 增加中止搜尋按鈕
- 支援正規表示式搜尋
- 支援雙擊結果後開啟檔案或所在資料夾
- 增加深色模式與介面主題切換

## 重構說明

本次重構以「保留原功能邏輯」為核心原則，將原本 CLI 互動改為 PyQt6 GUI 介面，並進一步做適度模組化：

- 將搜尋邏輯抽離到 `core/search_logic.py`
- 將 UI 組裝集中到 `ui/main_window.py`
- 將背景搜尋執行放入 `workers/search_worker.py`
- 保留原始 `GPC_V1.py`，避免破壞既有版本

這樣的結構更利於後續維護、測試與功能擴充。
