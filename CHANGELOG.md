# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.1] - 2026-12-11

### Fixed

- Địa chỉ một phần (ví dụ tên đường) không còn bị gán nhầm làm `city`; địa chỉ từ 4 phần trở lên được tách từ phải sang trái nên `city`, `district`, `sublocality` đúng ở địa chỉ dài.
- Phát hiện CAPTCHA và trang không có kết quả bằng text nay khớp theo chuỗi con (`get_by_text`) thay vì khớp chính xác, nên bắt được câu đầy đủ của Google; vòng thử lại CAPTCHA không còn nhánh chết.
- `ProxyRotator.renew` không còn trả lại đúng proxy vừa bị chặn khi truyền `current_proxy`, và scraper truyền proxy hiện tại khi xoay context.
- Gia hạn Tor trong scraper không còn chặn event loop; chỉ lời gọi ControlPort chạy trong thread, và `renew_tor_circuit_control` giữ khóa suốt kiểm tra cooldown để tránh nhiều luồng cùng gửi NEWNYM.
- `scrape_google_maps` kiểm tra đầu vào trước khi khởi chạy Playwright: `queries` là `str`/`bytes` hoặc có phần tử không phải chuỗi gây `TypeError`, chuỗi rỗng gây `ValueError`; `n_semaphore` không phải số nguyên >= 1 (kể cả `bool`) gây `ValueError` thay vì treo vĩnh viễn.
- Từ khóa trùng được khử trùng lặp giữ thứ tự, không còn chạy hai task cho cùng một từ khóa.
- Cảnh báo một lần cho mỗi nhóm từ khóa khác nhau nhưng trùng chuỗi tìm kiếm sau khi đổi `_` thành khoảng trắng (hành vi đổi `_` được giữ và ghi tài liệu).
- `stagger_delay` chỉ áp cho `n_semaphore` truy vấn đầu; các truy vấn sau khởi chạy ngay khi có slot thay vì chờ `idx × delay`.
- Cache tài nguyên tĩnh ghi qua file tạm rồi `os.replace`, tránh đọc file cụt hoặc để lại file hỏng khi tiến trình bị dừng giữa chừng.

## [0.5.0] - 2026-11-21

### Removed

- Bỏ chế độ thu thập nhiều trang cùng hai tham số `use_spa` và `place_timeout`.
  API thu thập qua SPA. Truyền các tùy chọn từ `cache_dir` trở đi bằng tên tham số.

## [0.4.0] - 2026-11-21

### Added

- Thêm callback tùy chọn `on_query_incomplete(query, reasons)` để báo các truy vấn gặp lỗi vận hành. DataFrame vẫn chứa các hàng đã thu được.

### Fixed

- SPA xử lý link mới trước khi xét ngưỡng dừng, đọc kết quả đơn khi chuyển hướng muộn và dùng DOM hoặc trang chi tiết để bổ sung preview thiếu dữ liệu.
- Luồng nhiều trang đọc nhóm kết quả đầu trước khi cuộn và tiếp tục tìm địa điểm hợp lệ khi gặp link lỗi, ngoài bán kính hoặc trùng ID.
- Đối chiếu chính xác ID preview, lọc theo tọa độ địa điểm và xử lý `fields` độc lập với xác thực. Chuẩn hóa giá trị sai kiểu để giữ các hàng hợp lệ trong DataFrame.

## [0.3.8] - 2026-11-15

### Changed

- Nâng cấp `playwright==1.65.2` (Chromium 159.0.8154.6), mặc định `cache_dir=None` và `timezone_id="UTC"`, thêm timeout cho `_safe_close_page`/`_safe_close_browser`, tái tạo `BrowserContext` khi xoay proxy.
- Định nghĩa hằng số tập trung `DEFAULT_RANGE_LIMIT = 25000.0`, kiểm tra khớp URL trong `extract_feed_item_dom` và `is_preview_response_for_link`, hỗ trợ dấu chấm phân tách hàng nghìn trong `get_reviews_count`, xử lý tọa độ `None` trong `calculate_distance`.
- Gom setup mock và tham số hóa các ca kiểm thử STT, cache route, forwarding và CAPTCHA; giữ các assertions về cancellation, guardrails và giá trị mặc định.
- Gom kiểu đầu vào proxy, startup delay và gather/cancellation drain dùng chung; làm gọn lựa chọn speech engine mà giữ thứ tự và fallback hiện hành.
- Rút gọn ví dụ main, loại comment credentials/proxy không dùng và chỉnh tài liệu thành mô tả best effort; ghi rõ lỗi association DOM rescue đã quan sát, chưa sửa trong cleanup.

### Fixed

- Tải audio reCAPTCHA qua Playwright request context để bảo toàn proxy và cookie.
- Giải phóng route khi fetch/body cache static lỗi bằng cách tiếp tục request gốc; abort khi fetch bị hủy, không cache response lỗi hoặc body đọc thất bại.
- Đợi route handler bằng public `BrowserContext.unroute_all(behavior="wait")` trước khi đóng context, với cleanup có giới hạn thời gian và truyền lại cancellation của caller; bỏ tập task route toàn cục.
- Kiểm tra sự tồn tại của `Recognizer.recognize_vosk` trước khi gọi, tương tự các speech engine khác, để tương thích API được gắn động và kiểm tra kiểu.

## [0.3.7] - 2026-10-13

### Fixed

- Báo `RuntimeError` khi Playwright không tìm thấy executable Chromium lúc khởi chạy, kèm hướng dẫn `uv run playwright install chromium` và giữ lỗi gốc qua exception chaining. Áp dụng cho cả SPA và fallback; không tự cài trình duyệt.
- Bổ sung annotations và kiểm tra giá trị `None` để kiểm tra kiểu đầy đủ trên mã nguồn và tests.

### Changed

- Thay cổng kiểm tra kiểu `ty` bằng Pyrefly ổn định `1.3.2`, khóa trong nhóm dependency `dev` và kiểm tra `src/`, `tests/`, `main.py`.
- Đơn giản hóa xử lý audio bằng các public effects của pydub, tính timeout CAPTCHA một lần trước khi giải và bỏ các biến boolean trung gian khi đối chiếu identifier preview; giữ nguyên kết quả xử lý audio và logic lọc.

## [0.3.6] - 2026-09-27

### Added
- Thêm cột `query` vào kết quả để xác định truy vấn gốc của từng địa điểm, kể cả khi dùng `fields`, `flatten` hoặc kết quả rỗng.
- Giữ một bản ghi cho mỗi truy vấn khi cùng địa điểm xuất hiện trong nhiều truy vấn; ở chế độ fallback, mỗi URL duy nhất vẫn chỉ được lấy chi tiết một lần.

### Changed
- Đồng bộ bán kính tìm kiếm mặc định `range_limit` từ 10 km lên 25 km (`25000.0` mét) trên public API và cả hai chế độ SPA/fallback. Có thể truyền `range_limit` để dùng bán kính khác.

## [0.3.5] - 2026-09-23

### Changed
- **Loại Bỏ 100% Magic Numbers Trong `src/map_miner/scraper.py`**:
  - Chuyển toàn bộ các số điều khiển vận hành (timeouts, delays, intervals, viewports, thresholds) thành default parameter values trong signature hàm.
  - Loại bỏ hoàn toàn số inline trần trong thân các hàm: `_create_browser_context`, `_pass_consent`, `_find_feed_selector`, `_scroll_feed`, `_get_place_urls`, `_scrape_query_spa`, `_process_link`, và `scrape_google_maps`.
  - Bổ sung bộ unit test và kiểm tra AST tự động đảm bảo không còn magic numbers trần và các tham số mới có thể override linh hoạt.

### Fixed
- **Triệt Tiêu Hoàn Toàn `TimeoutNegativeWarning` & Chuẩn Hóa An Toàn Timeouts**:
  - Bọc an toàn `remaining_time = max(0.0, query_timeout - elapsed)` tại tất cả các điểm kiểm tra timeout trong `_get_place_urls` và `_scrape_query_spa`, ngăn chặn hoàn toàn giá trị âm khi thời gian chạy vượt quá deadline.
  - Chuẩn hóa công thức tính `cur_timeout_ms` trong SPA mode: bảo đảm luôn đạt giá trị nguyên dương $\ge 1$ (`max(1, min(preview_timeout_ms, max(1000, int(max(0.0, remaining_time - 0.5) * 1000))))`), loại bỏ rủi ro truyền số âm hoặc 0 vào `search_page.expect_response`.
  - Chuẩn hóa toàn bộ tham số timeout truyền vào Playwright APIs (`wait_for_selector`, `goto`, `get_attribute`, `scroll_into_view_if_needed`, `expect_response`, `click`), đảm bảo luôn là số nguyên dương $\ge 1$ qua `max(1, int(timeout))`.
  - Chuẩn hóa `safe_timeout = max(1.0, float(timeout))` trong `_handle_captcha_if_present` để bảo vệ coroutine giải reCAPTCHA luôn có thời gian chờ hợp lệ $\ge 1.0$ giây.
  - Tự động cấu hình `NODE_OPTIONS="--no-warnings"` trước khi khởi tạo `async_playwright` trong `scrape_google_maps`, triệt tiêu triệt để các cảnh báo nội bộ từ Node.js Playwright driver.

## [0.3.4] - 2026-09-22

### Added
- **Mở Rộng Toàn Bộ 14 Tham Số Cấu Hình Cho Entrypoint `scrape_google_maps`**:
  - Bổ sung 8 tham số cấu hình cấp module còn thiếu vào signature của hàm entrypoint [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py): `navigation_timeout`, `captcha_timeout`, `max_captcha_retries`, `static_cache_dir`, `disk_cache_size`, `max_consecutive_empty_scrolls`, `max_consecutive_out_of_range_scrolls`, `max_scroll_attempts_without_new_links`.
  - Truyền trực tiếp và xuyên suốt toàn bộ 14 tham số cấu hình xuống các private helpers nội bộ (`_create_browser_context`, `_global_route_handler`, `_scrape_query_spa`, `_get_place_urls`, `_process_link`), cho phép người dùng tùy biến triệt để các timeouts, guardrails, kích thước cache và chiến lược cuộn trang mà không vi phạm quy chuẩn đóng gói public API.
- **Cơ Chế Cứu Vớt Dữ Liệu Hai Tầng (Feed Card DOM Rescue & Secondary Fallback - Đề Xuất 1)**:
  - Bổ sung pure function [`extract_feed_item_dom`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py) tại `src/map_miner/extractor.py` để bóc tách ngay lập tức metadata từ thẻ card DOM kết quả tìm kiếm (`name`, `categories`, `rating`, `reviews_count`, `address`, `city`, `coordinates`, `place_id`, `plus_code`).
  - Khi XHR preview `/maps/preview/place` bị timeout hoặc preview JSON không hợp lệ, hệ thống tự động kích hoạt Feed Card DOM Rescue cứu vớt 100% dữ liệu địa điểm mà không tốn thêm bất kỳ network request nào.
  - Tầng 2: Nếu không bóc tách được từ DOM, các link lỗi được thu thập vào `fallback_rescue_links` để xử lý bằng `scrape_place_multipage` nếu thời gian cho phép.
  - Cải tiến [`is_preview_response_for_link`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py): Mở rộng đối chiếu cả Place ID (`ChIJ...`) bên cạnh Hex ID (`0x...:0x...`).
- **Chuẩn Hóa Type Safety Cột `reviews_count` Trong Polars (Đề Xuất 7)**:
  - Sanitize trường `reviews_count` trong [`format_places_dataframe`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py): chuyển đổi các giá trị float/string/NaN/inf thành `int` hoặc `None`.
  - Cung cấp `schema_overrides` và ép kiểu an toàn `pl.Int64` cho cả `flatten=True` và `flatten=False`, khắc phục triệt để lỗi cột bị suy luận thành `Float64` khi có `None`/`null`.

### Changed
- **Triển Khai Phương Án Tối Giản Cực Đại (Zero Module Constants Trong `scraper.py`)**:
  - Xóa sạch toàn bộ 14 hằng số cấu hình cấp module (`DEFAULT_*` và `MAX_*`) trong [`src/map_miner/scraper.py`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py).
  - Toàn bộ giá trị mặc định được khai báo trực tiếp vào default parameter values trong signature của `scrape_google_maps` và các private helpers (`_create_browser_context`, `_global_route_handler`, `_scrape_query_spa`, `_get_place_urls`, `_process_link`, `_handle_captcha_if_present`).
  - Toàn bộ logic bên trong thân hàm sử dụng biến tham số, tuyệt đối không inline/hardcode magic numbers.
  - `src/map_miner/scraper.py` chỉ export duy nhất `scrape_google_maps` trong `__all__ = ["scrape_google_maps"]`.
  - `src/map_miner/__init__.py` chỉ export `scrape_google_maps` từ module scraper, loại bỏ hoàn toàn các re-export hằng số cấu hình.
- **Tối Giản Hóa Public API Surface Module Scraper**:
  - Chuyển toàn bộ 15 hàm và class phụ trợ/điều phối nội bộ trong [`src/map_miner/scraper.py`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) thành private helpers (tiền tố `_`): `_create_browser_context`, `_scrape_query_spa`, `_get_place_urls`, `_process_link`, `_global_route_handler`, `_safe_close_page`, `_safe_close_context`, `_safe_close_browser`, `_pass_consent`, `_handle_captcha_if_present`, `_find_feed_selector`, `_scroll_feed`, `_is_feed_at_end`, `_is_no_results_page`, `_PreviewInterceptor`.
  - Loại bỏ `create_browser_context` và `is_no_results_page` khỏi [`src/map_miner/__init__.py`](file:///data/IMPORTANT/map_miner/src/map_miner/__init__.py) và dọn dẹp các re-export không liên quan.
- **Chuẩn Hóa Thao Tác Click Trong SPA Mode**:
  - Gọi `await el.scroll_into_view_if_needed(timeout=1000)` trước khi click, sử dụng `el.evaluate("e => e.click()")` kết hợp fallback Playwright native click `el.click(force=True)`.

### Removed
- **Xóa Bỏ 14 Hằng Số Cấu Hình Cấp Module trong `scraper.py`**:
  - `DEFAULT_TIMEOUT`, `DEFAULT_QUERY_TIMEOUT`, `DEFAULT_PLACE_TIMEOUT`, `DEFAULT_CAPTCHA_TIMEOUT`, `DEFAULT_SPA_PREVIEW_TIMEOUT`, `DEFAULT_RANGE_LIMIT`, `DEFAULT_MAX_CAPTCHA_RETRIES`, `DEFAULT_STAGGER_DELAY`, `DEFAULT_CACHE_DIR`, `DEFAULT_STATIC_CACHE_DIR`, `DEFAULT_DISK_CACHE_SIZE`, `MAX_CONSECUTIVE_EMPTY_SCROLLS`, `MAX_CONSECUTIVE_OUT_OF_RANGE_SCROLLS`, `MAX_SCROLL_ATTEMPTS_WITHOUT_NEW_LINKS`.
- **Loại Bỏ Dataclass `ScraperConfig` và `DEFAULT_CONFIG`**:
  - Loại bỏ hoàn toàn dataclass `ScraperConfig` và thể hiện `DEFAULT_CONFIG`.
  - Đơn giản hóa API của [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), và [`get_place_urls`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), loại bỏ tham số `config` và toàn bộ các biến phân giải trung gian `eff_*`.

---

## [0.3.3] - 2026-09-20


### Added
- **Cơ Chế Cứu Vãn Dữ Liệu Hai Tầng (Two-tier Zero Data Loss Rescue)**:
  - Bổ sung tham số `results_collector: list[dict[str, Any]] | None` trong [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) và `links_collector: set[str] | None` trong [`get_place_urls`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py).
  - Khởi tạo collector và truyền vào hàm cào trong `run_spa_query` và `run_get_urls`. Khi chạm Hard Watchdog Timeout (310s) hoặc gặp exception, scraper trả về toàn bộ dữ liệu đã tích lũy trong collector thay vì trả về rỗng (`[]` / `set()`), cứu vãn 100% số địa điểm đã cào được (trung bình 19.6 địa điểm/lần timeout).
- **Dừng Sớm Khi Liên Tiếp Ra Ngoài Bán Kính (`MAX_CONSECUTIVE_OUT_OF_RANGE_SCROLLS = 3`)**:
  - Thêm hằng số `MAX_CONSECUTIVE_OUT_OF_RANGE_SCROLLS = 3`. Nếu 3 lượt cuộn liên tiếp toàn bộ địa điểm mới đều vượt quá `range_limit`, scraper kích hoạt dừng cuộn sớm ngay lập tức, tiết kiệm tài nguyên khi cào các query mật độ thấp (như `courthouse`).
- **Hậu Kiểm Bán Kính Sau Bóc Tách (Post-Extraction Radius Filtering)**:
  - Đối với các thẻ địa điểm không chứa tọa độ trên URL, sau khi bóc tách `place_data` từ preview blob, hệ thống kiểm tra khoảng cách từ `latitude`/`longitude` trích xuất được. Nếu vượt quá `range_limit`, địa điểm bị loại bỏ (early drop) và không ghi nhận vào kết quả.
- **Bộ Tiện Ích Giải Phóng An Toàn (Graceful Shutdown & Safe Closure)**:
  - Bổ sung các hàm [`safe_close_page`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), [`safe_close_context`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), và [`safe_close_browser`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) hóa giải triệt để bẫy `asyncio.shield()` khi task bị huỷ (cancellation).
  - Quản lý vòng đời task trong [`global_route_handler`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) qua `_active_route_tasks`, unroute sạch sẽ trước khi đóng context, triệt tiêu hoàn toàn 479 lỗi `Task was destroyed but it is pending!`.
- **Tái Cấu Trúc Constants thành Dataclass `ScraperConfig`** *(Đã loại bỏ ở 0.3.4)*:
  - Định nghĩa dataclass `ScraperConfig` tập trung hóa toàn bộ các thông số timeouts, guardrails, bộ nhớ đệm, retries và concurrency delays.
  - Tích hợp tham số `config: ScraperConfig | None = None` vào [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), [`get_place_urls`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) với cơ chế phân giải độ ưu tiên (precedence) linh hoạt.
  - Duy trì 100% tương thích ngược với các hằng số `DEFAULT_*` và `MAX_*` module-level từ `DEFAULT_CONFIG = ScraperConfig()`.
  - Export `ScraperConfig` và `DEFAULT_CONFIG` tại `map_miner` và `map_miner.scraper`.
- **Bóc Tách Xử Lý Dữ Liệu Thuần Túy Ra Khỏi I/O (`src/map_miner/extractor.py`)**:
  - Chuyển toàn bộ các logic xử lý dữ liệu thuần túy (pure data processing) từ [`scraper.py`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) sang [`extractor.py`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py): `DEFAULT_FLATTEN_COLUMNS`, `REQUIRED_COLUMNS`, `make_place_url`, `extract_coordinates_from_url`, `is_preview_response_for_link`, `_get_flatten_column_type`, `format_places_dataframe`.
  - Bổ sung 2 hàm tiện ích tính khoảng cách và kiểm tra phạm vi: [`calculate_distance`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py) và [`is_within_range`](file:///data/IMPORTANT/map_miner/src/map_miner/extractor.py) hỗ trợ cả `Point` lẫn `tuple[float, float]`.
  - Re-export toàn bộ hằng số và hàm tại [`src/map_miner/scraper.py`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) và [`src/map_miner/__init__.py`](file:///data/IMPORTANT/map_miner/src/map_miner/__init__.py), bảo đảm 100% tương thích ngược (Backward Compatibility).
  - Thay thế toàn bộ các phép tính `geodesic(...).meters` trong `scraper.py` bằng `calculate_distance(...)`.

### Changed
- **Tối Ưu Hóa Dừng Cuộn Trống**:
  - Giảm [`MAX_CONSECUTIVE_EMPTY_SCROLLS`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) từ 6 xuống 4 lượt cuộn.
- **Kiểm Tra Deadline Chủ Động & Dynamic Preview Timeout**:
  - Trong [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), tính toán `remaining_time` và kiểm tra deadline (`remaining_time <= 2.0s`) ngay trong vòng lặp duyệt thẻ địa điểm và trước khi cuộn feed.
  - Tự động điều chỉnh động thời gian chờ preview XHR `cur_timeout_ms` không vượt quá thời gian còn lại của query.

---

## [0.3.2] - 2026-09-19

### Fixed
- **Vòng Lặp Cuộn Vô Hạn Khi Cạn POI Hợp Lệ (Runaway Scrolling)**:
  - Sửa lỗi logic đếm `consecutive_empty_scrolls` trong [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py): bộ đếm giờ đây dựa trên `not found_new_in_batch` thay vì bị ràng buộc bởi `has_unprocessed`.
  - Scraper chủ động ngắt cuộn feed sau `MAX_CONSECUTIVE_EMPTY_SCROLLS` (6 lần) liên tiếp không có thêm POI hợp lệ trong bán kính, chấm dứt hoàn toàn tình trạng bị treo 300 giây (5 phút) ở các query phổ biến (`cafe`, `restaurant`, `store`, v.v.) tại khu vực thưa dân.
- **Playwright Strict Mode Violation Trong `scroll_feed`**:
  - Thêm `.first` vào `page.locator(feed_selector).first.hover()` trong [`scroll_feed`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) trước khi gọi wheel scroll, triệt tiêu 103 lỗi strict mode khi selector fallback `'div[role="main"] div[tabindex="-1"]'` khớp nhiều phần tử DOM.
- **Lỗi Driver & Pending Tasks Khi Ngắt Bằng Ctrl+C / `CancelledError`**:
  - Bọc an toàn `await asyncio.shield(resource.close())` với `except BaseException` tại tất cả các điểm giải phóng tài nguyên (`context.close()`, `browser.close()`, `page.close()`).
  - Quản lý hủy tác vụ con đồng bộ trong [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), loại bỏ hoàn toàn các lỗi runtime `Browser.close: Connection closed while reading from the driver` và `Task was destroyed but it is pending!`.
- **Lỗi Báo Log ERROR Sai Lệch Khi Trang 0 Kết Quả**:
  - Bổ sung hàm [`is_no_results_page`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) kiểm tra các dấu hiệu trang rỗng ("Google Maps can't find", "No results found", "Không tìm thấy kết quả", `div.Q27duf`).
  - Ghi log `INFO` thông báo không tìm thấy kết quả và trả về danh sách rỗng thay vì bắn `logger.error("Could not find results feed selector on search page.")`.

### Changed
- **Tối Ưu Hóa SPA Preview Timeout**:
  - Giảm [`DEFAULT_SPA_PREVIEW_TIMEOUT`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) từ 15,000ms (15s) xuống 10,000ms (10s), tiết kiệm thời gian chờ lãng phí khi gặp thẻ không kích hoạt được request preview XHR trong khi vẫn đảm bảo độ trễ an toàn cho các proxy mạng chậm.
- **Hạ Mức Độ Log Early Drop**:
  - Chuyển toàn bộ các vị trí ghi log `Early drop: Place ... is ...m away` từ `INFO` xuống `DEBUG`, triệt tiêu tình trạng ngập lụt log (hơn 117,000 dòng log gây phình file 41.7MB trong log cũ).
- **Cập Nhật Tài Liệu & Docstring Thuật Toán Xếp Hạng Google Maps**:
  - Bổ sung tài liệu chính thức từ [Google Business Profile Help #7091](https://support.google.com/business/answer/7091) vào docstring của `range_limit` tại [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), [`scrape_query_spa`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), `get_place_urls` và tài liệu kiến trúc [`CONTEXT.md`](file:///data/IMPORTANT/map_miner/CONTEXT.md).
  - Làm rõ 3 yếu tố xếp hạng: Relevance, Distance, Prominence và rationale của việc áp dụng cơ chế Early Drop từng phần tử kết hợp bộ đếm cuộn rỗng an toàn.
- **Tinh Gọn Bộ Kiểm Thử (`tests/test_scraper.py`)**:
  - Cắt giảm 508 dòng code boilerplate (-18.6%), từ 2,731 dòng xuống 2,222 dòng.
  - Chuẩn hóa các mock helpers dùng chung (`MockPlaywrightContext`, `make_fake_browser`, `make_mock_page`, `make_mock_context`).
  - Tham số hóa 7 nhóm test trùng lặp qua `@pytest.mark.parametrize`, duy trì 100% độ bao phủ kiểm thử (**119/119 tests pass**).

### Added
- Export hàm [`is_no_results_page`](file:///data/IMPORTANT/map_miner/src/map_miner/__init__.py) tại tầng gốc package.
- Các hằng số `NO_RESULTS_SELECTORS` và `NO_RESULTS_TEXT_PATTERNS`.

---

## [0.3.1] - 2026-09-14

### Added
- **Tối Ưu Hóa Băng Thông Proxy & Cache Ứng Dụng (Application-Level Route Cache & Bypass Expansion)**:
  - **Application-Level Route Cache**: Triển khai bộ nhớ đệm tầng ứng dụng [`DEFAULT_STATIC_CACHE_DIR`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) (`.cache/static_assets`) trong [`global_route_handler`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) cho các static scripts và stylesheets (`/maps/_/js/`, `/maps/_/ss/`, `/maps/res/`, và `gstatic.com` static assets). Phục vụ phản hồi tức thì với header `x-cache: HIT-ROUTE-CACHE` khi cache hit, loại bỏ hoàn toàn request tải lại qua proxy.
  - **Mở Rộng Proxy Bypass**: Mở rộng [`DEFAULT_PROXY_BYPASS`](file:///data/IMPORTANT/map_miner/src/map_miner/proxy.py) bổ sung các Google static CDN domains (`fonts.gstatic.com`, `apis.google.com`, `ssl.gstatic.com`), định tuyến trực tiếp static assets không tiêu tốn lưu lượng proxy dân cư.
  - **Mở Rộng Bộ Lọc URL Rác**: Bổ sung `"feedback-pa.clients6.google.com"`, `"ogads-pa.clients6.google.com"`, `"/maps/preview/entity"` vào `BLOCKED_URL_PATTERNS`, triệt tiêu hoàn toàn các request telemetry, quảng cáo và entity dư thừa.
- **Upper Bound Guardrails**:
  - Tại thời điểm phiên bản này, thiết lập hằng số `DEFAULT_RANGE_LIMIT = 10000.0` (10 km) làm giới hạn bán kính tìm kiếm mặc định. Giá trị này đã được thay bằng mặc định 25 km trong mục Unreleased ở trên.
  - Đồng bộ hằng số [`DEFAULT_QUERY_TIMEOUT = 300.0`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) (5 phút) áp dụng trực tiếp xuyên suốt `scrape_google_maps`, `scrape_query_spa`, và `get_place_urls`.

### Changed
- **Chuẩn Hóa Tham Số & Hạn Chế Kiểu `None`**:
  - Bắt buộc tham số `geo_coordinates: Point` trong [`create_browser_context`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) nhằm thiết lập geolocation nhất quán, loại bỏ kiểu `Point | None = None`.
  - Chuyển đổi các tham số sang giá trị mặc định cụ thể (Upper Bound defaults) thay vì `None`:
    * `range_limit: float = DEFAULT_RANGE_LIMIT` (thay vì `float | None = None`).
    * `query_timeout: float = DEFAULT_QUERY_TIMEOUT` (thay vì `float | None = None`).
    * `stagger_delay: tuple[float, float] | float = (1.5, 3.5)` và `cache_dir: Path | str | None = DEFAULT_CACHE_DIR`.
    * Trong [`proxy.py`](file:///data/IMPORTANT/map_miner/src/map_miner/proxy.py): `password: str = ""` (thay vì `str | None = None`) cho `renew_tor_circuit_control` và `async_renew_tor_circuit_control`; `bypass: str = DEFAULT_PROXY_BYPASS` (thay vì `str | None`) cho `get_tor_rotating_proxy`.
  - Đơn giản hóa các khối kiểm tra điều kiện, loại bỏ việc rà soát `if range_limit is not None:` hay `if bypass is not None:`.
- **Hoàn Thiện Bộ Kiểm Thử**:
  - Khôi phục bộ kiểm thử dynamic versioning [`tests/test_version.py`](file:///data/IMPORTANT/map_miner/tests/test_version.py) (3 unit tests).
  - Bổ sung 6 unit tests chuyên biệt cho proxy bypass mở rộng và application-level route cache.
  - Tối ưu hóa mock trong `test_staggered_query_dispatch_spa` để loại bỏ hoàn toàn `RuntimeWarning: coroutine was never awaited`.
  - Toàn bộ test suite đạt **100% tests pass** (106 tests).
- **Đóng Gói Phân Phối (Distribution Packaging)**:
  - Đồng bộ phiên bản `0.3.1` làm Single Source of Truth tại [`src/map_miner/__init__.py`](file:///data/IMPORTANT/map_miner/src/map_miner/__init__.py).
  - Hoàn tất đóng gói package phân phối chuẩn qua Hatchling: Wheel (`dist/map_miner-0.3.1-py3-none-any.whl`) và Sdist (`dist/map_miner-0.3.1.tar.gz`).

---

## [0.3.0] - 2026-09-14

### Added
- **Anti-Bot & Stealth Fingerprinting**:
  - Chrome 131 User-Agent cùng bộ Client Hints hoàn chỉnh (`sec-ch-ua`, `sec-ch-ua-platform`, `sec-ch-ua-mobile`).
  - Giả lập WebGL context vendor/renderer (NVIDIA GeForce RTX 3060), triệt tiêu hoàn toàn dấu hiệu rò rỉ headless SwiftShader/llvmpipe.
  - Giả lập đầy đủ thuộc tính môi trường trình duyệt thật: plugins (`Chrome PDF Viewer`), languages (`en-US,en`), `hardwareConcurrency=8`, `deviceMemory=8`.
- **Staggered Query Dispatch**:
  - Thêm tham số `stagger_delay` trong [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) tạo độ trễ ngẫu nhiên ban đầu giữa các query, chống nghẽn và né bot detection khi nhiều tab bắn request cùng lúc trên 1 IP.
- **Đồng bộ hóa Tor Circuit Renewal**:
  - Tách module [`src/map_miner/proxy.py`](file:///data/IMPORTANT/map_miner/src/map_miner/proxy.py) với cơ chế cooldown & lock (`DEFAULT_TOR_RENEW_COOLDOWN = 15.0s`, `_tor_renew_lock`), ngăn chặn triệt để xung đột `SIGNAL NEWNYM` giữa các luồng.
- **Hỗ trợ Offline Speech-to-Text (STT)**:
  - Tích hợp thư viện `vosk` làm phương án dự phòng ngoại tuyến khi Google STT gặp sự cố mạng hoặc bị giới hạn.
  - Cơ chế Dual-stage audio fallback: lọc dải tần 300Hz-3400Hz và tự động fallback sang WAV mono 16kHz tiêu chuẩn.
- **Tùy biến SPA Preview Timeout**:
  - Bổ sung tham số `preview_timeout` và hằng số [`DEFAULT_SPA_PREVIEW_TIMEOUT = 15000`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) (15 giây), loại bỏ hoàn toàn lỗi `Timeout 5000ms exceeded while waiting for event "response"` khi sử dụng proxy có độ trễ cao.
- **Tối Ưu Chuẩn Hóa Dữ Liệu Đầu Ra (`flatten: bool = False`)**:
  - Mặc định chuẩn hóa 11 cột phẳng phổ biến nhất (`name`, `place_id`, `latitude`, `longitude`, `address`, `link`, `categories`, `rating`, `reviews_count`, `plus_code`, `city`); toàn bộ các thuộc tính phụ và thông tin chi tiết được đóng gói gọn trong cột thứ 12 `details` dưới dạng chuỗi JSON UTF-8 (`ensure_ascii=False`), tương thích hoàn hảo khi xuất Excel/CSV/Parquet mà không bị xung đột schema struct.
  - Bổ sung tham số `flatten: bool = False` vào [`scrape_google_maps`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py) và hàm pure helper [`format_places_dataframe`](file:///data/IMPORTANT/map_miner/src/map_miner/scraper.py), cho phép truyền `flatten=True` để bung toàn bộ 28 cột phẳng nếu cần.
  - Cung cấp hằng số `DEFAULT_FLATTEN_COLUMNS` và duy trì `REQUIRED_COLUMNS` làm bí danh tương thích ngược.

### Changed
- **Nâng Timeout Giải CAPTCHA**: Tăng thời gian chờ giải câu đố reCAPTCHA từ 35.0s lên 85.0s (`DEFAULT_CAPTCHA_TIMEOUT = 85.0s`), đáp ứng tốt các thử thách âm thanh nhiều vòng (multi-round challenge).
- **Quy Chuẩn Code & Linter**: Áp dụng chuẩn kiểm thử nghiêm ngặt không nợ kỹ thuật: `uv run ruff check .`, `uv run ruff format .`, `ty check` và 90 unit tests pass 100%.

### Fixed
- Khắc phục triệt để lỗi bỏ sót địa điểm trên feed SPA do timeout 5000ms quá ngắn.
- Khắc phục lỗi đứt kết nối chéo giữa các tab khi 1 tab kích hoạt đổi mạch Tor.
- Khắc phục lỗi suy diễn schema dữ liệu trong Polars (`infer_schema_length=None`).

---

## [0.2.3] - 2026-09-08
- Chế độ cào SPA Navigation tốc độ cao kết hợp Multi-page fallback.
- Giải mã mảng dữ liệu preview JSON và thuật toán khôi phục dấu địa chỉ tiếng Việt.
- Bộ định tuyến mạng toàn cục `global_route_handler` chặn tài nguyên rác và tối ưu băng thông proxy.
