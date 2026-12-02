"""Đọc các file dữ liệu thô của Steam."""
import ast
import gzip
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent  # thư mục gốc repo (cha của src/)
RAW_DIR = ROOT / "data" / "raw"
INTERIM_DIR = ROOT / "data" / "interim"


def read_gz_dicts(path: Path, limit: int | None = None) -> list[dict]:
    """Đọc file .json.gz kiểu dict-Python, mỗi dòng một đối tượng.

    Input:  path  - đường dẫn file .gz
            limit - nếu có, chỉ đọc tối đa `limit` dòng đầu (để thử nhanh)
    Output: list các dict, mỗi dict ứng với một dòng của file
    """
    rows = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            rows.append(ast.literal_eval(line))
            if limit is not None and len(rows) >= limit:
                break
    return rows


def explode_nested(df: pd.DataFrame, col: str, key: str = "user_id") -> pd.DataFrame:
    """Bung cột chứa list các dict thành bảng dài.

    Input:  df  - bảng có cột `key` và cột `col` (mỗi ô là list các dict)
            col - tên cột cần bung, ví dụ "items" hoặc "reviews"
            key - cột định danh được nhân bản theo mỗi phần tử
    Output: bảng gồm cột `key` + mọi trường của dict; list rỗng bị bỏ
    """
    long = df[[key, col]].explode(col, ignore_index=True)
    long = long.dropna(subset=[col]).reset_index(drop=True)
    detail = pd.DataFrame(long[col].tolist())
    detail.insert(0, key, long[key].to_numpy())
    return detail


def build_reviews(rows: list[dict]) -> pd.DataFrame:
    """Bung list reviews thành bảng, mỗi dòng một review.

    Input:  rows - list dict đọc từ australian_user_reviews
    Output: user_id, item_id, recommend (bool), review, posted, last_edited, helpful, funny
    Ghi chú: posted/helpful/funny còn ở dạng chữ, làm sạch ở GĐ3.
    """
    reviews = explode_nested(pd.DataFrame(rows), "reviews")
    reviews["recommend"] = reviews["recommend"].astype(bool)
    return reviews


def build_games(rows: list[dict]) -> pd.DataFrame:
    """Chuyển steam_games thành bảng, mỗi dòng một game.

    Input:  rows - list dict đọc từ steam_games
    Output: bảng các cột gốc; genres/tags/specs giữ dạng list (thuộc tính đa trị)
    Ghi chú: price, release_date, metascore còn ở dạng gốc, làm sạch ở GĐ3.
    """
    games = pd.DataFrame(rows)
    games = games.drop(columns=["reviews_url"], errors="ignore")
    # price, metascore trộn số và chữ → Parquet cần một kiểu mỗi cột, tạm lưu dạng chuỗi
    for col in ["price", "metascore"]:
        games[col] = games[col].astype("string")
    return games


def build_bundles(rows: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tách bundle_data thành bảng bundle và bảng (bundle, game).

    Input:  rows - list dict đọc từ bundle_data
    Output: (bundles, bundle_items)
            bundles:      bundle_id, bundle_name, giá, giảm giá (dạng chữ gốc)
            bundle_items: bundle_id + các trường của từng game trong bundle
    """
    df = pd.DataFrame(rows)
    bundles = df.drop(columns=["items"])
    bundle_items = explode_nested(df, "items", key="bundle_id")
    return bundles, bundle_items


def main_games() -> None:
    """Đọc steam_games + bundle_data và lưu Parquet."""
    games = build_games(read_gz_dicts(RAW_DIR / "steam_games.json.gz"))
    bundles, bundle_items = build_bundles(read_gz_dicts(RAW_DIR / "bundle_data.json.gz"))
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    games.to_parquet(INTERIM_DIR / "games.parquet", index=False)
    bundles.to_parquet(INTERIM_DIR / "bundles.parquet", index=False)
    bundle_items.to_parquet(INTERIM_DIR / "bundle_items.parquet", index=False)

    print("games:", games.shape)
    print("số ô thiếu (NaN) mỗi cột:")
    print(games.isna().sum().to_string())
    print("id thiếu:", games["id"].isna().sum(), "| id trùng:", games["id"].duplicated(keep=False).sum())
    print("bundles:", bundles.shape, "| bundle_items:", bundle_items.shape)
    print("cột bundle_items:", list(bundle_items.columns))


def build_user_items(rows: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Bung list items thành bảng dài.

    Input:  rows - list dict đọc từ australian_users_items
    Output: (user_items, users, items)
            user_items: user_id, item_id, playtime_forever, playtime_2weeks (bỏ dòng rỗng)
            users:      user_id, steam_id, items_count (giữ cả user có 0 game)
            items:      item_id, item_name (mỗi game một dòng)
    Ghi chú: chưa xử lý user lặp, để dành cho bước làm sạch (GĐ3).
    """
    df = pd.DataFrame(rows)
    users = df[["user_id", "steam_id", "items_count"]].copy()
    detail = explode_nested(df, "items")

    items = detail[["item_id", "item_name"]].drop_duplicates("item_id").reset_index(drop=True)
    user_items = detail.drop(columns="item_name")
    user_items["user_id"] = user_items["user_id"].astype("category")
    user_items["item_id"] = user_items["item_id"].astype("category")
    user_items["playtime_forever"] = user_items["playtime_forever"].astype("int32")
    user_items["playtime_2weeks"] = user_items["playtime_2weeks"].astype("int32")
    return user_items, users, items


def main_reviews() -> None:
    """Đọc file reviews thô và lưu data/interim/reviews.parquet."""
    raw = read_gz_dicts(RAW_DIR / "australian_user_reviews.json.gz")
    print("số dòng thô:", len(raw), "| không có review:", sum(1 for r in raw if not r["reviews"]))
    reviews = build_reviews(raw)
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    reviews.to_parquet(INTERIM_DIR / "reviews.parquet", index=False)
    print("reviews:", reviews.shape)
    print(reviews.dtypes.to_string())
    print("tỉ lệ recommend:", round(reviews["recommend"].mean(), 3))
    print(reviews.drop(columns="review").head(3).to_string())


def main_items() -> None:
    """Đọc file thư viện thô (~2,5 phút) và lưu 3 bảng Parquet."""
    import time

    t0 = time.perf_counter()
    rows = read_gz_dicts(RAW_DIR / "australian_users_items.json.gz")
    print(f"đọc xong {len(rows)} dòng sau {time.perf_counter() - t0:.0f}s")

    user_items, users, items = build_user_items(rows)
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    user_items.to_parquet(INTERIM_DIR / "user_items.parquet", index=False)
    users.to_parquet(INTERIM_DIR / "users.parquet", index=False)
    items.to_parquet(INTERIM_DIR / "items.parquet", index=False)

    print("user_items:", user_items.shape, f"{user_items.memory_usage(deep=True).sum() / 1e6:.0f} MB RAM")
    print("users:", users.shape, "| items:", items.shape)
    print(user_items.dtypes.to_string())
    print(user_items.head(3).to_string())

    t1 = time.perf_counter()
    pd.read_parquet(INTERIM_DIR / "user_items.parquet")
    print(f"đọc lại Parquet mất {time.perf_counter() - t1:.1f}s")


if __name__ == "__main__":
    import sys

    # cách chạy: python -m src.io items | reviews | games   (không ghi gì = chạy tất cả)
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target in ("items", "all"):
        main_items()
    if target in ("reviews", "all"):
        main_reviews()
    if target in ("games", "all"):
        main_games()
