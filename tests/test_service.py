"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest
import repository
import service
from config import MAX_CLAIMS_PER_PERSON

# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_search_no_match_returns_ok_with_empty_list(sample_db):
    result = service.search(sample_db, category="耳機")
    assert result["ok"] is True
    assert result["data"]["items"] == []


@pytest.mark.parametrize("claimer", ["", "   ", None])
def test_claim_blank_claimer_is_rejected(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


@pytest.mark.parametrize("claimer", ["", "   ", None])
def test_claim_blank_claimer_keeps_item_unclaimed(sample_db, claimer):
    service.claim(sample_db, 1, claimer)
    assert repository.get_item(sample_db, 1)["status"] == "待認領"


def test_handle_message_register_with_fake_ai(db, fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    result = service.handle_message(db, "我在餐廳撿到一張學生證", "王小明", ask)
    assert result["ok"] is True
    item = repository.get_item(db, result["data"]["id"])
    assert (item["category"], item["location"]) == ("學生證", "餐廳")

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# P-S1：每人上限，剛好滿額後不能再認領
def test_claim_over_limit_is_rejected(db):
    for _ in range(MAX_CLAIMS_PER_PERSON + 1):
        repository.add_item(db, "雨傘", "圖書館", "測試用")
    for item_id in range(1, MAX_CLAIMS_PER_PERSON + 1):
        assert service.claim(db, item_id, "王小明")["ok"] is True
    assert service.claim(db, MAX_CLAIMS_PER_PERSON + 1, "王小明")["ok"] is False


# P-S2：描述長度 50 字是邊界（50 可以、51 不行）
@pytest.mark.parametrize("length, expected_ok", [
    (50, True),
    (51, False),
])
def test_report_found_description_length_boundary(db, length, expected_ok):
    result = service.report_found(db, "雨傘", "圖書館", "字" * length)
    assert result["ok"] is expected_ok


# P-S3：地點不在清單內要被擋下
def test_report_found_unknown_location_is_rejected(db):
    assert service.report_found(db, "雨傘", "月球")["ok"] is False

# ---------------- W12 第⼀輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3


# -------------- W14 第一輪 --------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]