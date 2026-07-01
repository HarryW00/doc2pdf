# 錯誤處理慣例

## 自訂異常階層

所有 doc2pdf 異常繼承自 `Doc2PdfError`（`src/doc2pdf/exceptions.py:5`）：

- `BackendNotFoundError` — 無可用轉換後端
- `ConversionError` — 後端層轉換失敗
- `InputError` — 使用者輸入錯誤（檔案不存在、不支援的格式）

**理由**: 明確的異常階層讓 CLI 層能根據異常類型決定退出碼，而非依賴字串比對。

**範例**（`src/doc2pdf/cli.py:57-68`）：
```python
except BackendNotFoundError:
    return 3
except InputError:
    return 2
except Doc2PdfError:
    return 1
```

## 退出碼規範

| 退出碼 | 含義 | 拋出例外 |
|--------|------|---------|
| 0 | 成功 | — |
| 1 | 一般錯誤 | `Doc2PdfError` / `ConversionError` / 未預期例外 |
| 2 | 輸入錯誤 | `InputError` |
| 3 | 後端不可用 | `BackendNotFoundError` |

**理由**: 統一的退出碼讓 shell 腳本與 CI 流程能可靠判斷結果。

## 後端錯誤不中斷批次

批次模式下，單一檔案轉換失敗不會終止整個批次。`convert_directory` 捕捉每個 `convert_file` 的例外並記錄錯誤後繼續處理其他檔案（`src/doc2pdf/core.py:124-128`）。

**理由**: 使用者在批次轉換大量檔案時，部分檔案損壞不應阻塞整個目錄的處理。
