# Từ điển dữ liệu (data dictionary)

Các bảng trong `data/interim/` do `src/io.py` tạo ra (chạy `python -m src.io`). Đây là dữ liệu **mới đọc, chưa làm sạch**: các ghi chú "→ sXX" là việc làm sạch ở GĐ3.
Tỉ lệ thiếu tính bằng code (NaN hoặc list rỗng); chuỗi rỗng `""` ghi riêng ở cột ghi chú.

## Quan hệ giữa các bảng

```
users (user_id) ──1:n── user_items (user_id, item_id) ──n:1── items (item_id)
   │                            │ item_id = id (khớp 83,7% game / 83,3% dòng)
   └──1:n── reviews (user_id, item_id)          games (id) ──── bundle_items (item_id) ──n:1── bundles (bundle_id)
```
- Nối bảng luôn bằng **id dạng chuỗi**, không bằng tên game (14,7% game khớp id nhưng khác tên, ví dụ `Call of Duty 2` / `Call of Duty® 2`).
- Tỉ lệ khớp chi tiết: chạy `python -m src.check_keys`, kết quả ghi trong `PROGRESS.md`.

## user_items — 5.153.209 dòng, mỗi dòng một cặp (user, game sở hữu)
Nguồn: `australian_users_items.json.gz`, bung cột `items`.

| cột | kiểu | ý nghĩa | đơn vị | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|---|
| user_id | category | định danh user | | 0% | `76561197970982479` | hai dạng: SteamID 17 chữ số (63%) hoặc tên tự đặt (37%) → luôn là chuỗi |
| item_id | category | định danh game | | 0% | `10` | 16,3% số game không có trong `games` (app thử nghiệm như Dota 2 Test, hoặc game thiếu metadata như Skyrim) → s21 |
| playtime_forever | int32 | tổng thời gian đã chơi | phút | 0% | `6` | 0 = có game nhưng chưa mở; phân bố xem ở s14 |
| playtime_2weeks | int32 | thời gian chơi trong 2 tuần trước lúc thu thập | phút | 0% | `0` | |
- Khóa: (user_id, item_id). Chưa xử lý 684 user bị lặp → s21.

## users — 88.310 dòng, mỗi dòng một user (kể cả user có 0 game)

| cột | kiểu | ý nghĩa | đơn vị | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|---|
| user_id | str | định danh user | | 0% | `76561197970982479` | 87.626 giá trị duy nhất → 684 dòng lặp |
| steam_id | str | SteamID 17 chữ số | | 0% | `76561197970982479` | luôn dạng số, kể cả khi user_id là tên tự đặt |
| items_count | int64 | số game sở hữu | game | 0% | `277` | luôn bằng số dòng của user trong user_items; 16.806 user (19%) có 0 game |

## items — 10.978 dòng, mỗi dòng một game xuất hiện trong thư viện user

| cột | kiểu | ý nghĩa | thiếu | ví dụ |
|---|---|---|---|---|
| item_id | str | định danh game | 0% | `10` |
| item_name | str | tên game theo file thư viện | 0% | `Counter-Strike` |

## reviews — 59.305 dòng, mỗi dòng một review
Nguồn: `australian_user_reviews.json.gz`, bung cột `reviews`. 25.799 user, mọi user đều có trong `users`.

| cột | kiểu | ý nghĩa | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|
| user_id | str | người viết | 0% | `76561197970982479` | |
| item_id | str | game được review | 0% | `1250` | 86,8% có trong `games` |
| recommend | bool | user có khuyên dùng không (tín hiệu rõ ràng) | 0% | `True` | 88,5% True → mất cân bằng lớp |
| review | str | nội dung review | 0% | `Simple yet with great replayability…` | 0,06% rỗng; dùng cho Naive Bayes ở s39 |
| posted | str | ngày đăng | 0% | `Posted November 5, 2011.` | 17% thiếu năm (`Posted February 3.`) → s19 |
| last_edited | str | ngày sửa | 0% | `""` | 90% là chuỗi rỗng |
| helpful | str | số người thấy hữu ích | 0% | `No ratings yet` | dạng câu chữ; 51% `No ratings yet` → s20 |
| funny | str | số người thấy hài hước | 0% | `""` | 86% là chuỗi rỗng |

## games — 32.135 dòng, mỗi dòng một game trên Steam Store
Nguồn: `steam_games.json.gz` (đã bỏ cột `reviews_url`).

| cột | kiểu | ý nghĩa | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|
| id | str | định danh game, nối với `item_id` | 2 dòng | `761140` | 4 dòng trùng id → s21 |
| app_name | str | tên game | 0% | `Lost Summoner Kitty` | có ký hiệu ®, ™ |
| title | str | tên hiển thị | 6,4% | `Lost Summoner Kitty` | |
| genres | list[str] | thể loại (đa trị) | 10,2% | `['Action', 'Casual', 'Indie', …]` | one-hot → s22 |
| tags | list[str] | tag do cộng đồng gắn (đa trị) | 0,5% | `['Strategy', 'Action', …]` | đặc trưng chính cho content-based |
| specs | list[str] | tính năng (single-player, co-op…) | 2,1% | `['Single-player']` | |
| developer | str | nhà phát triển | 10,3% | `Kotoshiro` | |
| publisher | str | nhà phát hành | 25,1% | `Kotoshiro` | |
| release_date | str | ngày phát hành | 6,4% | `2018-01-04` | có giá trị lạ (`Soon..`, `2017`) → s19 |
| price | string | giá | 4,3% | `4.99` | trộn số/chữ (`Free To Play`, `Free to Play`…) → s18 |
| discount_price | float64 | giá khuyến mãi | 99,3% | `4.49` | bỏ khỏi đặc trưng |
| early_access | bool | đang truy cập sớm (chưa hoàn thiện) | 0% | `False` | |
| metascore | string | điểm Metacritic | 91,7% | `96` | trộn số/chữ; quá thiếu → bỏ |
| sentiment | str | đánh giá tổng hợp của Steam | 22,3% | `Mostly Positive` | nhãn thứ bậc (Mixed, Positive, Very Positive…) |
| url | str | link Steam Store | 0% | `http://store.steampowered.com/app/761140/…` | dùng cho demo |

## bundles — 615 dòng, mỗi dòng một gói game

| cột | kiểu | ý nghĩa | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|
| bundle_id | str | định danh gói | 0% | `450` | |
| bundle_name | str | tên gói | 0% | `Dharker Studio 2015 Complete` | |
| bundle_price | str | giá gốc | 0% | `$73.86` | chuỗi có `$` |
| bundle_final_price | str | giá sau giảm | 0% | `$66.46` | chuỗi có `$` |
| bundle_discount | str | mức giảm | 0% | `10%` | chuỗi có `%` |
| bundle_url | str | link gói | 0% | `http://store.steampowered.com/bundle/450/…` | |

## bundle_items — 3.525 dòng, mỗi dòng một cặp (gói, game)

| cột | kiểu | ý nghĩa | thiếu | ví dụ | ghi chú |
|---|---|---|---|---|---|
| bundle_id | str | gói chứa game | 0% | `450` | |
| item_id | str | game trong gói | 0% | `326950` | 83,4% có trong `games` |
| item_name | str | tên game | 0% | `Sword of Asumi` | |
| genre | str | thể loại | 0% | `Adventure, Indie, RPG` | một chuỗi nối bằng dấu phẩy, khác `games.genres` là list |
| discounted_price | str | giá game trong gói | 0% | `$8.99` | |
| item_url | str | link game | 0% | `http://store.steampowered.com/app/326950` | |
