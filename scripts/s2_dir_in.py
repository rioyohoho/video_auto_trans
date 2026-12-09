import os, re, shutil

def in_dir(src_dir: str, is_deep=False, *ext):
    for f in os.listdir(src_dir):
        sf = os.path.join(src_dir, f)
        if os.path.isdir(sf) or (
            ext and not f.lower().endswith(tuple(e.lower() for e in ext))
        ):
            continue
        if is_deep and "_" in f:
            parts = f.split("_")
            curr_dir = src_dir
            for p in parts[:-1]:
                curr_dir = os.path.join(curr_dir, p)
                os.makedirs(curr_dir, exist_ok=True)
            shutil.move(sf, os.path.join(curr_dir, parts[-1]))
        else:
            m = re.match(r"^([^._]+)", f)
            if m:
                td = os.path.join(src_dir, m.group(1))
                os.makedirs(td, exist_ok=True)
                shutil.move(sf, os.path.join(td, f))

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
    dir = r"D:\vds\en"
    ext = [".mp4", '.mp3', ".mkv", ".srt", '.json']
    deep = False
if __name__=='__main__':
    args=handle_input(
        agr(('-i','--input'),default=DEFAULT.dir),
        agr(('-e','--ext'),nargs='+',default=DEFAULT.ext),
        agr(('-d','--deep'),type=bool,default=DEFAULT.deep),
    )
    in_dir(args.input, args.deep, *args.ext)
