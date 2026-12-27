import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from zh_text_tools import count_chinese, count_words, to_fullwidth, extract_chinese, punctuation_normalize

def test_count_chinese():
    assert count_chinese("你好世界 hello") == 4
    assert count_chinese("abc") == 0

def test_count_words():
    assert count_words("你好 hello world") == 4

def test_to_fullwidth():
    assert to_fullwidth("abc123") == "ａｂｃ１２３"
    assert to_fullwidth("你好") == "你好"

def test_extract_chinese():
    assert extract_chinese("a你b好c") == "你好"

def test_punctuation_normalize():
    assert punctuation_normalize("好,真的嗎?") == "好，真的嗎？"

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("✔", name)
    print("全部測試通過")
