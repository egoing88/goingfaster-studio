from paint import P, GPU, quad
from pathlib import Path
import sys, json
import numpy as np

D = P / "Revision"
D.mkdir(exist_ok=True)
import subprocess as sp, time

n12 = """#version 330
in vec2 st;out float pix;
uniform sampler2D img;
void main(){
 ivec2 i=ivec2(gl_FragCoord.xy);
 ivec2 size=textureSize(img,0);
 if(i.y<size.y){vec3 c=texelFetch(img,i,0).rgb;pix=(16.+219.*dot(c,vec3(.2126,.7152,.0722)))/255.;return;}
 ivec2 a=ivec2(i.x&-2,(i.y-size.y)*2);
 vec3 c=texture(img,(vec2(a)+1.)/vec2(size)).rgb;
 float y=dot(c,vec3(.2126,.7152,.0722));
 pix=(128.+224.*((i.x&1)==0?(c.b-y)/1.8556:(c.r-y)/1.5748))/255.;
}"""


def ffcount(p):
    if not p.exists():
        return -1
    try:
        info = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-loglevel",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_streams",
                    "-of",
                    "json",
                    p,
                ]
            )
        )["streams"][0]
        assert (
            info["width"],
            info["height"],
            info["r_frame_rate"],
            info["avg_frame_rate"],
        ) == (3840, 2160, "60/1", "60/1")
        return int(info["nb_frames"])
    except Exception as er:
        print(er)
        return -1


def encoder(dst):
    return sp.Popen(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "nv12",
            "-s",
            "3840x2160",
            "-framerate",
            "60",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p4",
            "-tune",
            "hq",
            "-rc",
            "vbr",
            "-cq",
            "13",
            "-b:v",
            "0",
            "-g",
            "60",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-video_track_timescale",
            "60000",
            dst,
        ],
        stdin=sp.PIPE,
    )


def run(args):
    files = json.loads((P / "manifest.json").read_text("utf-8"))
    geo = np.load(P / "cache" / "blender.npz")
    g = GPU(geo)
    c = g.c
    nvp = c.program(vertex_shader=quad, fragment_shader=n12)
    nvp["img"] = 4
    cop = c.vertex_array(nvp, [])
    nvfb = c.framebuffer([c.texture((3840, 3240), 1)])

    def transfer(fbo):
        fbo.color_attachments[0].use(4)
        nvfb.use()
        cop.render(vertices=3)
        return nvfb.read(components=1, alignment=1)

    g.transfer = transfer
    unknown = set(args) - {Path(name).stem for _, name, *_ in files}
    if unknown:
        raise ValueError(f"Unknown shots: {unknown}")
    t0 = time.time()
    for id, name, a, b, _ in files:
        nm = Path(name).stem
        dst = D / Path(name).name
        if args and nm not in args:
            continue
        if dst.exists():
            raise FileExistsError(dst)
        records = json.loads((P / "cache" / (nm + ".motion")).read_text("utf8"))
        assert len(records) == b - a
        tmp = P / ("render_" + nm + ".mp4")
        out = encoder(tmp)
        tic = time.time()
        for (pose, mm), visible in records:
            out.stdin.write(g.render((np.array(pose), mm), visible))
        out.stdin.close()
        assert out.wait() == 0 and ffcount(tmp) == b - a
        tmp.replace(dst)
        print(
            f"{nm:14}   {b - a:5} frames   {(b - a) / (time.time() - tic):.1f} fps, elapsed {time.time() - t0:.1f}s",
            flush=True,
        )
    if not args:
        assert all(ffcount(D / Path(name).name) == b - a for i, name, a, b, _ in files)


if __name__ == "__main__":
    run(sys.argv[1:])
