from pathlib import Path
import os, shutil, fnmatch

def move_files(src_dir,dst_dir,*ext,deep_child=1,verbose=True,max_count=None):
	src_dir=os.path.normpath(src_dir);dst_dir=os.path.normpath(dst_dir)
	if not os.path.exists(src_dir):print(f"Thư mục nguồn không tồn tại: {src_dir}");return 0
	if max_count is not None:
		if not isinstance(max_count,int): raise TypeError("max_count phải là số nguyên hoặc None")
		if max_count<0: raise ValueError("max_count phải bằng 0, lớn hơn 0 hoặc None")
		if max_count==0:return 0
	os.makedirs(dst_dir,exist_ok=True);count=0
	for(root,dirs,files)in os.walk(src_dir):
		if os.path.normpath(root)==dst_dir:dirs.clear();continue
		depth=0 if root==src_dir else root[len(src_dir):].count(os.sep)
		if deep_child is not None:
			if depth>deep_child:continue
			if depth==deep_child:dirs.clear()
		for f in files:
			if ext and not any(fnmatch.fnmatch(f.lower(),e.lower()if e.startswith('*')else f"*{e.lower()}")for e in ext):continue
			sf=os.path.join(root,f);nf=f"{os.path.basename(root)}_{f}"if depth>=2 else f;df=os.path.join(dst_dir,nf)
			if os.path.abspath(sf)==os.path.abspath(df):continue
			if os.path.exists(df):
				b,e_=os.path.splitext(nf);c=1
				while os.path.exists(os.path.join(dst_dir,f"{b} ({c}){e_}")):c+=1
				df=os.path.join(dst_dir,f"{b} ({c}){e_}")
			shutil.move(sf,df);count+=1
			if verbose:print(f"[Moved] {sf} -> {df}")
			if max_count is not None and count>=max_count:
				if verbose:print(f"Hoàn tất: đã move {count} file.")
				return count
	if verbose:print(f"Hoàn tất: đã move {count} file.")
	return count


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

if __name__=='__main__':
	args=handle_input(
		agr(('-i','--input')),
		agr(('-o','--output')),
		agr(('-e','--ext'),nargs='+',default=["*_final.mp4"]),
		agr(('-d','--deep-child'),type=int,default=1),
		agr(('-v','--verbose'),type=bool,default=True),
		agr(('-m','--max-count'),type=int,default=None),
	)
	while not Path(args.input).expanduser().resolve().exists():
		raw = input("Vui lòng nhập thư mục nguồn tồn tại: ").strip().strip('"').strip("'")
		if raw:args.input = raw
	while not Path(args.output).expanduser().resolve().exists():
		raw = input("Vui lòng nhập thư mục đích tồn tại: ").strip().strip('"').strip("'")
		if raw:args.output = raw
	move_files(
		args.input,
		args.output,
		*args.ext,
		deep_child=args.deep_child,
		verbose=args.verbose,
		max_count=args.max_count
	)
