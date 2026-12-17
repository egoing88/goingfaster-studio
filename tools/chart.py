"""Render the original 4K60 illustrative RPM graphic into a fresh folder."""
import argparse
import math
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("output",type=Path)
args=parser.parse_args()
args.output.mkdir(parents=True,exist_ok=False)
os.chdir(args.output)
media=Path(".")
size = (3840,2160)
bg = Image.new("RGB",size,"#101820")
d = ImageDraw.Draw(bg)
def font(px, name="malgunbd.ttf"):
    return ImageFont.truetype("C:/Windows/Fonts/"+name,px)
d.rounded_rectangle((235,825,3605,1690),radius=45,fill="#17252e")
d.text((335,890),"엔진 회전수",font=font(62),fill="#e7edef")
d.text((3230,1555),"시간 →",font=font(48),fill="#aec3c5")
for y in [1100,1250,1400,1550]:
    d.line((390,y,3440,y), fill="#35464d",width=3)
def point(f):
    return (round(410+2990*f),round(1450-305*math.exp(-((f-.66)/.16)**2)-80*f))
d.line([point(i/1799) for i in range(1800)],fill="#83d4cd",width=11)
bg.save(media/"chart.png")
dot = Image.new("RGBA",(75,75)); p=ImageDraw.Draw(dot)
p.ellipse((2,2,72,72),fill="#fe5f55");p.ellipse((24,24,50,50),fill="#fff2df")
dot.save(media/"indicator.png")
def run(args):
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",*args],check=True)
run(["-loop","1","-framerate","60","-i","chart.png","-i","indicator.png",
     "-filter_complex","[0:v][1:v]overlay=x='373+2990*t/29.983333':y='1413-305*exp(-pow((t/29.983333-0.66)/0.16,2))-80*t/29.983333':format=yuv420",
     "-frames:v","1800","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","chart-motion.mp4"])
