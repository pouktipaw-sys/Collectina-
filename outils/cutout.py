import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, "/tmp/claude-0/s/692842284258/scratchpad")
from seg import mask
S="/tmp/claude-0/s/692842284258/scratchpad"
SRC={"1674":"/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/7b157a40-IMG_1674.mp4","1670":"/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/66683c25-IMG_1670.mp4"}
def frame(src,t):
    raw=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",SRC[src],"-frames:v","1","-vf","scale=1080:1920","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return Image.frombytes("RGB",(1080,1920),raw)
for spec in sys.argv[1:]:
    src,t=spec.split(":")
    im=frame(src,float(t)); m=mask(im)
    m=m.point(lambda v:255 if v>110 else 0).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.5))
    rgba=im.copy(); rgba.putalpha(m); bb=m.getbbox(); rgba=rgba.crop(bb)
    rgba.save(f"{S}/cut/{src}_{t}.png")
    bg=Image.new("RGB",rgba.size,(240,40,130)); bg.paste(rgba,(0,0),rgba); bg.thumbnail((240,420)); 
    c=Image.new("RGB",(240,420),(240,40,130)); c.paste(bg,(0,0)); c.save(f"{S}/cut/prev_{src}_{t}.png")
    print(spec, bb, flush=True)
