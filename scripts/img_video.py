import argparse
from dataclasses import asdict,dataclass
from typing import Callable,Any,Iterable
@dataclass
class agr:name_or_flags:list[str]|str;action:str|type[argparse.Action]|None=None;nargs:int|str|None=None;const:Any=None;default:Any=None;type:Callable[[str],Any]|None=None;choices:Iterable[Any]|None=None;required:bool|None=None;help:str|None=None;metavar:str|tuple[str,...]|None=None;dest:str|None=None
def handle_input(*args:agr):
	parser=argparse.ArgumentParser(description=__file__)
	for a in args:
		config=asdict(a);name_or_flags=config.pop('name_or_flags')
		if isinstance(name_or_flags,str):flags=[name_or_flags]
		else:flags=name_or_flags
		clean_config={k:v for(k,v)in config.items()if v is not None};parser.add_argument(*flags,**clean_config)
	parsed_args:argparse.Namespace=parser.parse_args();return parsed_args


from pathlib import Path
import subprocess, tempfile
import tkinter as tk
from tkinter import filedialog


def choose_images_dir():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    path = filedialog.askdirectory(parent=root, title="Chọn thư mục chứa ảnh")
    root.destroy()
    return path or None


def imgs_to_video(path_imgs, path_output, fps=24):
    exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    img_dir = Path(path_imgs)
    imgs = sorted(
        [p for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in exts],
        key=lambda p: p.name,
    )
    if not imgs:
        raise FileNotFoundError(str(img_dir))

    out_path = Path(path_output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        list_file = Path(f.name)
        for img in imgs:
            escaped = str(img.resolve()).replace("'", "'\\''")
            f.write(f"file '{escaped}'\n")
            f.write(f"duration {1 / fps}\n")
        escaped_last = str(imgs[-1].resolve()).replace("'", "'\\''")
        f.write(f"file '{escaped_last}'\n")

    try:
        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
            "-r",
            str(fps),
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "medium",
            str(out_path),
        ]
        subprocess.run(cmd, check=True)
    finally:
        if list_file.exists():
            list_file.unlink()

def open_in_explorer(path):
    output = Path(path).resolve()
    subprocess.Popen(["explorer.exe", "/select,", str(output)])

if __name__ == "__main__":
    args=handle_input(
        agr(('-i','--path-imgs')),
        agr(('-o','--path-output')),
        agr(('-f','--fps'),type=int,default=24)
    )

    args.path_imgs = args.path_imgs or choose_images_dir()
    if not args.path_imgs:
        raise SystemExit("Bạn chưa chọn thư mục ảnh")
    args.path_output = args.path_output or Path(args.path_imgs).parent / "output.mp4"
    imgs_to_video(args.path_imgs, args.path_output, args.fps)
    open_in_explorer(args.path_output)