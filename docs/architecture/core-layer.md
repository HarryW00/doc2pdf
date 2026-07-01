# Core 層設計原則

## 資料流向

Core 層位於 CLI 層與 Backend 層之間，負責三項職責：
1. **後端選擇**（`resolve_backend`）— 決定使用哪個轉換後端
2. **單一檔案轉換**（`convert_file`）— 驗證輸入、呼叫後端並回報結果
3. **批次目錄轉換**（`convert_directory`）— 遞迴掃描、逐一轉換並統計數量

**原則**: 資訊單向流動 — CLI → Core → Backend。Core 不直接與使用者互動（不列印、不讀取 stdin），所有輸出由 CLI 層負責。

## 輸入驗證邊界

Core 層在呼叫後端之前執行兩項驗證：

1. **檔案存在性**：使用 `os.path.isfile()` 檢查（`src/doc2pdf/core.py:80-81`）
2. **格式支援**：檢查副檔名是否在 `SUPPORTED_EXTENSIONS = {".doc", ".docx"}` 中（`src/doc2pdf/core.py:83-84`）

**原則**: 驗證失敗時拋出具體的 `InputError`，不靜默忽略。批次模式下，單一檔案驗證失敗不影響其他檔案的轉換。

## 目錄輸出策略

批次轉換支援兩種輸出模式：

1. **預設模式**（無 `-o`）：在每個來源目錄下建立 `doc2pdf/` 子目錄，與原始腳本行為一致（`src/doc2pdf/core.py:116-117`）
2. **自訂模式**（有 `-o`）：鏡像來源目錄結構於指定的輸出目錄下（`src/doc2pdf/core.py:112-114`）

**原則**: 不修改來源目錄結構（預設模式下只新增 `doc2pdf/` 子目錄）。轉換完成後嘗試清理空目錄（`src/doc2pdf/core.py:130-132`）。

## 後端選擇優先權

`resolve_backend()` 依以下順序選取後端（`src/doc2pdf/core.py:38-53`）：

1. 若指定 `--backend word` → 強制使用 WordBackend（僅限 Windows）
2. 若指定 `--backend libreoffice` → 強制使用 LibreOfficeBackend
3. 自動模式：逐一檢查 WordBackend → LibreOfficeBackend 是否 `is_available()`，傳回第一個可用的
4. 若無任何後端可用 → 拋出 `BackendNotFoundError`
