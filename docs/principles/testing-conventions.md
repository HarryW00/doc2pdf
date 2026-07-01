# 測試慣例

## MockBackend 測試策略

後端測試使用 `MockBackend`（`tests/conftest.py:11-29`）模擬真實後端行為，不依賴實際安裝的 Microsoft Word 或 LibreOffice。

**範例**（`tests/test_core.py:51-54`）：
```python
def test_convert_file_success(self, tmp_path, mock_backend):
    doc = tmp_path / "test.doc"
    doc.write_text("dummy content")
    result = convert_file(str(doc), str(tmp_path / "test.pdf"), backend=mock_backend)
    assert result is True
```

## 測試分層

測試依被測試模組拆分為兩個檔案：

- `tests/test_core.py` — 測試 `resolve_backend`、`convert_file`、`convert_directory`
- `tests/test_cli.py` — 測試 `build_parser` 的引數解析與 `main` 的退出碼

## 無外部依賴測試

測試僅使用 Python 標準函式庫與 pytest，不使用 pytest-mock 或其他第三方插件。

模擬採用兩種方式：
1. `unittest.mock.patch` — 用於 `resolve_backend` 測試中模擬 `WordBackend.is_available` [INFERRED]
2. 依賴注入 — 將 `MockBackend` 直接傳入 `convert_file` 與 `convert_directory`
