python -c "
from PIL import Image
W,H=1920,1080
im=Image.new('RGB',(1,H)); K=[(0,(6,7,22)),(.35,(9,11,33)),(.55,(17,18,50)),(.67,(25,25,64)),(.80,(17,18,46)),(1,(9,10,28))]
for y in range(H):
    f=y/(H-1)
    for (a,ca),(b,cb) in zip(K,K[1:]):
        if a<=f<=b:
            t=(f-a)/(b-a); t=t*t*(3-2*t); im.putpixel((0,y),tuple(round(ca[i]+(cb[i]-ca[i])*t) for i in range(3))); break
im.resize((W,H)).save('ny-sky.png')"
ffmpeg -v error -y -i ny-proxy.mp4 -loop 1 -framerate 24 -i ny-sky.png -filter_complex "
[0:v]split=3[a][b][c];
[a]trim=9.4:13.55,setpts=PTS-STARTPTS[p1];
[b]trim=2.2:5.55,setpts=PTS-STARTPTS[p2];
[c]trim=7.95:9.4,setpts=PTS-STARTPTS[p3];
[p1][p2]xfade=transition=fade:duration=0.25:offset=3.9[x];
[x][p3]xfade=transition=fade:duration=0.25:offset=6.95,format=gbrp,curves=all='0/0 0.075/0 0.3/0.26 1/1',eq=saturation=1.1,format=gbrp[f];
[1:v]noise=alls=3:allf=t,format=gbrp[s];
[s][f]blend=all_mode=screen:shortest=1,format=yuv420p[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 10 ny-master.mp4
T="/c/Работа/Текущие проекты/Клод/Victoria’s Game Nights/Work/merry-quizmas/trailer-video"
ffmpeg -v error -y -i ny-master.mp4 -an -vf "scale=854:-2:flags=lanczos" -c:v libx264 -preset slow -crf 28 -pix_fmt yuv420p -movflags +faststart "$T/newyear-m.mp4" &
ls -la "$T" | grep newyear

wait
