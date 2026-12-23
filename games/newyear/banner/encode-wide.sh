T="/c/Работа/Текущие проекты/Клод/Victoria’s Game Nights/Work/merry-quizmas/trailer-video"
ffmpeg -v error -y -i ny-proxy.mp4 -loop 1 -framerate 24 -i ny-sky-wide.png -filter_complex "
[0:v]split=3[a][b][c];
[a]trim=9.4:13.55,setpts=PTS-STARTPTS[p1];
[b]trim=2.2:5.55,setpts=PTS-STARTPTS[p2];
[c]trim=7.95:9.4,setpts=PTS-STARTPTS[p3];
[p1][p2]xfade=transition=fade:duration=0.25:offset=3.9[x];
[x][p3]xfade=transition=fade:duration=0.25:offset=6.95,format=gbrp,curves=all='0/0 0.075/0 0.3/0.26 1/1',eq=saturation=1.1,format=gbrp,pad=3564:1080:1644:0:black[f];
[1:v]noise=alls=3:allf=t,format=gbrp[s];
[s][f]blend=all_mode=screen:shortest=1,scale=2112:640:flags=lanczos,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -preset medium -crf 25 -pix_fmt yuv420p -movflags +faststart "$T/newyear-loop.mp4"
ffmpeg -v error -y -i "$T/newyear-loop.mp4" -frames:v 1 -q:v 4 "$T/newyear-poster.jpg"
ffmpeg -v error -y -i "$T/newyear-loop.mp4" -vf "fps=0.8,scale=1056:-1,tile=2x4" -frames:v 1 shots/ny-wide.png
ls -la "$T" | grep newyear
