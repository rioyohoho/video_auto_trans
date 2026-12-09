import argparse
import json
import subprocess
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_IDMAN = Path(r"C:\Program Files (x86)\Internet Download Manager\IDMan.exe")

EXTRACT_AWEME_JS = """
async ({ timeoutMs = 15000, intervalMs = 1000 } = {}) => {
  const cleanUrl = (rawUrl) => {
    if (!rawUrl) return null;
    try {
      const u = new URL(rawUrl, location.origin);
      u.search = "";
      return u.toString();
    } catch {
      return String(rawUrl).split("?")[0];
    }
  };

  const extractPlayerAwemeInfo = (t = window?.player?.config?.awemeInfo) => {
    if (!t || typeof t !== "object") return null;
    const e = t.awemeId || t.groupId || "";
    const a = t.itemTitle || t.desc || t.caption || "";
    const i = t.video || {};
    const r = Array.isArray(i.bitRateList) ? i.bitRateList : [];

    let o = null;
    let d = -1;
    for (const item of r) {
      if (!item || typeof item !== "object") continue;
      const size = item.dataSize ?? 0;
      if (size > d) {
        d = size;
        o = item;
      }
    }

    const rawPlayUrl =
      (Array.isArray(o?.playAddr) && o.playAddr[0]?.src) ||
      (Array.isArray(i.playAddr) && i.playAddr[0]?.src) ||
      t.download?.url ||
      null;

    const l = t.stats || {};
    return {
      create_time: t.createTime,
      item_title: a,
      aweme_id: String(e),
      url: cleanUrl(rawPlayUrl),
      mime: {
        duration: i.duration,
        data_size: o?.dataSize ?? i.dataSize,
        width: o?.width ?? i.width,
        height: o?.height ?? i.height,
      },
      stat: {
        admire: l.admireCount ?? l.admire_count,
        collect: l.collectCount,
        cmt: l.commentCount,
        digg: l.diggCount,
        share: l.shareCount,
      },
    };
  };

  const isReady = () => {
    const e = window?.player?.config?.awemeInfo;
    return Boolean(e && typeof e === "object" && (e.awemeId || e.groupId));
  };

  if (isReady()) {
    return extractPlayerAwemeInfo();
  }

  return await new Promise((resolve, reject) => {
    const start = Date.now();
    const timer = setInterval(() => {
      if (isReady()) {
        clearInterval(timer);
        resolve(extractPlayerAwemeInfo());
      } else if (Date.now() - start >= timeoutMs) {
        clearInterval(timer);
        reject(new Error("Quá thời gian chờ awemeInfo"));
      }
    }, intervalMs);
  });
}
"""


@dataclass
class agr:
    name_or_flags: list[str] | str
    action: str | type[argparse.Action] | None = None
    nargs: int | str | None = None
    const: Any = None
    default: Any = None
    type: Callable[[str], Any] | None = None
    choices: Iterable[Any] | None = None
    required: bool | None = None
    help: str | None = None
    metavar: str | tuple[str, ...] | None = None
    dest: str | None = None


def handle_input(*args: agr) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__file__)
    for a in args:
        config = asdict(a)
        name_or_flags = config.pop("name_or_flags")
        flags = [name_or_flags] if isinstance(name_or_flags, str) else list(name_or_flags)
        clean_config = {k: v for k, v in config.items() if v is not None}
        parser.add_argument(*flags, **clean_config)
    return parser.parse_args()


def _resolve_path(raw_path: str | Path, anchor_dir: Path) -> Path:
    p = Path(raw_path)
    return p.resolve() if p.is_absolute() else (anchor_dir / p).resolve()


def _normalize_cookie(item: dict) -> dict | None:
    name = item.get("name")
    value = item.get("value")
    domain = item.get("domain")
    if not name or value is None or not domain:
        return None

    cookie = {
        "name": str(name),
        "value": str(value),
        "domain": str(domain),
        "path": str(item.get("path") or "/"),
        "secure": bool(item.get("secure", False)),
        "httpOnly": bool(item.get("httpOnly", False)),
    }

    exp = item.get("expirationDate", item.get("expires"))
    if exp is not None:
        try:
            exp_int = int(float(exp))
            if exp_int > 0:
                cookie["expires"] = exp_int
        except (ValueError, TypeError):
            pass

    same_site = item.get("sameSite")
    if isinstance(same_site, str):
        mapping = {
            "strict": "Strict",
            "lax": "Lax",
            "none": "None",
            "no_restriction": "None",
        }
        normalized = mapping.get(same_site.lower())
        if normalized:
            cookie["sameSite"] = normalized

    return cookie


def load_cookies_auto(filepath: str | Path) -> list[dict]:
    path = Path(filepath)
    if not path.exists():
        print(f"Không tìm thấy file cookie: {path}")
        return []

    raw_text = path.read_text(encoding="utf-8").strip()
    if not raw_text:
        return []

    if raw_text.startswith(("[", "{")):
        data = json.loads(raw_text)
        items = data.get("cookies", []) if isinstance(data, dict) else data
        if isinstance(items, list):
            return [c for item in items if isinstance(item, dict) and (c := _normalize_cookie(item))]

    cookies = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 7:
            continue

        domain, _, path_col, secure, expires, name, value = parts[:7]
        http_only = False
        if domain.startswith("#HttpOnly_"):
            domain = domain.removeprefix("#HttpOnly_")
            http_only = True

        cookie = _normalize_cookie(
            {
                "name": name,
                "value": value,
                "domain": domain,
                "path": path_col,
                "secure": secure.upper() == "TRUE",
                "httpOnly": http_only,
                "expires": expires,
            }
        )
        if cookie:
            cookies.append(cookie)

    return cookies


def sanitize_stem(name: str, fallback: str) -> str:
    cleaned = "".join("_" if ch in '<>:"/\\|?*' else ch for ch in (name or "")).strip()
    cleaned = " ".join(cleaned.split())
    return (cleaned or fallback)[:120]


def render_template(template: str, aweme_id: str, title: str = "") -> str:
    safe_title = sanitize_stem(title, aweme_id)
    return (
        template.replace("{{aweme_id}}", aweme_id)
        .replace("{aweme_id}", aweme_id)
        .replace("{{title}}", safe_title)
        .replace("{title}", safe_title)
    )


def fetch_aweme_info(page, video_url: str, timeout_ms: int = 15000, interval_ms: int = 1000) -> dict | None:
    page.goto(video_url, wait_until="domcontentloaded", timeout=30000)
    info = page.evaluate(
        EXTRACT_AWEME_JS,
        {"timeoutMs": timeout_ms, "intervalMs": interval_ms},
    )
    if not isinstance(info, dict):
        return None
    if not info.get("url"):
        return None
    return info


def collect_batch_aweme_info(
    pending_ids: list[str],
    video_url_tpl: str,
    max_download: int,
    headless: bool,
    cookies: list[dict],
) -> list[dict]:
    target_ids = pending_ids[:max_download] if max_download > 0 else pending_ids
    collected: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=headless)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
        )
        if cookies:
            context.add_cookies(cookies)

        page = context.new_page()

        for idx, aweme_id in enumerate(target_ids, start=1):
            video_url = render_template(video_url_tpl, aweme_id)
            print(f"[{idx}/{len(target_ids)}] Thu thập: {video_url}")
            try:
                info = fetch_aweme_info(page, video_url)
                if not info or not info.get("url"):
                    print(f"Chưa lấy được awemeInfo hoặc thiếu url cho {aweme_id}, bỏ qua.")
                    continue

                info["aweme_id"] = str(info.get("aweme_id") or aweme_id)
                info["_referer"] = video_url
                collected.append(info)
                print(f"Đã lấy awemeInfo ({idx}/{len(target_ids)}): {info['aweme_id']}")
            except Exception as exc:
                print(f"Lỗi thu thập {aweme_id}: {exc}")

        browser.close()

    return collected


def idm_enqueue(
    url: str,
    path_save: Path,
    filename: str,
    idman_exe: Path = DEFAULT_IDMAN,
    referer: str = "https://www.douyin.com/",
    now: str = '/a'
) -> bool:
    path_save.mkdir(parents=True, exist_ok=True)
    exe = str(idman_exe) if idman_exe.exists() else "idman.exe"
    args_list = [
        exe,
        "/d", url,
        "/p", str(path_save),
        "/f", filename,
        "/r", referer,
        "/n", now,
    ]
    print("Enqueue IDM:", subprocess.list2cmdline(args_list))
    result = subprocess.run(args_list, shell=False)
    return result.returncode == 0


def idm_start_queue(idman_exe: Path = DEFAULT_IDMAN) -> bool:
    exe = str(idman_exe) if idman_exe.exists() else "idman.exe"
    result = subprocess.run([exe, "/s"], shell=False)
    return result.returncode == 0


def save_aweme_state(target_file: Path, data: dict, current_id: str) -> None:
    ids_map: dict[str, int] = data.get("ids", {})
    data["current_id"] = current_id
    data["downloaded"] = sum(1 for v in ids_map.values() if int(v) == 1)
    data["total"] = len(ids_map)
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    target_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def watch_batch_downloads(
    tasks: list[dict],
    aweme_json_path: Path,
    aweme_data: dict,
    ids_map: dict[str, int],
    poll_interval: float = 2.0,
    stall_timeout: float = 120.0,
    max_wait: float = 7200.0,
) -> None:
    pending = {t["aweme_id"]: t for t in tasks}
    size_tracker: dict[str, tuple[int, float]] = {}
    start_time = time.monotonic()

    while pending and (time.monotonic() - start_time < max_wait):
        now = time.monotonic()
        completed_now: list[str] = []

        for aweme_id, task in list(pending.items()):
            target_file: Path = task["final_path"]
            expected_size: int | None = task["expected_size"]
            tmp_files = list(target_file.parent.glob(f"{target_file.stem}*.tmp"))

            if target_file.exists() and not tmp_files:
                current_size = target_file.stat().st_size
                if current_size > 0:
                    prev_size, last_change = size_tracker.get(aweme_id, (-1, now))
                    if current_size != prev_size:
                        size_tracker[aweme_id] = (current_size, now)
                    elif now - last_change >= 2.0:
                        if not expected_size or expected_size <= 0 or current_size >= int(expected_size * 0.99):
                            completed_now.append(aweme_id)
            else:
                active_size = target_file.stat().st_size if target_file.exists() else 0
                active_size += sum(f.stat().st_size for f in tmp_files if f.exists())
                prev_size, _ = size_tracker.get(aweme_id, (-1, now))
                if active_size > 0 and active_size != prev_size:
                    size_tracker[aweme_id] = (active_size, now)

        for aweme_id in completed_now:
            pending.pop(aweme_id, None)
            ids_map[aweme_id] = 1
            save_aweme_state(aweme_json_path, aweme_data, current_id=aweme_id)
            print(
                f"Xong {aweme_id} | current_id={aweme_id} | "
                f"downloaded={aweme_data['downloaded']}/{aweme_data['total']}"
            )

        if pending:
            last_activity = max(
                (ts for _, ts in size_tracker.values()),
                default=start_time,
            )
            if now - last_activity >= stall_timeout:
                print(f"Dừng chờ do không có tiến triển trong {stall_timeout}s. Còn lại: {list(pending.keys())}")
                break
            time.sleep(poll_interval)


def main(config_path: Path, now: str = '/s', target_profile: str | None = None) -> None:
    resolved_cfg = _resolve_path(config_path, BASE_DIR)
    cfg = json.loads(resolved_cfg.read_text(encoding="utf-8"))
    cfg_dir = resolved_cfg.parent

    target_profile = (
        target_profile.strip()
        if target_profile and target_profile.strip()
        else str(cfg.get("target_profile") or "").strip()
        or input("Nhập URL profile Douyin: ").strip()
    )

    dl_cfg = cfg.get("download_video", {})
    aweme_json_path = _resolve_path(cfg["path_aweme_ids"], cfg_dir)
    download_dir = _resolve_path(dl_cfg.get("path_save", ".\\handle"), cfg_dir)
    video_name_tpl = str(dl_cfg.get("video_name") or "{{aweme_id}}")
    video_url_tpl = str(dl_cfg.get("path_video") or "https://www.douyin.com/video/{{aweme_id}}")
    max_download = int(dl_cfg.get("max_download") or 0)
    idman_path = _resolve_path(cfg.get("idman_path", DEFAULT_IDMAN), cfg_dir)
    headless = bool(cfg.get("playwright", {}).get("headless", False))

    if not aweme_json_path.exists():
        print(f"Không tìm thấy file danh sách ID: {aweme_json_path}")
        return

    aweme_data = json.loads(aweme_json_path.read_text(encoding="utf-8"))
    ids_map: dict[str, int] = {str(k): int(v) for k, v in aweme_data.get("ids", {}).items()}
    aweme_data["ids"] = ids_map

    pending_ids = [vid for vid, status in ids_map.items() if status == 0]
    done_before = sum(1 for status in ids_map.values() if status == 1)

    print(
        f"Tổng ID: {len(ids_map)} | Đã tải: {done_before} | "
        f"Chưa tải (status=0): {len(pending_ids)} | Giới hạn lượt này: {max_download or 'Không giới hạn'}"
    )
    if not pending_ids:
        print("Không có video nào cần tải.")
        return

    cookies = load_cookies_auto(_resolve_path(cfg.get("path_cookies", ""), cfg_dir)) if cfg.get("path_cookies") else []
    if cookies:print(f"Đã nạp {len(cookies)} cookie")

    print("\n--- GIAI ĐOẠN 1: THU THẬP THÔNG TIN VIDEO ---")
    collected_items = collect_batch_aweme_info(
        pending_ids=pending_ids,
        video_url_tpl=video_url_tpl,
        max_download=max_download,
        headless=headless,
        cookies=cookies,
    )
    if not collected_items:
        print("Không thu thập được video hợp lệ nào.")
        return

    print(f"\n--- GIAI ĐOẠN 2: GỬI {len(collected_items)} VIDEO SANG IDM ---")
    queued_tasks: list[dict] = []
    for info in collected_items:
        aweme_id = str(info["aweme_id"])
        title = str(info.get("item_title") or aweme_id)
        rendered_name = render_template(video_name_tpl, aweme_id, title)
        filename = rendered_name if rendered_name.lower().endswith(".mp4") else f"{rendered_name}.mp4"
        final_path = download_dir / filename
        expected_size = (
            info.get("mime", {}).get("data_size")
            if isinstance(info.get("mime"), dict)
            else None
        )

        ok = idm_enqueue(
            url=info["url"],
            path_save=download_dir,
            filename=filename,
            idman_exe=idman_path,
            referer=info.get("_referer", "https://www.douyin.com/"),
            now=now
        )
        if ok:
            queued_tasks.append(
                {
                    "aweme_id": aweme_id,
                    "final_path": final_path,
                    "expected_size": expected_size,
                }
            )

    if not queued_tasks:
        print("Không gửi được task nào sang IDM.")
        return

    idm_start_queue(idman_exe=idman_path)
    print(f"Đang theo dõi {len(queued_tasks)} file tải từ IDM...")
    if now == '/a':
        watch_batch_downloads(
            tasks=queued_tasks,
            aweme_json_path=aweme_json_path,
            aweme_data=aweme_data,
            ids_map=ids_map,
        )


if __name__ == "__main__":
    args = handle_input(
        agr(
            ("-i", "--input-config"),
            default=BASE_DIR / "config.json",
            type=Path,
        ),
        agr(
            ("-n", "--now"),
            default='/s',
            type=str,
        ),
        agr(
            ("-tp", "--target-profile"),
            default=None,
            type=str,
        )
    )
    main(args.input_config, now=args.now, target_profile=args.target_profile)