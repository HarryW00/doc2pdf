# Backend 層設計原則

## 後端抽象介面

Backend 層透過抽象基底類別 `Backend`（`src/doc2pdf/backend/__init__.py:6`）定義統一的轉換介面，所有實作後端都繼承此類別。

**原則**: 轉換邏輯與後端選擇邏輯完全分離。`core.py` 只依賴 `Backend` 介面，不依賴任何實作細節。

## 後端實作隔離

每個後端獨立一個檔案：

- `WordBackend`（`src/doc2pdf/backend/word.py:11`）— 僅 Windows，使用 win32com
- `LibreOfficeBackend`（`src/doc2pdf/backend/libreoffice.py:13`）— 跨平台，透過 subprocess 呼叫 soffice

**原則**: 不存在的後端不應阻礙套件載入。WordBackend 在 `is_available()` 中使用 try/except 方式檢查 pywin32 是否可匯入（`src/doc2pdf/backend/word.py:17-22`），而非在模組頂層直接 import。這樣在 macOS/Linux 上即使沒有 pywin32，整個套件仍可正常載入。

## 單次連線生命週期

**原則**: 每次 `convert()` 呼叫建立並銷毀自己的後端連線，不保留跨呼叫的全域狀態。

- WordBackend：每次 `convert()` 建立新的 `Word.Application` 實例，轉換完成後在 `finally` 區塊中關閉文件並結束應用程式（`src/doc2pdf/backend/word.py:28-55`）
- LibreOfficeBackend：每次 `convert()` 透過 subprocess 啟動新的 `soffice` 行程（`src/doc2pdf/backend/libreoffice.py:24-72`）

## 後端可用性偵測

後端透過 `is_available()` 方法自我報告可用性：
- WordBackend：檢查 `sys.platform == "win32"` 且 `win32com.client` 可匯入
- LibreOfficeBackend：檢查 `shutil.which("soffice")` 是否傳回路徑

**原則**: 後端選擇由 `core.py` 中的 `resolve_backend()` 統一處理，依優先順序：Windows 上 Word → LibreOffice → 拋出 `BackendNotFoundError`（`src/doc2pdf/core.py:21-55`）。
