import os, shutil, fnmatch

def pre_dir(src_dir: str, deep_child=1, *ext):
    for root, dirs, files in os.walk(src_dir):
        depth = root[len(src_dir) :].count(os.sep)
        if depth == 0 or depth > deep_child:
            continue
        for f in files:
            if ext and not any(fnmatch.fnmatch(f.lower(), e.lower() if e.startswith('*') else f'*{e.lower()}') for e in ext):
                continue
            sf = os.path.join(root, f)
            nf = (
                f"{os.path.basename(root)}_{f}"
                if depth >= 2
                else f
            )
            df = os.path.join(src_dir, nf)
            if os.path.exists(df):
                b, e_ = os.path.splitext(nf)
                c = 1
                while os.path.exists(os.path.join(src_dir, f"{b} ({c}){e_}")):
                    c += 1
                df = os.path.join(src_dir, f"{b} ({c}){e_}")
            shutil.move(sf, df)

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
class DEFAULT:
    l = 'vi'
    dir = r"D:\vds\en"
    ext = [f'*_L.{l}.srt', f'*.{l}_mixed.mp3']
    deep = 1
if __name__=='__main__':
    args=handle_input(
        agr(('-i','--input'),default=DEFAULT.dir),
        agr(('-e','--ext'),nargs='+',default=DEFAULT.ext),
        agr(('-d','--deep-child'),type=int,default=DEFAULT.deep),
    )
    pre_dir(args.input, args.deep_child, *args.ext)

# pre_dir(r"D:\vds\AP_exports", 1, *[".mp4",".mkv",f'.{l}_VN.srt',f'.{l}_VN.mp3', f'*_music.mp3'])
# pre_dir(r"D:\vds\cn_1080x1920", 1, *['.srt'])