"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_find_items_no_filter_returns_all_unclaimed(sample_db):
    """狀況 2：不傳篩選條件時，依 id 升冪回傳全部待認領物品。"""
    result = repository.find_items(sample_db)
    assert result == [
        {"id": 1, "category": "雨傘", "location": "圖書館"},
        {"id": 2, "category": "水壺", "location": "餐廳"},
        {"id": 3, "category": "雨傘", "location": "教室"},
    ]


def test_find_items_by_category_and_location(sample_db):
    """狀況 3：同時指定 category 與 location，回傳交集結果。"""
    result = repository.find_items(sample_db, category="雨傘", location="圖書館")
    assert result == [
        {"id": 1, "category": "雨傘", "location": "圖書館"},
    ]

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_category_stats_includes_empty_categories(db):
    """抓 P-R1：資料庫完全沒物品時，統計表仍須列出所有類別且件數為 0。"""
    stats = repository.category_stats(db)
    assert len(stats) > 0
    assert all(
        row["總件數"] == 0 and row["待認領"] == 0 and row["已認領"] == 0
        for row in stats
    )


def test_find_items_excludes_claimed_items(sample_db):
    """抓 P-R2：物品被認領後，find_items 查詢時不能再出現該物品。"""
    repository.mark_claimed(sample_db, 1, "王小明")
    result = repository.find_items(sample_db)
    assert result == [
        {"id": 2, "category": "水壺", "location": "餐廳"},
        {"id": 3, "category": "雨傘", "location": "教室"},
    ]


def test_mark_claimed_already_claimed_returns_false(sample_db):
    """抓 P-R3：已認領的物品不能再被標記為已認領，且原認領人不可被覆蓋。"""
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "陳大華") is False
    assert repository.get_item(sample_db, 1)["claimer"] == "王小明"

# ---------------- W12 第⼀輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

# -------------- W14 第一輪 --------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names
