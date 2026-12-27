"""zh-text-tools：中文文字處理小工具。"""
import re

__version__ = "0.1.0"
__all__ = ["count_chinese", "count_words", "to_fullwidth", "extract_chinese", "punctuation_normalize"]

_CHINESE = re.compile(r"[一-鿿]")

def count_chinese(text: str) -> int:
    """計算中文字數。"""
    return len(_CHINESE.findall(text))

def count_words(text: str) -> int:
    """中文字數 + 英文單字數（粗估字數）。"""
    return count_chinese(text) + len(re.findall(r"[A-Za-z]+", text))

def to_fullwidth(text: str) -> str:
    """半形英數與標點轉全形。"""
    out = []
    for ch in text:
        o = ord(ch)
        if o == 0x20:
            out.append("　")
        elif 0x21 <= o <= 0x7E:
            out.append(chr(o + 0xFEE0))
        else:
            out.append(ch)
    return "".join(out)

def extract_chinese(text: str) -> str:
    """只保留中文字。"""
    return "".join(_CHINESE.findall(text))

def punctuation_normalize(text: str) -> str:
    """英文標點換成中文標點（句號、逗號、問號、驚嘆號）。"""
    table = {".": "。", ",": "，", "?": "？", "!": "！", ":": "：", ";": "；"}
    return "".join(table.get(ch, ch) for ch in text)
