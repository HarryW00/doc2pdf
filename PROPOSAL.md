# doc2pdf — 重構提案

## 緣由

原始專案是一個單一的 Python 腳本（`doc2pdf.py`），透過 Windows COM 呼叫 Microsoft Word
將 `.doc` 檔案轉換為 `.pdf`。隨著時間推移，該代碼存在以下問題：

- 單一檔案無法擴展
- 全域變數 `app` 造成耦合
- 僅支援 Windows + Word COM
- 錯誤處理薄弱
- 無日誌
- 無自動化測試

## 目標

1. **模組化** — 將單一腳本重構為 Python 套件
2. **跨平台支援** — 主要靠 LibreOffice backend；Windows 上保留 Word COM 以提高保真度
3. **錯誤處理改善** — 明確的異常類別、rich 日誌
4. **現代套件管理** — 使用 `uv`
5. **保留原有行為** — 預設在來源目錄下建立 `doc2pdf/` 子目錄輸出 PDF

## 需求摘要

### 功能需求

1. **轉換 .doc → .pdf**（保留書籤）
2. **轉換 .docx → .pdf**
3. **遞迴遍歷目錄**，將目錄下所有 doc/docx 轉為 PDF
4. **單一檔案轉換**（可指定輸出路徑）
5. **輸出預設**為原始檔案同目錄下的 `doc2pdf/` 資料夾
6. **可指定輸出目錄**（透過 `-o/--output-dir` 參數）

### 技術需求

7. **後端自動選擇**：Windows 上優先使用 Word COM；找不到 Word 時 fallback 到 LibreOffice
8. **跨平台支援**：macOS / Linux 透過 LibreOffice 後端執行
9. **CLI 入口**：`doc2pdf` 命令 + `python -m doc2pdf`
10. **日誌**：`-v/--verbose` 控制輸出詳細程度
11. **錯誤處理**：明確的異常類別，非 0 退出碼

## 架構設計

```
doc2pdf/
├── pyproject.toml            # 專案設定（uv）
├── README.md
├── requirements.txt          # uv sync 用
├── src/doc2pdf/
│   ├── __init__.py           # 版本資訊
│   ├── __main__.py           # `python -m doc2pdf` 入口
│   ├── cli.py                # argparse 定義
│   ├── core.py               # 調度邏輯（檔案遍歷、backend 選擇）
│   ├── backend/
│   │   ├── __init__.py       # Backend 抽象類別
│   │   ├── word.py           # Windows + Word COM
│   │   └── libreoffice.py    # LibreOffice (cross-platform)
│   └── exceptions.py         # 自訂異常
└── tests/
    ├── __init__.py
    ├── test_core.py
    ├── test_cli.py
    └── fixtures/             # 測試用 .doc 檔案
```

### 元件說明

| 元件 | 職責 |
|------|------|
| `cli.py` | 解析命令列參數，呼叫 `core.py` 的入口函數 |
| `core.py` | 迭代檔案、選擇 backend、呼叫轉換、回報結果 |
| `backend/__init__.py` | 定義 `Backend` 抽象類別：`convert(input, output) -> bool` |
| `backend/word.py` | Word COM 實作（僅 Windows） |
| `backend/libreoffice.py` | LibreOffice CLI 實作（跨平台） |
| `exceptions.py` | 定義 `ConversionError`, `BackendNotFoundError` 等 |

### 資料流

```
CLI args
  │
  ▼
core.py (resolve_backend, walk, convert)
  │
  ├─ Windows + Word available ──► backend/word.py
  │
  └─ macOS / Linux or no Word ──► backend/libreoffice.py
                                    │
                                    ▼
                              subprocess("soffice --headless --convert-to pdf ...")
```

## Backend 選擇邏輯

```python
def resolve_backend():
    if sys.platform == "win32" and word_available():
        return WordBackend()
    elif libreoffice_available():
        return LibreOfficeBackend()
    else:
        raise BackendNotFoundError(
            "No suitable conversion backend found. "
            "Install Microsoft Word (Windows) or LibreOffice (cross-platform)."
        )
```

使用者也可以透過 `--backend word` 或 `--backend libreoffice` 強制指定。

## CLI 介面

```
Usage: doc2pdf [OPTIONS] <path> [target]

Arguments:
  <path>          .doc/.docx 檔案或目錄路徑
  [target]        僅用於單一檔案時指定輸出 PDF 路徑

Options:
  -o, --output-dir DIRECTORY  指定輸出目錄（覆蓋預設的 doc2pdf/）
  --backend TEXT              強制指定後端（word / libreoffice）
  -v, --verbose               增加日誌詳細程度
  -q, --quiet                 只顯示錯誤
  --version                   顯示版本資訊
  --help                      顯示說明
```

## 非功能需求

- **Python**: >= 3.9
- **依賴**: `pywin32`（僅 Windows，選擇性）
- **外部工具**: LibreOffice（建議 >= 7.0，跨平台）
- **測試**: pytest
- **錯誤退出碼**: 0=成功, 1=一般錯誤, 2=參數錯誤, 3=找不到後端

## 與原始行為的差異

| 項目 | 原始行為 | 新行為 |
|------|----------|--------|
| 支援格式 | 僅 .doc | .doc + .docx |
| 平台 | 僅 Windows | 跨平台（Win/Mac/Linux） |
| 後端 | Word COM | Word COM + LibreOffice |
| 輸出目錄 | `doc2pdf/` 子目錄 | 預設相同，可透過 `-o` 覆蓋 |
| 錯誤處理 | 返回 0/1 | 明確異常 + 日誌 |
