import argparse
from pathlib import Path
from src.modules.prepare_render import prepare_and_render
from src.configuration import TAR_LANG,RENDER_CONFIG,SOFT_RENDER
from src.workspace import find_workspaces
from src.utils import txt, str2bool

def resolve_output_target(requested_output, input_path:Path, default_out:Path, lang:str)->Path:
    if not requested_output:
        return default_out
    try:
        output_path=Path(requested_output).expanduser()
        if not output_path.is_absolute():
            output_path=Path.cwd()/output_path
        output_path=output_path.resolve()
        if output_path.exists():
            if not output_path.is_dir():
                txt.yellow(f'⚠️ Output path is not a directory: "{output_path}". Using: "{default_out}"')
                return default_out
            target=output_path/f"{input_path.stem}_{lang}_final.mp4"
        elif output_path.suffix.lower() in ('.mp4','.avi','.mkv','.mov'):
            target=output_path
        else:
            output_path.mkdir(parents=True,exist_ok=True)
            target=output_path/f"{input_path.stem}_{lang}_final.mp4"
        target.parent.mkdir(parents=True,exist_ok=True)
        return target
    except (OSError,ValueError)as exc:
        txt.yellow(f'⚠️ Cannot use output "{requested_output}": {exc}. Using: "{default_out}"')
        return default_out

def main():
    parser=argparse.ArgumentParser(description="Render video complex")
    parser.add_argument('-i','--input',required=True)
    parser.add_argument('-o','--output',default=None)
    parser.add_argument('-l','--lang',default=TAR_LANG)
    parser.add_argument('-c','--config',default=RENDER_CONFIG)
    parser.add_argument('-st','--start',default=0,type=float)
    parser.add_argument('-en','--end',default=0,type=float)
    parser.add_argument('-ba','--base-audio',default=None,type=float)
    parser.add_argument('-sr','--soft-render',default=SOFT_RENDER,type=str2bool)
    args=parser.parse_args()
    wss=find_workspaces(args.input,args.output)
    if not wss:
        input_path=Path(args.input)
        default_out=input_path.parent/f"{input_path.stem}_{args.lang}_final.mp4"
        out=resolve_output_target(args.output,input_path,default_out,args.lang)
        if out.exists()and out.stat().st_size>0:return txt.magenta(f'[PASS] "{str(out)}"')
        prepare_and_render(input_media=Path(args.input),output_target=out,lang=args.lang,config_path=args.config,start=args.start,end=args.end,base_audio=args.base_audio,soft_render=args.soft_render)
        return
    for ws in wss:
        default_out=ws.final_video(args.lang)
        out=resolve_output_target(args.output,ws.media_path,default_out,args.lang)
        if out.exists()and out.stat().st_size>0:
            txt.magenta(f'[PASS] "{str(out)}"')
            continue
        prepare_and_render(input_media=ws.media_path,output_target=out,lang=args.lang,config_path=args.config,start=args.start,end=args.end,base_audio=args.base_audio,soft_render=args.soft_render)

if __name__=='__main__':main()