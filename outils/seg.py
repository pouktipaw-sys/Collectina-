import sys, time, numpy as np, onnxruntime as ort
from PIL import Image
S="/tmp/claude-0/s/692842284258/scratchpad"
so=ort.SessionOptions(); so.intra_op_num_threads=4
sess=ort.InferenceSession(f"{S}/models/birefnet_lite.onnx", so, providers=["CPUExecutionProvider"])
inp=sess.get_inputs()[0]; print(inp.name, inp.shape)
MEAN=np.array([0.485,0.456,0.406],np.float32); STD=np.array([0.229,0.224,0.225],np.float32)
def mask(img, size=1024):
    x=np.asarray(img.convert("RGB").resize((size,size),Image.BILINEAR),np.float32)/255
    x=((x-MEAN)/STD).transpose(2,0,1)[None]
    out=sess.run(None,{inp.name:x})[-1]
    m=1/(1+np.exp(-out[0,0]))
    return Image.fromarray((m*255).astype(np.uint8)).resize(img.size,Image.BILINEAR)
if __name__=="__main__":
    for t in sys.argv[1:]:
        import subprocess
        raw=subprocess.run(["ffmpeg","-v","error","-ss",t,"-i","/root/.claude/uploads/8d9e1ea8-27bc-5369-a5ef-317c6ae30100/7b157a40-IMG_1674.mp4","-frames:v","1","-vf","scale=720:1280","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        im=Image.frombytes("RGB",(720,1280),raw)
        t0=time.time(); m=mask(im); print("t",t,"sec",round(time.time()-t0,2))
        bg=Image.new("RGB",im.size,(240,40,130)); bg.paste(im,(0,0),m); bg.resize((270,480)).save(f"{S}/build/seg_{t}.png")
