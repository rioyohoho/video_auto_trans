import json,re,fnmatch;from pathlib import Path
from difflib import SequenceMatcher
S=lambda n:re.sub(r'[\\/*?:"<>|]','',str(n))
EXCLUDED_MATCH_KEYS={'item_title','en_US','vi_VN'}
def similarity(a,b):
	return SequenceMatcher(None,str(a).casefold(),str(b).casefold()).ratio()
def match_score(stem,value):
	if value is None or value=='':return 0.0
	a=str(value).strip()
	b=stem.strip()
	if a in b or b in a:return 1.0
	for candidate in (Path(a).name, re.split(r'[/?]',a)[-1], a.rsplit('/',1)[-1].rsplit('\\',1)[-1]):
		candidate=candidate.strip()
		if candidate and candidate in b:
			return 1.0
		if candidate:
			return max(similarity(candidate,b),similarity(a,b))
	return similarity(a,b)
def load_data(path):
	text=Path(path).read_text(encoding='utf-8-sig')
	try:return json.loads(text)
	except json.JSONDecodeError:
		text=re.sub(r'^\s*let\s+[A-Za-z_$][\w$]*\s*=\s*','',text).strip()
		if text.endswith(';'):text=text[:-1].strip()
		return json.loads(text)
def rename(D,F,R,E,fk='url',tk='vi_VN',threshold=0.90):
	D=normalize_empty(D);F=normalize_empty(F);R=normalize_empty(R);E=normalize_empty(E);fk=normalize_empty(fk);tk=normalize_empty(tk)
	if D is None:print("Thư mục nguồn là bắt buộc (D/--dir).");return
	if F is None:print("File JSON nguồn là bắt buộc (F/--file).");return
	D=Path(D);F=Path(F);R=None if R is None else Path(R);E=[] if E is None else E
	if not D.is_dir():print(f"Thư mục không tồn tại: {D}");return
	try:d=load_data(F)
	except Exception as e:print(f"Không đọc được JSON: {F} - {e}");return
	if isinstance(d,dict):d=d.get('data',d.get('items',d.get('aweme_list',[])))
	if not isinstance(d,list):print("JSON không có danh sách dữ liệu.");return
	print(f"Tệp trong thư mục: {len(list(Path(D).iterdir()))}")
	print(f"Bản ghi JSON: {len(d)}")
	l=[];matched=False
	extensions={str(e).lower().strip() for e in E}
	for fp in D.iterdir():
		is_match=any(
			fnmatch.fnmatch(fp.name.lower(),pattern if '*' in pattern or '?' in pattern else f'*{pattern if pattern.startswith('.') else '.'+pattern}')
			for pattern in extensions
		)
		if fp.is_file()and is_match:
			matched=True;stem=fp.stem
			mi=None;best_score=0.0
			for record in d:
				if not isinstance(record,dict):continue
				for key,value in record.items():
					if key in EXCLUDED_MATCH_KEYS or key not in (fk,):continue
					score=match_score(stem,value)
					if score>best_score:
						best_score=score;mi=record
			if mi is not None and best_score<threshold:
				mi=None
			if mi and mi.get(tk):
				n=fp.name.split('.',1);nn=f"{S(mi[tk])}{'.'+n[1] if len(n)>1 else ''}";np=fp.with_name(nn)
				if not np.exists():
					try:fp.rename(np);l.append({'old':fp.name,'new':nn,'match':round(best_score*100,2)});print(f"{fp.name} -> {nn} ({round(best_score*100,2)}%)")
					except Exception as e:print(f"Không đổi tên được {fp.name}: {e}")
				else:print(f"Tệp đích đã tồn tại, bỏ qua: {nn}")
			else:print(f"Không tìm thấy key {fk} phù hợp {threshold*100:.0f}% cho: {fp.name}")
	if not matched:print("Không tìm thấy tệp nào khớp với mẫu mở rộng đã cho.")
	try:
		source=Path(F)
		result=source.with_name(f'{source.stem}_re{source.suffix}') if R is None else Path(R)
		if source.resolve()==result.resolve():raise ValueError("File kết quả trùng file JSON nguồn")
		result.parent.mkdir(parents=True,exist_ok=True)
		with open(result,'w',encoding='utf-8')as f:json.dump(l,f,ensure_ascii=False,indent=4)
	except Exception as e:print(f"Không ghi được kết quả: {e}")

import argparse
from dataclasses import asdict,dataclass
from typing import Callable,Any,Iterable
@dataclass
class agr:name_or_flags:list[str]|str;action:str|type[argparse.Action]|None=None;nargs:int|str|None=None;const:Any=None;default:Any=None;type:Callable[[str],Any]|None=None;choices:Iterable[Any]|None=None;required:bool|None=None;help:str|None=None;metavar:str|tuple[str,...]|None=None;dest:str|None=None
EMPTY_VALUES={'none','null','undefined',''}
def normalize_empty(value):
	if isinstance(value,str):
		v=value.strip()
		return None if v.lower() in EMPTY_VALUES else value
	if isinstance(value,list):return [normalize_empty(item) for item in value]
	if isinstance(value,tuple):return tuple(normalize_empty(item) for item in value)
	return value
def optional_path(value):
	value=normalize_empty(value)
	return None if value is None else Path(value)
def handle_input(*args:agr):
	parser=argparse.ArgumentParser(description=__file__)
	for a in args:
		config=asdict(a);name_or_flags=config.pop('name_or_flags')
		if isinstance(name_or_flags,str):flags=[name_or_flags]
		else:flags=name_or_flags
		clean_config={k:v for(k,v)in config.items()if v is not None};parser.add_argument(*flags,**clean_config)
	parsed_args:argparse.Namespace=parser.parse_args()
	for name,value in vars(parsed_args).items():setattr(parsed_args,name,normalize_empty(value))
	return parsed_args

class K:
	cre='create_time'
	it='item_title'
	ai='aweme_id'
	url='url'
	vi='vi_VN'
	en='en_US'
class DEFAULT:
	dir=None
	file=r"./data.json"
	data=None
	ext=[".mp4",".mp3",".mkv",".srt"]
	from_key=K.url
	to_key=K.cre

if __name__=='__main__':
	args=handle_input(
		agr(('-d','--dir','-i'),default=DEFAULT.dir),
		agr(('-ct','--file'),default=DEFAULT.file, type=optional_path),
		agr(('-dt','--data'),default=DEFAULT.data, type=optional_path),
		agr(('-e','--ext'),nargs='+',default=DEFAULT.ext),
		agr(('-fk','--from-key'),default=DEFAULT.from_key),
		agr(('-tk','--to-key'),default=DEFAULT.to_key),
		agr(('-mt','--match-threshold'),default=80.0,type=float),
	)
	rename(args.dir,args.file,args.data,args.ext,args.from_key,args.to_key,args.match_threshold/100)
