"""0D（加分題 A）：整合測試。從「一句話」經過假 AI，一路測到資料庫。

上面是老師的範例；請加上你的測試。
"""
import service


# ---------------- 範例（老師提供）----------------
def test_register_by_sentence(db, fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    result = service.handle_message(db, "我在餐廳撿到一張學生證", "", ask)
    assert result["ok"] is True


# ---------------- 請從這裡開始加 ----------------
def test_register_then_search_finds_item(db, fake_ai):
    """一句話登記後，再用一句話查詢，找得到剛登記的東西。"""
    ask = fake_ai({
        "我在圖書館撿到一把雨傘": "登記|雨傘|圖書館",
        "請問圖書館有雨傘嗎？": "查詢|雨傘|圖書館",
    })

    reg_res = service.handle_message(db, "我在圖書館撿到一把雨傘", "", ask)
    assert reg_res["ok"] is True
    created_id = reg_res["data"]["id"]

    search_res = service.handle_message(db, "請問圖書館有雨傘嗎？", "", ask)
    assert search_res["ok"] is True
    found_ids = [item["id"] for item in search_res["data"]["items"]]
    assert created_id in found_ids


def test_claim_item_two_succeeds_then_duplicate_fails(db, fake_ai):
    """用一句話認領 2 號成功；另一個人用同一句話認領就失敗。"""
    ask = fake_ai({
        "登記 1 號": "登記|水壺|餐廳",
        "登記 2 號": "登記|學生證|圖書館",
        "我要認領 2 號": "認領|未知|未知|2",
    })

    res1 = service.handle_message(db, "登記 1 號", "", ask)
    res2 = service.handle_message(db, "登記 2 號", "", ask)
    assert res1["ok"] is True
    assert res2["ok"] is True
    assert res2["data"]["id"] == 2

    first_claim = service.handle_message(db, "我要認領 2 號", "小明", ask)
    assert first_claim["ok"] is True
    assert first_claim["data"]["id"] == 2

    second_claim = service.handle_message(db, "我要認領 2 號", "小華", ask)
    assert second_claim["ok"] is False
    assert "已經被認領了" in second_claim["message"]


def test_unrelated_message(db, fake_ai):
    """與系統無關的話（「幫我推薦晚餐」）。"""
    ask = fake_ai({
        "幫我推薦晚餐": "未知|未知|未知",
    })

    result = service.handle_message(db, "幫我推薦晚餐", "", ask)
    assert result["ok"] is False
    assert "看不懂" in result["message"]


def test_ai_no_reply(db, fake_ai):
    """AI 沒有回覆（假 AI 的表上沒有這句話）。"""
    ask = fake_ai({})

    result = service.handle_message(db, "這句話不在假 AI 表裡", "", ask)
    assert result["ok"] is False


def test_blank_input(db, fake_ai):
    """使用者什麼都沒打（只有空白）。"""
    ask = fake_ai({})

    result = service.handle_message(db, "   ", "", ask)
    assert result["ok"] is False
    assert "請輸入內容" in result["message"]