import argparse
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent

COLLECT_IDS_JS = """
async ({ intervalMs = 1500, maxIdleTicks = 8 } = {}) => {
  const $ = (s) => document.querySelector(s);
  const extractId = (href) => {
    if (!href) return "";
    try {
      const u = new URL(href, location.origin);
      const parts = u.pathname.split("/").filter(Boolean);
      return parts.pop() || "";
    } catch {
      const clean = href.split("?")[0].replace(/\\/+$/, "");
      return clean.slice(clean.lastIndexOf("/") + 1);
    }
  };

  const countEl = $('[data-e2e="user-tab-count"]');
  const listEl = $('[data-e2e="scroll-list"]');
  if (!listEl) return [];

  const targetCount = countEl ? Number(countEl.innerText.trim()) || 0 : 0;
  let lastCount = -1;
  let idleTicks = 0;

  return await new Promise((resolve) => {
    const timer = setInterval(() => {
      const currentCount = listEl.children.length;

      if (targetCount > 0 && currentCount >= targetCount) {
        clearInterval(timer);
        const ids = Array.from(listEl.children)
          .map((el) => extractId(el.querySelector("a[href]")?.href))
          .filter(Boolean);
        resolve(ids);
        return;
      }

      if (currentCount < 1) {
        $('[data-e2e="user-post-list"] > div span')?.click();
      }

      if (currentCount === lastCount) {
        idleTicks += 1;
      } else {
        lastCount = currentCount;
        idleTicks = 0;
      }

      if (idleTicks >= maxIdleTicks) {
        clearInterval(timer);
        const ids = Array.from(listEl.children)
          .map((el) => extractId(el.querySelector("a[href]")?.href))
          .filter(Boolean);
        resolve(ids);
        return;
      }

      listEl.scrollIntoView(false);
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


def load_existing_ids(target_file: Path) -> dict[str, int]:
    if not target_file.exists():
        return {}
    try:
        data = json.loads(target_file.read_text(encoding="utf-8"))
        raw_ids = data.get("ids") if isinstance(data, dict) else None
        if isinstance(raw_ids, dict):
            return {str(k): int(v) for k, v in raw_ids.items()}
    except Exception:
        pass
    return {}


def main(config_path: Path) -> None:
    resolved_cfg = _resolve_path(config_path, BASE_DIR)
    cfg = json.loads(resolved_cfg.read_text(encoding="utf-8"))
    cfg_dir = resolved_cfg.parent

    if not cfg.get("target_profile"):
        cfg["target_profile"] = input("Nhập URL profile Douyin: ").strip()

    target_profile = cfg["target_profile"]
    path_cookies = _resolve_path(cfg["path_cookies"], cfg_dir)
    target_file = _resolve_path(cfg["path_aweme_ids"], cfg_dir)
    headless = bool(cfg.get("playwright", {}).get("headless", False))

    if target_file.exists():
        print(f"Đã tìm thấy file {target_file}, bỏ qua việc thu thập ID mới.")
        return
    cookies = load_cookies_auto(path_cookies)
    print(f"Đã nạp {len(cookies)} cookie từ {path_cookies}")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=headless)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
        )
        if cookies:
            context.add_cookies(cookies)

        page = context.new_page()
        page.goto(target_profile, wait_until="domcontentloaded")
        page.wait_for_selector('[data-e2e="scroll-list"]', state="attached", timeout=20000)
        trigger = page.locator('[data-e2e="user-post-list"] > div span').first
        if trigger.count() > 0:
            try: trigger.click(timeout=3000)
            except Exception: pass
        video_ids = page.evaluate(COLLECT_IDS_JS, {"intervalMs": 1500, "maxIdleTicks": 8})
        unique_ids = list(dict.fromkeys(video_ids))

        existing_ids = load_existing_ids(target_file)
        ids_map = {
            vid: existing_ids.get(vid, 0)
            for vid in unique_ids
        }

        payload = {
            "profile_url": target_profile,
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "total": len(ids_map),
            "ids": ids_map,
        }

        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        print(f"Đã ghi {len(ids_map)} ID ra {target_file}")
        browser.close()


def str2bool(v: str|bool) -> bool:
	if isinstance(v,bool):return v
	if v.lower()in('yes','true','t','y','1'):return True
	elif v.lower()in('no','false','f','n','0','none','underfined'):return False
if __name__ == "__main__":
    args = handle_input(
        agr(
            ("-i", "--input-config"),
            default=BASE_DIR / "config.json",
            type=Path,
            help="Đường dẫn tới file config.json",
        ),
        agr(
            ("-c", "--with-cookies"),
            default=False,
            type=str2bool,
            help="Có nạp cookie từ file hay không (mặc định: False)",
        ),
    )
    main(args.input_config)
    # py D:\dev\_browser\py_a\douyin_crawl_profile.py -i d:\tmp\config.json -c 0