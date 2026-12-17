"""Local Korean transcription and timestamp-preserving caption review."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import tempfile

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def timecode(seconds):
    seconds, ms = divmod(round(seconds * 1000), 1000)
    hours, minutes = divmod(seconds // 60, 60)
    return f"{hours:02}:{minutes:02}:{seconds%60:02},{ms:03}"

def save_cues(folder, name, cues):
    srt = []
    previous_end = 0
    for i, cue in enumerate(cues, 1):
        start, end = cue["start"], cue["end"]
        if not all(math.isfinite(t) for t in (start,end)) or not previous_end <= start < end:
            raise ValueError(f"Check caption {i} times")
        if not cue["text"].strip() or "\n" in cue["text"] or "\r" in cue["text"] or len(cue["text"])>20:
            raise ValueError(f"Check caption {i} text (one line, 1–20 characters)")
        previous_end = end
        srt.append(f"{i}\n{timecode(start)} --> {timecode(end)}\n{cue['text']}")
    if not srt:
        raise ValueError("No speech detected")
    write_json(folder / (name+".json"), cues)
    (folder / (name+".srt")).write_text("\n\n".join(srt)+"\n", encoding="utf-8-sig")

def transcribe(args, folder):
    runtime = os.environ.get("STUDIO_CUDA_BIN")
    if args.device == "cuda" and os.name == "nt" and runtime:
        import ctypes
        runtime = Path(runtime).resolve(strict=True)
        dll_handle = os.add_dll_directory(str(runtime))
        cuda_libs = [ctypes.WinDLL(str(runtime/name)) for name in ("cublasLt64_12.dll","cublas64_12.dll")]
    from faster_whisper import WhisperModel
    model = WhisperModel(args.model, device=args.device, compute_type="float16" if args.device=="cuda" else "int8",
                         local_files_only=not args.download)
    segments, info = model.transcribe(str(args.media), language="ko", beam_size=5, word_timestamps=True, vad_filter=True)
    words, cues = [], []
    for segment in segments:
        cue = None
        for w in segment.words or []:
            word = w.word.strip()
            words.append(dict(text=w.word,start=w.start,end=w.end,probability=w.probability))
            if not word or w.end<=w.start:
                continue
            combined = (cue["text"]+w.word) if cue else word
            if cue and (len(combined)>20 or w.start-cue["end"]>.55):
                cues.append(cue)
                cue = None
            if cue:
                cue.update(text=combined,end=w.end)
            else:
                cue=dict(start=w.start,end=w.end,text=word)
        if cue:
            cues.append(cue)
    write_json(folder/"words.json", dict(language=info.language,device=args.device,words=words))
    save_cues(folder, "raw", cues)
    write_json(folder/"edits.json", {})

def review(args, folder):
    cues=json.loads(args.raw.read_text(encoding="utf-8-sig"))
    edits=json.loads(args.edits.read_text(encoding="utf-8-sig"))
    if not isinstance(edits,dict):
        raise ValueError("edits.json must map cue numbers to replacement strings")
    for number,text in edits.items():
        i=int(number)-1
        if not 0<=i<len(cues) or not isinstance(text,str):
            raise ValueError("Invalid edit "+number)
        cues[i]=dict(cues[i],text=text)
    save_cues(folder,"corrected",cues)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="command",required=True)
    t=subs.add_parser("transcribe")
    t.add_argument("media",type=Path)
    t.add_argument("output",type=Path)
    t.add_argument("--model",default="large-v3",help="local model folder or model name")
    t.add_argument("--device",choices=["cuda","cpu"],default="cuda")
    t.add_argument("--download",action="store_true",help="allow model download on first run")
    r=subs.add_parser("review")
    r.add_argument("raw",type=Path)
    r.add_argument("edits",type=Path)
    r.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.output.exists():
        parser.error("Choose a new output directory")
    folder=Path(tempfile.mkdtemp(prefix=".captions-",dir=args.output.parent))
    try:
        (transcribe if args.command=="transcribe" else review)(args,folder)
        folder.rename(args.output)
    finally:
        if folder.exists():
            shutil.rmtree(folder)
if __name__=="__main__":
    main()

