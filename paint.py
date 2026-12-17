from datetime import datetime, date, timezone
from pathlib import Path
import argparse
import subprocess

START = date(2026, 12, 20)
SHADES = [0, 1, 3, 6, 12]
ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--preview', action='store_true')
args = parser.parse_args()
today = datetime.now(timezone.utc).date()
day = (today - START).days
matrix = (ROOT / 'painting.txt').read_text().splitlines()
assert len(matrix) == 7 and all(len(r) == 52 and set(r) <= set('01234') for r in matrix)
if args.preview:
    for row in matrix:
        print(''.join('⬛🟩🟩🟩🟩'[int(v)] for v in row))
    print('Total planned brushstrokes:', sum(SHADES[int(v)] for row in matrix for v in row))
    print('Start:', START)
    raise SystemExit(0)
if not 0 <= day < 364:
    print('Outside painting period.')
    raise SystemExit(0)
column, row = divmod(day, 7)
shade = int(matrix[row][column])
folder = ROOT / 'strokes'
folder.mkdir(exist_ok=True)
for stroke in range(1, SHADES[shade] + 1):
    pixel = folder / f'{today}-{stroke:02}.txt'
    relative = str(pixel.relative_to(ROOT))
    if subprocess.run(['git','ls-files','--error-unmatch',relative],cwd=ROOT,capture_output=True).returncode == 0:
        continue
    pixel.write_text(f'Date: {today}\nPixel: {column},{row}\nShade: {shade}\nStroke: {stroke}\n')
    subprocess.run(['git','add','--',relative],cwd=ROOT,check=True)
    subprocess.run(['git','commit','-m',f'Paint pixel ({column},{row}), stroke {stroke}','--',relative],cwd=ROOT,check=True)
print(f'Pixel ({column},{row}): level {shade}')
