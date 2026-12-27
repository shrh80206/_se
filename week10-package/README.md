# 第10週：Python 套件 zh-text-tools

中文文字處理小工具，已發布到 PyPI（Python 套件庫）：https://pypi.org/project/zh-text-tools/0.1.0/ ，安裝指令 `pip install zh-text-tools`。

## 功能
- `count_chinese(text)`：計算中文字數
- `count_words(text)`：中文字數 + 英文單字數
- `to_fullwidth(text)`：半形英數轉全形
- `extract_chinese(text)`：只保留中文字
- `punctuation_normalize(text)`：英文標點換中文標點

## 使用
```python
from zh_text_tools import count_chinese, to_fullwidth
count_chinese("你好世界 hello")  # 4
to_fullwidth("abc123")           # ａｂｃ１２３
```

## 專案結構
```
pyproject.toml          套件設定（名稱、版本、作者）
src/zh_text_tools/      套件本體（src 佈局）
tests/test_tools.py     測試
```

## 本機測試與打包
```bash
python3 tests/test_tools.py
pip install build
python3 -m build        # 產生 dist/*.whl 與 dist/*.tar.gz
```

## 發布到 PyPI 的步驟
1. 到 pypi.org 註冊帳號，開啟兩階段驗證，建立 API token（介面金鑰）。
2. 安裝上傳工具：`pip install twine`
3. 先上傳到測試站驗證：`twine upload --repository testpypi dist/*`
4. 到 test.pypi.org 確認套件頁面正常，`pip install -i https://test.pypi.org/simple/ zh-text-tools` 試裝。
5. 正式上傳：`twine upload dist/*`，輸入帳號與 API token。
6. 之後別人就能 `pip install zh-text-tools` 安裝。

注意：套件名稱在 PyPI 上必須唯一，若已被註冊要改名（例如加帳號前綴）。

## 實際執行結果
測試（`python3 tests/test_tools.py`）：
```
✔ test_count_chinese
✔ test_count_words
✔ test_to_fullwidth
✔ test_extract_chinese
✔ test_punctuation_normalize
全部測試通過
```
打包（`python3 -m build`）：成功產生 `dist/zh_text_tools-0.1.0-py3-none-any.whl` 與 `dist/zh_text_tools-0.1.0.tar.gz`，打包驗證完成，並已發布到 PyPI：https://pypi.org/project/zh-text-tools/0.1.0/ 。
