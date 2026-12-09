# Douyin Profile Downloader

## Yêu cầu

- Internet Download Manager (IDM): [Tải IDM](https://download.internetdownloadmanager.com/idman643build20.exe)
- Python 3.12: [Windows ARM64](https://www.python.org/ftp/python/3.12.0/python-3.12.0-arm64.exe) hoặc [các bản Python 3.12 khác](https://www.python.org/downloads/release/python-3120/#site-map)
- Microsoft Edge đã cài trên máy
- Cấu hình: [config.json](./config.json)

Cài thư viện Python:

```powershell
cd D:\dev\_browser\py_a
python -m pip install playwright
python -m playwright install chromium
```
## Cấu hình

Mở `config.json` và cấu hình:

```json
{
  "target_profile": "https://www.douyin.com/user/MS4wLjABAAAA...",
  "path_cookies": "cookies.json",
  "path_aweme_ids": "./aweme_ids.json",
  "idman_path": "C:\\Program Files (x86)\\Internet Download Manager\\IDMan.exe",
  "playwright": {
    "headless": false
  },
  "download_video": {
    "path_save": ".\\downloads",
    "video_name": "{{title}} - {{aweme_id}}",
    "path_video": "https://www.douyin.com/video/{{aweme_id}}",
    "max_download": 0
  }
}
```

- `target_profile`: URL trang cá nhân Douyin cần lấy video.
- `path_cookies`: file cookie dạng JSON do extension xuất ra hoặc Netscape `.txt`.
- `path_aweme_ids`: file lưu danh sách ID và trạng thái tải.
- `path_save`: thư mục lưu video.
- `video_name`: mẫu tên file. Có thể dùng `{{title}}`, `{title}`, `{{aweme_id}}` và `{aweme_id}`.
- `path_video`: mẫu URL video.
- `max_download`: số video xử lý mỗi lần; `0` nghĩa là không giới hạn.
- `headless`: `false` để hiển thị Edge, `true` để chạy nền.

## s1 - Thu thập ID: `douyin_crawl_profile.py`

Chạy với file config mặc định:

```powershell
cd D:\dev\_browser\py_a
python douyin_crawl_profile.py
```

Hoặc chỉ định file config:

```powershell
python douyin_crawl_profile.py -i D:\duong-dan\config.json
```

Tùy chọn:

```text
-i, --input-config  Đường dẫn tới config.json
-c, --with-cookies  Có nạp cookie hay không: 1 hoặc 0
```

Ví dụ:

```powershell
python douyin_crawl_profile.py -i config.json -c 1
```

Script sẽ mở Edge, truy cập profile, cuộn và thu thập tất cả ID video rồi ghi vào `path_aweme_ids`. Nếu file danh sách ID đã tồn tại, script sẽ bỏ qua và không thu thập lại.

## s2 - Tải video: `douyin_download.py`

Chạy bằng cấu hình trong `config.json`:

```powershell
python douyin_download.py -i config.json
```

Có thể truyền URL profile trực tiếp bằng CLI. Thứ tự ưu tiên là:

1. `-tp` hoặc `--target-profile`
2. `target_profile` trong `config.json`
3. Nhập URL trong terminal

```powershell
python douyin_download.py -i config.json -tp "https://www.douyin.com/user/MS4wLjABAAAA..."
```

Tùy chọn:

```text
-i, --input-config       Đường dẫn tới config.json
-n, --now                Chế độ gửi sang IDM
-tp, --target-profile    URL trang profile Douyin
```

Ví dụ tải và theo dõi trạng thái:

```powershell
python douyin_download.py -i config.json -n /a -tp "https://www.douyin.com/user/MS4wLjABAAAA..."
```

Sau khi gửi task sang IDM, script có thể theo dõi file tải và cập nhật trạng thái `0` thành `1` trong file `aweme_ids.json`. Giữ IDM chạy nền và cho phép script hoàn tất vòng theo dõi.
