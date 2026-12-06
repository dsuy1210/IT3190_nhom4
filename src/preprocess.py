import pandas as pd
import numpy as np


def kcore(df: pd.DataFrame, k_user: int = 10, k_item: int = 5) -> pd.DataFrame:
    """Lọc lặp tới khi mọi user có >= k_user game và mọi game có >= k_item user.

    Input:  df - bảng có cột user_id, item_id (đã bỏ cặp 0 phút)
    Output: bảng đã lọc, index đánh lại từ 0
    """
    while True:
        n_before = len(df)
        item_cnt = df.groupby("item_id", observed=True)["user_id"].transform("size")
        df = df[item_cnt >= k_item]
        user_cnt = df.groupby("user_id", observed=True)["item_id"].transform("size")
        df = df[user_cnt >= k_user]
        if len(df) == n_before:
            break
    return df.reset_index(drop=True)


def build_signal(user_items: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tách bảng sở hữu và bảng tín hiệu từ user_items.

    Input:  user_items - cột user_id, item_id, playtime_forever (phút)
    Output: (owned, signal)
            owned:  user_id, item_id, mọi cặp sở hữu kể cả 0 phút
                    (chỉ dùng để loại game đã có khi gợi ý)
            signal: user_id, item_id, score, chỉ cặp playtime_forever > 0,
                    score = log1p(playtime_forever)
    """
    df = user_items.drop_duplicates(subset=["user_id", "item_id"], ignore_index=True)
    owned = df[["user_id", "item_id"]]
    signal = df[df["playtime_forever"] > 0]
    signal = signal[["user_id", "item_id"]].assign(score=np.log1p(df["playtime_forever"]))
    return owned, signal