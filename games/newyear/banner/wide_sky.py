# the 16:9 night extended to the left: same sky gradient, city lights mirrored from a dark moment (no fireworks in it)
from PIL import Image, ImageChops
H, SRC, PAD, T = 1080, 1920, 1644, 610
sky = Image.open('ny-sky.png').crop((0, 0, 1, H)).resize((SRC + PAD, H))
curve = lambda v: 0 if v < 22 else min(255, round((v - 22) * 1.05))
y0 = int(H * .60)
tile = Image.open('ny-dark.png').convert('RGB').crop((0, y0, T, H)).point([curve(v) for v in range(256)] * 3)
lights = Image.new('RGB', sky.size)
for k in range(1, 4):   # mirrored, plain, mirrored... going left from the edge of the video
    lights.paste(tile.transpose(Image.FLIP_LEFT_RIGHT) if k % 2 else tile, (PAD - k * T, y0))
ImageChops.screen(sky, lights).save('ny-sky-wide.png')
