# Spec: Modernize doc2pdf converter

- **Date**: 2026-07-01
- **Feature**: Modernize doc2pdf converter

## Goal

模組化並現代化 doc2pdf 工具，使其在 Windows / macOS / Linux 上皆能將 .doc 與 .docx 檔案轉換為 PDF，同時保留原始核心行為與書籤支援。

## Scope

### In Scope

- 將單一 `doc2pdf.py` 重構為 `src/doc2pdf/` Python 套件
- CLI 入口：`doc2pdf` 命令 + `python -m doc2pdf`
- 支援 .doc 與 .docx → .pdf 轉換
- 雙後端抽象：Windows Word COM（保留書籤）、LibreOffice CLI（跨平台）
- 自動後端選擇：Windows 優先 Word COM，無 Word 時 fallback 到 LibreOffice
- 遞迴目錄轉換，預設輸出至來源目錄下的 `doc2pdf/` 子目錄
- 單一檔案轉換，可選目標路徑參數
- 詳細／安靜日誌控制（`-v` / `-q`）
- 明確的錯誤處理與非零退出碼
- 使用 `uv` 管理依賴與套件發佈

### Out of Scope

- 圖形化使用者介面（GUI）
- Web API / 伺服器模式
- 其他格式轉換（.xls、.ppt 等）
- PDF 後處理（合併、拆分、浮水印等）
- PDF/A 等特殊標準的產出保證
- LibreOffice 的安裝與管理（假設使用者已安裝）
- Word COM 在非 Windows 平台上的支援
- 批次轉換的並行處理（保留單執行緒遞迴）

## Functional Behaviors (BDD)

### Requirement 1: CLI Entry Point

**GIVEN** 使用者已透過 `uv sync` 或 `uv tool install` 安裝 doc2pdf
**WHEN** 使用者在終端機輸入 `doc2pdf --help`
**THEN** 顯示完整的 CLI 說明，包含子命令、引數、選項說明
**AND** 當輸入 `python -m doc2pdf --help` 時顯示相同輸出

**AND**

**GIVEN** 使用者輸入 `doc2pdf --version`
**WHEN** 執行命令
**THEN** 顯示符合 `pyproject.toml` 中 `[project] version` 的版本號

**Uncertainty Level**: Known

### Requirement 2: Backend Conversion（Word COM）

**GIVEN** 系統為 Windows 且已安裝 Microsoft Word 與 pywin32
**WHEN** 使用者執行 `doc2pdf sample.doc`
**THEN** Word COM backend 被選用，`sample.doc` 被轉換為 `sample.pdf`
**AND** 產出的 PDF 保留原始文件中的標題書籤（bookmarks）

**AND**

**GIVEN** 系統為 Windows 且已安裝 Microsoft Word
**WHEN** 使用者執行 `doc2pdf sample.docx`
**THEN** `.docx` 檔案同樣被成功轉換為 `.pdf`

**Uncertainty Level**: Exploratory
> COM 介面在 Office 2019/365 下的行為需實測驗證（GUID 版本號與 API 相容性）。

### Requirement 3: Backend Conversion（LibreOffice）

**GIVEN** 系統為 macOS / Linux，或 Windows 上未安裝 Microsoft Word
**AND** 系統已安裝 LibreOffice（`soffice` 在 PATH 中）
**WHEN** 使用者執行 `doc2pdf sample.doc`
**THEN** LibreOffice backend 被選用，`sample.doc` 被轉換為 `sample.pdf`
**AND** 產出的 PDF 保留原始文件中的書籤

**AND**

**GIVEN** 後端不存在（無 Word COM、無 LibreOffice）
**WHEN** 使用者執行 `doc2pdf sample.doc`
**THEN** 程式以退出碼 3 結束
**AND** 輸出明確錯誤訊息，說明需要安裝 Word 或 LibreOffice

**Uncertainty Level**: Exploratory
> LibreOffice `--convert-to pdf` 對 .doc 書籤的保留程度需實測確認；`--infilter` 參數可能需要調整。

### Requirement 4: Directory Batch Conversion

**GIVEN** 使用者指定一個目錄路徑，目錄內含多個 .doc / .docx 檔案
**WHEN** 執行 `doc2pdf /path/to/dir`
**THEN** 程式遞迴掃描該目錄及其所有子目錄
**AND** 在每個包含 .doc/.docx 檔案的目錄下建立 `doc2pdf/` 子目錄
**AND** 所有檔案轉換完成後輸出總計轉換數量

**AND**

**GIVEN** 目錄中沒有任何 .doc / .docx 檔案
**WHEN** 執行 `doc2pdf /path/to/empty-dir`
**THEN** 程式以退出碼 0 結束
**AND** 輸出提示「未找到任何可轉換的檔案」

**AND**

**GIVEN** 使用者指定 `-o /custom/output`
**WHEN** 執行 `doc2pdf /path/to/dir -o /custom/output`
**THEN** 所有 PDF 輸出至 `/custom/output/` 目錄（扁平化結構，不建立 doc2pdf/ 子目錄）
**AND** 原始目錄結構不被修改

**Uncertainty Level**: Known

### Requirement 5: Single File Conversion

**GIVEN** 使用者指定一個 .doc 檔案路徑
**WHEN** 執行 `doc2pdf /path/to/file.doc`
**THEN** 轉換結果輸出至 `/path/to/file.pdf`

**AND**

**GIVEN** 使用者同時指定來源檔案與目標路徑
**WHEN** 執行 `doc2pdf /path/to/file.doc /custom/target.pdf`
**THEN** 轉換結果輸出至 `/custom/target.pdf`

**AND**

**GIVEN** 指定的來源檔案不存在
**WHEN** 執行 `doc2pdf /nonexistent/file.doc`
**THEN** 程式以退出碼 2 結束
**AND** 輸出明確的檔案不存在錯誤訊息

**Uncertainty Level**: Known

### Requirement 6: Backend Selection Override

**GIVEN** Windows 系統上同時有 Word COM 與 LibreOffice
**WHEN** 使用者執行 `doc2pdf sample.doc --backend libreoffice`
**THEN** 程式使用 LibreOffice backend 而非預設的 Word COM

**AND**

**GIVEN** 使用者指定 `--backend word` 但在 macOS / Linux 上
**WHEN** 執行命令
**THEN** 程式以退出碼 3 結束
**AND** 輸出「Word COM backend 僅支援 Windows」的錯誤訊息

**Uncertainty Level**: Known

## Error and Edge Cases

- **找不到後端**：系統無 Word 也無 LibreOffice → 退出碼 3，提示安裝任一種
- **檔案不存在**：輸入路徑對應的檔案不存在 → 退出碼 2，輸出明確錯誤
- **輸出目錄無法寫入**：目標目錄權限不足或磁碟空間不足 → 退出碼 1，記錄錯誤詳情
- **LibreOffice 轉換失敗**：`soffice` 傳回非零退出碼 → 退出碼 1，包含 stderr 輸出
- **Word COM 轉換失敗**：`doc.ExportAsFixedFormat` 拋出例外 → 退出碼 1，記錄 COM 錯誤訊息
- **不支援的檔案格式**：副檔名非 .doc 或 .docx → 忽略該檔案（批次模式）或退出碼 2（單一檔案模式）
- **目錄路徑不存在**：指定的目錄不存在 → 退出碼 2
- **路徑同時是檔案與目錄**（不可能，OS 保證唯一性）：按 `os.path.isfile()` / `os.path.isdir()` 結果判斷
- **空目錄**：無任何 .doc/.docx → 退出碼 0，輸出提示但不建立 doc2pdf/ 目錄
- **符號連結**：不追蹤符號連結（`os.walk` 預設行為）
- **非 ASCII 路徑**：路徑含中文或其他 Unicode 字元 → LibreOffice backend 需確保傳入的絕對路徑編碼正確

## Clarification Questions

### 1. LibreOffice 書籤精確度要求

- **Background**: LibreOffice 的 `--convert-to pdf` 預設行為與 Word COM 的 `ExportAsFixedFormat` 在書籤（bookmarks）的保留程度上可能有差異。Word COM 能產生「標題書籤」（`wdExportCreateHeadingBookmarks`），而 LibreOffice 的 PDF 匯出選項需要透過 `-env:UserInstallation` 或 `--infilter` 等方式間接控制。
- **Impact**: 如果書籤的精確度是關鍵需求，可能需要投入時間調校 LibreOffice 的匯出參數，甚至撰寫 LibreOffice UNO Python 橋接來達到與 Word COM 相同的書籤行為。
- **Recommendation**: 預設接受 LibreOffice 的標準 `--convert-to pdf` 輸出（含基礎書籤），不在第一階段追求與 Word COM 百分之百相同的書籤行為。如果後續發現書籤缺失是實際痛點，再調整 LibreOffice backend 為 UNO API 路徑。

### 2. .docx 支援範圍

- **Background**: 原始程式僅支援 .doc（Word 97-2003 格式）。PROPOSAL.md 中擴展了 .docx（Word 2007+）支援，但 LibreOffice 和 Word COM 對這兩種格式的處理方式略有不同。.doc 的支援可能隨時間減少（Microsoft 已停止支援舊格式）。
- **Impact**: 調整 .doc vs .docx 支援範圍會影響檔案過濾邏輯、測試案例數量，以及使用者對工具的期望。
- **Recommendation**: 同時支援 .doc 與 .docx，因為兩者在技術實作上並無顯著差異（兩種 backend 皆支援兩種格式），付出的成本很低。

### 3. 扁平化輸出 vs 保留目錄結構

- **Background**: 當使用 `-o` 指定自訂輸出目錄時，PROPOSAL.md 中提到「扁平化結構」。但在批次模式中，如果來源目錄有深層次目錄結構，扁平化可能導致同名檔案衝突。
- **Impact**: 扁平化實作簡單但可能有覆蓋風險；保留目錄結構（在輸出目錄下 mirror 原始結構）較安全但實作稍複雜。
- **Recommendation**: 當不使用 `-o` 時維持原始的 `doc2pdf/` 子目錄行為（保留結構）。當使用 `-o` 時，採用鏡像目錄結構（mirror）而非扁平化，避免同名檔案覆蓋。PROPOSAL.md 中關於「扁平化」的描述予以修正。

## References

- **Key code file paths** (affected by this spec):
  - `doc2pdf.py` — 原始單一腳本，將被拆分移除
  - `pyproject.toml` — 新建立的專案設定
  - `src/doc2pdf/__init__.py` — 套件初始化
  - `src/doc2pdf/__main__.py` — `python -m` 入口
  - `src/doc2pdf/cli.py` — 命令列參數解析
  - `src/doc2pdf/core.py` — 調度邏輯
  - `src/doc2pdf/backend/__init__.py` — 後端抽象類別
  - `src/doc2pdf/backend/word.py` — Word COM backend
  - `src/doc2pdf/backend/libreoffice.py` — LibreOffice backend
  - `src/doc2pdf/exceptions.py` — 自訂異常類別
- Official docs:
  - [pywin32 — Python for Windows Extensions](https://github.com/mhammond/pywin32)
  - [LibreOffice --headless --convert-to](https://help.libreoffice.org/latest/en-US/text/shared/guide/start_parameters.html)
  - [uv package manager](https://docs.astral.sh/uv/)
- Related project context files:
  - `PROPOSAL.md` — 高階設計提案
  - `doc2pdf.py` — 現有程式碼（將被取代）
