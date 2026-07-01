# 文件轉換

## 單一檔案轉換

- **Given** 使用者提供一個 .doc 或 .docx 檔案路徑
- **When** 執行 `doc2pdf path/to/file.doc`
- **Then** 在同目錄下產生 `file.pdf`
- **And** 轉換成功時程式以退出碼 0 結束

- **Given** 使用者同時提供來源檔案與目標路徑
- **When** 執行 `doc2pdf source.doc custom/output.pdf`
- **Then** PDF 輸出至指定的 `custom/output.pdf`

## 批次目錄轉換

- **Given** 使用者提供一個目錄路徑
- **When** 執行 `doc2pdf path/to/directory`
- **Then** 程式遞迴掃描目錄下的所有 .doc 與 .docx 檔案
- **And** 在每個含可轉換檔案的目錄下建立 `doc2pdf/` 子目錄存放 PDF
- **And** 最後輸出總計轉換數量

- **Given** 使用者指定 `-o /custom/output` 參數
- **When** 執行 `doc2pdf path/to/directory -o /custom/output`
- **Then** PDF 輸出至 `/custom/output/` 下，鏡像原始目錄結構
- **And** 原始目錄不被修改

- **Given** 目錄中沒有任何 .doc 或 .docx 檔案
- **When** 執行 `doc2pdf path/to/empty-dir`
- **Then** 輸出提示「No documents found to convert.」
- **And** 以退出碼 0 結束

## 後端選擇

- **Given** 使用者在 Windows 上且已安裝 Microsoft Word
- **When** 執行 `doc2pdf file.doc`
- **Then** 預設使用 Word COM 後端進行轉換，保留標題書籤

- **Given** 使用者在 macOS / Linux 或 Windows 上未安裝 Word
- **AND** 系統已安裝 LibreOffice
- **When** 執行 `doc2pdf file.doc`
- **Then** 自動選用 LibreOffice 後端進行轉換

- **Given** 使用者指定 `--backend word` 或 `--backend libreoffice`
- **When** 執行 `doc2pdf file.doc --backend libreoffice`
- **Then** 強制使用指定的後端

## 錯誤回報

- **Given** 系統上無 Word 也無 LibreOffice
- **When** 執行 `doc2pdf file.doc`
- **Then** 程式以退出碼 3 結束，提示安裝 Word 或 LibreOffice

- **Given** 指定的來源檔案不存在
- **When** 執行 `doc2pdf /nonexistent/file.doc`
- **Then** 程式以退出碼 2 結束，輸出明確的錯誤訊息
