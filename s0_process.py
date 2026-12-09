import argparse
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterable
from send2trash import send2trash

VD_COUNT = 3
VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".mpeg", ".mpg", ".m4v", ".ts", ".m2ts")
SCRIPT_DIR = Path(__file__).resolve().parent
DIR_FROM = r"./data/raw"
DIR_HANDLE = r"./data/handle"
DIR_PRODUCE = r"./data/upload"
DIR_DATA = r"./data.json"
DIR_RENAME_RESULT = None
PY_MOVE = str(SCRIPT_DIR / "move_files.py")
PY_RENAME = str(SCRIPT_DIR / "rename.py")
PY_HANDLE = r"D:\dev\abc\exec.py"

MAGENTA = "\033[95m"
RESET = "\033[0m"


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
    for argument in args:
        config = asdict(argument)
        name_or_flags = config.pop("name_or_flags")
        flags = [name_or_flags] if isinstance(name_or_flags, str) else name_or_flags
        clean_config = {key: value for key, value in config.items() if value is not None}
        parser.add_argument(*flags, **clean_config)
    return parser.parse_args()


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    if not config_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file cấu hình: {config_path}")

    with config_path.open("r", encoding="utf-8-sig") as file:
        config = json.load(file)
    if not isinstance(config, dict):
        raise ValueError("Nội dung config.json phải là một object JSON")

    process_config = config.get("process")
    if isinstance(process_config, dict):
        return process_config
    return config


def format_command(command: list[str]) -> str:
    return " ".join(f'"{item}"' if " " in item or "&" in item else item for item in command)


def run_command(command: list[str], env: dict[str, str] | None = None) -> None:
    normalized_command = [
        str(item).lower() if isinstance(item, bool) else str(item)
        for item in command
        if item is not None
    ]
    print(f"{MAGENTA}{format_command(normalized_command)}{RESET}", flush=True)
    result = subprocess.run(normalized_command, check=False, env=env)
    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, command)


def get_python_command() -> str:
    launcher = shutil.which("py")
    return launcher or sys.executable


def move_to_recycle_bin(directory: Path) -> None:
    directory = directory.resolve()
    if not directory.exists():
        return

    send2trash(str(directory))
    directory.mkdir(parents=True, exist_ok=True)
    print(f"[Recycle] {directory}", flush=True)


def is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip().lower() in {"", "none", "null", "undefined"}
    return False


def config_value(config: dict[str, Any], key: str, default: Any) -> Any:
    value = config.get(key)
    return default if is_empty(value) else value


def unique_destination(directory: Path, filename: str) -> Path:
    destination = directory / filename
    if not destination.exists():
        return destination

    stem, suffix = os.path.splitext(filename)
    counter = 1
    while True:
        candidate = directory / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def snapshot_original_videos(source: Path, destination: Path, max_count: int) -> list[tuple[Path, Path]]:
    if max_count == 0:
        return []

    source = source.resolve()
    destination = destination.resolve()
    tracked: list[tuple[Path, Path]] = []
    reserved: set[Path] = set()

    for root, dirs, files in os.walk(source):
        root_path = Path(root)
        relative_root = root_path.relative_to(source)
        if relative_root.parts:
            dirs.clear()
            continue

        for filename in files:
            if not filename.lower().endswith(VIDEO_EXTENSIONS):
                continue

            source_file = root_path / filename
            move_name = filename

            destination_file = destination / move_name
            if destination_file.exists() or destination_file in reserved:
                stem, suffix = os.path.splitext(move_name)
                counter = 1
                while True:
                    candidate = destination / f"{stem} ({counter}){suffix}"
                    if not candidate.exists() and candidate not in reserved:
                        destination_file = candidate
                        break
                    counter += 1

            reserved.add(destination_file)
            tracked.append((source_file, destination_file))

            if max_count is not None and len(tracked) >= max_count:
                return tracked

    return tracked


def restore_original_videos(tracked: list[tuple[Path, Path]], source: Path) -> int:
    source.mkdir(parents=True, exist_ok=True)
    restored = 0

    for original, handle_file in tracked:
        if not handle_file.is_file():
            continue

        destination = unique_destination(source, original.name)
        shutil.move(str(handle_file), str(destination))
        print(f"[Rollback] {handle_file} -> {destination}", flush=True)
        restored += 1

    return restored


def count_top_level_videos(directory: Path) -> int:
    if not directory.is_dir():
        return 0

    return sum(
        1
        for item in directory.iterdir()
        if item.is_file() and item.suffix.lower() in VIDEO_EXTENSIONS
    )


def main(config_path: str | Path, cli_args: argparse.Namespace | None = None) -> int:
    config = load_config(config_path)

    dir_from = str(config_value(config, "dir_from", DIR_FROM))
    dir_handle = str(config_value(config, "dir_handle", DIR_HANDLE))
    dir_produce = str(config_value(config, "dir_produce", DIR_PRODUCE))
    dir_data = str(config_value(config, "dir_data", DIR_DATA))

    dir_rename_result_value = config_value(config, "dir_rename_result", DIR_RENAME_RESULT)
    dir_rename_result = None if is_empty(dir_rename_result_value) else str(dir_rename_result_value)

    py_move = str(config_value(config, "py_move", PY_MOVE))
    py_handle = str(config_value(config, "py_handle", PY_HANDLE))
    py_rename = str(config_value(config, "py_rename", PY_RENAME))

    def cli_or_config(cli_name: str, config_name: str, default: Any) -> Any:
        if cli_args is not None:
            cli_value = getattr(cli_args, cli_name, None)
            if cli_value is not None:
                return cli_value
        return config_value(config, config_name, default)

    vd_count = int(cli_or_config("video_count", "vd_count", VD_COUNT))

    with_base_audio = float(cli_or_config("with_base_audio", "with_base_audio", 0.25))
    stage_config = {
        "s0": ("s0_demucs", "s0_demucs", 0),
        "s1": ("s1_transcribe", "s1_transcribe", 1),
        "s2": ("s2_translates", "s2_translates", 1),
        "s3": ("s3_google_speech", "s3_google_speech", 1),
        "s3.1": ("s3_1_ai_speech", "s3_1_ai_speech", 0),
        "s4": ("s4_srt", "s4_srt", 0),
        "s5": ("s5_ocr_delogo", "s5_ocr_delogo", 0),
        "s5.1": ("s5_1_ocr_delogo_gui", "s5_1_ocr_delogo_gui", 0),
        "s6": ("s6_video_complex", "s6_video_complex", 1),
    }
    stages: dict[str, bool] = {}
    for stage_flag, (cli_name, config_name, default) in stage_config.items():
        stages[stage_flag] = str2bool(cli_or_config(cli_name, config_name, default))

    os.makedirs(dir_handle, exist_ok=True)
    os.makedirs(dir_produce, exist_ok=True)

    python = get_python_command()

    if vd_count < 0:
        raise ValueError("vd_count phải bằng 0 hoặc lớn hơn 0")

    handle_path = Path(dir_handle)
    handle_video_count = count_top_level_videos(handle_path)
    missing_count = max(vd_count - handle_video_count, 0)

    tracked_originals: list[tuple[Path, Path]] = []

    if missing_count == 0:
        print(
            f"[Skip Move] {handle_path.resolve()} đã có {handle_video_count} video; "
            f"không cần move thêm (vd_count={vd_count}).",
            flush=True,
        )
    else:
        tracked_originals = snapshot_original_videos(Path(dir_from), handle_path, missing_count)

        run_command([
            python,
            py_move,
            "-i", dir_from,
            "-o", dir_handle,
            "-e", *VIDEO_EXTENSIONS,
            "-m", missing_count,
            "-d", 0,
        ])

    handle_command = [
        python, py_handle,
        "--input", dir_handle,
        "--new_window", False,
        "--with_base_audio", with_base_audio,
        "-s0", stages["s0"],
        "-s1", stages["s1"],
        "-s2", stages["s2"],
        "-s3", stages["s3"],
        "-s3.1", stages["s3.1"],
        "-s4", stages["s4"],
        "-s5", stages["s5"],
        "-s5.1", stages["s5.1"],
        "-s6", stages["s6"],
    ]
    run_command(handle_command)

    if not stages["s6"]:
        restored = restore_original_videos(tracked_originals, Path(dir_from))
        print(f"[Rollback] Đã chuyển {restored} file video gốc về {dir_from}; các file dự án trong {dir_handle} được giữ lại.", flush=True)
        return 0

    run_command([python, py_move, "-i", dir_handle, "-o", dir_produce])

    rename_command = [
        python,
        py_rename,
        "-ct", dir_data,
        "-d", dir_produce,
        "-e", "*_final.mp4",
        "-fk", "create_time",
        "-tk", "vi_VN",
    ]
    if dir_rename_result is not None:
        rename_command.extend(["-dt", dir_rename_result])

    run_command(rename_command)

    move_to_recycle_bin(Path(dir_handle))
    return 0


def str2bool(v):
    if isinstance(v,bool):return v
    if str(v).strip().lower()in('yes','true','t','y','1'):return True
    return False
if __name__ == "__main__":
    args = handle_input(
        agr(("-i", "--input"), default="config.json"),
        agr(('-vc', '--video-count'), default=None, type=int),
        agr(('-wba', '--with-base-audio'), default=None, type=float),
        agr(('-s0', '--s0-demucs'), default=None, type=str2bool),
        agr(('-s1', '--s1-transcribe'), default=None, type=str2bool),
        agr(('-s2', '--s2-translates'), default=None, type=str2bool),
        agr(('-s3', '--s3-google-speech'), default=None, type=str2bool),
        agr(('-s3.1', '--s3.1-ai-speech'), default=None, type=str2bool),
        agr(('-s4', '--s4-srt'), default=None, type=str2bool),
        agr(('-s5', '--s5-ocr-delogo'), default=None, type=str2bool),
        agr(('-s5.1', '--s5.1-ocr-delogo-gui'), default=None, type=str2bool),
        agr(('-s6', '--s6-video-complex'), default=None, type=str2bool),
    )

    try:
        raise SystemExit(main(args.input, args))
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as error:
        print(f"Lỗi cấu hình: {error}", file=sys.stderr)
        raise SystemExit(1)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode)
