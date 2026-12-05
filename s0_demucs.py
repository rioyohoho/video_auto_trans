import sys,traceback
from src.enties import agr
from src.utils import txt,cal_time,handle_input
from src.configuration import P_DIR
from src.modules import demucs
from src.workspace import find_workspaces,Workspace

def run(ws:Workspace):
    voc_dst,mus_dst=ws.vocal_path('.mp3'),ws.music_path('.mp3')
    if voc_dst.exists()and voc_dst.stat().st_size>0 and mus_dst.exists()and mus_dst.stat().st_size>0:
        txt.magenta(f'[PASS] "{str(voc_dst)}"')
        txt.magenta(f'[PASS] "{str(mus_dst)}"')
        return
    try:
        process.separate(source=ws.media_path,output=ws.work_dir,is_clean_music=False)
        v_out,m_out=ws.work_dir/f"{ws.stem}_{demucs.C.n_voice}.mp3",ws.work_dir/f"{ws.stem}_{demucs.C.n_instrumental}.mp3"
        if v_out.exists()and v_out!=voc_dst:v_out.rename(voc_dst)
        if m_out.exists()and m_out!=mus_dst:m_out.rename(mus_dst)
        txt.green(f'[DONE]: "{str(voc_dst)}"')
        txt.green(f'[DONE]: "{str(mus_dst)}"')
    except Exception:
        traceback.print_exc()
        raise

if __name__=='__main__':
    args=handle_input(agr(('-i','--input'),default=P_DIR),agr(('-o','--output'),default=None),agr(('-m','--model'),default='voc'))
    if args.model.lower()=='inst':demucs.C.mn_audio_separate='UVR-MDX-NET-Inst_HQ_3.onnx'
    elif args.model.lower()=='voc':demucs.C.mn_audio_separate='UVR-MDX-NET-Voc_FT.onnx'
    process:demucs.Processor=cal_time(lambda:demucs.Processor(),'Load Processor')
    workspaces=find_workspaces(args.input,args.output)
    if not workspaces:sys.exit(0)
    for ws in workspaces:
        txt.cyan(f"Processing Separation: {ws.stem}")
        run(ws)