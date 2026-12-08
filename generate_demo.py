from PIL import Image, ImageDraw
from pathlib import Path
frames=[]
for i in range(48):
    im=Image.new("RGB",(720,360),"#f1f5f9")
    d=ImageDraw.Draw(im)
    d.text((25,25),"INDUSTRIAL EDGE GATEWAY | Illustrative simulation",fill="#172554")
    offline=12<=i<30
    queued=max(0,i-12) if offline else max(0,18-(i-30)*3) if i>=30 else 0
    for x,label in [(30,"Modbus"),(270,"SQLite queue"),(510,"MQTT")]:
        d.rounded_rectangle((x,100,x+180,210),12,fill="white",outline="#2563eb",width=3)
        d.text((x+15,125),label,fill="#172554")
    d.text((285,170),f"Queued: {queued}",fill="#172554")
    d.text((525,170),"OFFLINE" if offline else "ONLINE",fill="#b91c1c" if offline else "#15803d")
    d.text((25,300),"Concept animation; queue values are illustrative.",fill="#475569")
    frames.append(im)
Path("results").mkdir(exist_ok=True)
frames[0].save("results/demo.gif",save_all=True,append_images=frames[1:],duration=200,loop=0)
