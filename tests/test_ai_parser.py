"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, expected", [
    ("查詢|水壺|餐廳", "我掉了一個水壺在餐廳", {
        "action": "查詢",
        "category": "水壺",
        "location": "餐廳",
        "item_id": None,
    }),
    ("登記|未知|未知", "我想認領 99 號，但 AI 瞎猜 5 號", {
        "action": "登記",
        "category": "未知",
        "location": "未知",
        "item_id": 99,
    }),
])
def test_parse_reply_fields_and_item_id(reply, user_text, expected):
    assert ai_parser.parse_reply(reply, user_text) == expected


def test_keyword_ask_prefers_query_over_found_and_extracts_entities(monkeypatch):
    monkeypatch.setattr(ai_parser, "CATEGORIES", ["雨傘", "水壺", "學生證", "耳機", "鑰匙", "其他"])
    monkeypatch.setattr(ai_parser, "LOCATIONS", ["圖書館", "餐廳", "體育館", "教室", "操場"])
    ask = ai_parser.make_keyword_ask()

    assert ask("有人撿到我的雨傘嗎？我找很久了") == "查詢|雨傘|未知"


# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 測試 AI 回覆的類別欄位出現多個合法類別時，必須取字串中最先出現的那一個
@pytest.mark.parametrize("reply, expected_category", [
    ("登記|水壺和雨傘|圖書館", "水壺"),
    ("登記|雨傘和水壺|圖書館", "雨傘"),
])
def test_parse_reply_picks_earliest_category_when_multiple_present(monkeypatch, reply, expected_category):
    monkeypatch.setattr(ai_parser, "CATEGORIES", ["雨傘", "水壺", "學生證", "耳機", "鑰匙", "其他"])
    result = ai_parser.parse_reply(reply, "我掉了水壺和雨傘")
    assert result["category"] == expected_category

# ---------------- W12 第一輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected
    # -------------- W14 第一輪 --------------
@pytest.mark.parametrize(
    "text, expected",
    [
        ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
        ("有人撿到學生卡嗎", "查詢|學生證|未知"),
        ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
    ],
)
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected