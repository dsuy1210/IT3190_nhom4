"""s11: đo tỉ lệ khớp khóa (key match rate) giữa các bảng trong data/interim/."""
import pandas as pd

from src.io import INTERIM_DIR


def normalize_key(s: pd.Series) -> pd.Series:
    """Đưa cột khóa về cùng một dạng để so sánh: chuỗi, bỏ khoảng trắng hai đầu."""
    return s.astype("string").str.strip()


def match_rate(keys: pd.Series, ref: pd.Series) -> tuple[float, float]:
    """Tỉ lệ giá trị của `keys` có xuất hiện trong `ref`.

    Input:  keys - cột khóa của bảng cần kiểm tra (có thể lặp, ví dụ user_items.item_id)
            ref  - cột khóa của bảng tham chiếu (ví dụ games.id)
    Output: (theo giá trị khác nhau, theo số dòng)
    """
    keys = normalize_key(keys)
    ref_set = set(normalize_key(ref).dropna())
    by_row = keys.isin(ref_set).mean()
    by_unique = keys.drop_duplicates().isin(ref_set).mean()
    return by_unique, by_row


def main() -> None:
    user_items = pd.read_parquet(INTERIM_DIR / "user_items.parquet")
    users = pd.read_parquet(INTERIM_DIR / "users.parquet")
    items = pd.read_parquet(INTERIM_DIR / "items.parquet")
    reviews = pd.read_parquet(INTERIM_DIR / "reviews.parquet")
    games = pd.read_parquet(INTERIM_DIR / "games.parquet")
    bundle_items = pd.read_parquet(INTERIM_DIR / "bundle_items.parquet")

    print("kiểu dữ liệu khóa:", user_items["item_id"].dtype, "|", games["id"].dtype, "|", reviews["item_id"].dtype)
    print("mẫu item_id thư viện:", list(user_items["item_id"].cat.categories[:3]), "| mẫu games.id:", list(games["id"].dropna()[:3]))

    checks = [
        ("user_items.item_id → games.id", user_items["item_id"], games["id"]),
        ("reviews.item_id    → games.id", reviews["item_id"], games["id"]),
        ("bundle_items.item_id → games.id", bundle_items["item_id"], games["id"]),
        ("reviews.item_id    → user_items.item_id", reviews["item_id"], items["item_id"]),
        ("reviews.user_id    → users.user_id", reviews["user_id"], users["user_id"]),
    ]
    print(f"{'cặp khóa':42s} {'theo giá trị':>12s} {'theo dòng':>10s}")
    for name, keys, ref in checks:
        u, r = match_rate(keys, ref)
        print(f"{name:42s} {u:12.1%} {r:10.1%}")

    # cùng item_id nhưng tên khác nhau giữa thư viện và steam_games?
    g = games.dropna(subset=["id"]).drop_duplicates("id").assign(id=lambda d: normalize_key(d["id"]))
    m = items.assign(item_id=normalize_key(items["item_id"])).merge(g[["id", "app_name"]], left_on="item_id", right_on="id")
    diff = m[m["item_name"].str.strip() != m["app_name"].astype("string").str.strip()]
    print(f"game khớp id: {len(m)} | tên khác nhau: {len(diff)} ({len(diff) / len(m):.1%})")
    print(diff[["item_id", "item_name", "app_name"]].head(5).to_string())

    # hai dạng user_id
    is_steamid = users["user_id"].str.fullmatch(r"\d{17}")
    print(f"user_id dạng 17 chữ số: {is_steamid.mean():.1%} | dạng tên tự đặt: {(~is_steamid).mean():.1%}")
    print("mẫu tên tự đặt:", list(users.loc[~is_steamid, "user_id"].head(3)))


if __name__ == "__main__":
    main()
