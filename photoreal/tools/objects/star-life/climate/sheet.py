"""python climate/sheet.py CLIMATE_OUT_DIR: puts planet-climate's pictures together with their light and temperature. Needs g30, g40, g44, g58 .png (globes) in LIFE_OUT and yr30, yr42 .png (ground) in the folder given."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image; from sheet_star import label, OUT
z = 900; s = Image.new('RGB', (4 * z, z))
for i, (y, t) in enumerate(((30, 'NONE   year 30\nstarlight 1.00   mean 15 °C   sea frozen 6 %'), (40, 'BLOOM   year 40\nstarlight .70   mean -4 °C   sea frozen 37 %'), (44, 'BLOOM   year 44\nstarlight .61   mean -52 °C   sea frozen 100 %'), (58, 'AFTER THE COLLAPSE   year 58\nstarlight .99   mean -15 °C   sea frozen 90 %'))): s.paste(Image.open(f'{OUT}/g{y}.png').resize((z, z), Image.LANCZOS), (i * z, 0)); label(s, (i * z + 24, 22), t, 24)
s.save(OUT + '/planet-stages.png'); a = [Image.open(f'{sys.argv[1]}/yr{y}.png').convert('RGB') for y in (30, 42)]; s = Image.new('RGB', (a[0].width, 2 * a[0].height))
for i, (x, t) in enumerate(zip(a, ('BEFORE   year 30   starlight 1.00', 'DURING THE BLOOM   year 42   starlight .62   same place, month, hour and exposure'))): s.paste(x, (0, i * a[0].height)); label(s, (24, i * a[0].height + 22), t, 24)
s.save(OUT + '/planet-ground.png')
