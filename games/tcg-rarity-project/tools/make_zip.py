"""作業フォルダをまとめて tcg-rarity-project.zip にする。使い方：python3 tools/make_zip.py
入れないもの：前の版（old/）、index.html の写し（battle_view/）、npm の部品、一時ファイル。"""
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'tcg-rarity-project.zip'
TOP = ['CLAUDE.md', '引き継ぎメモ.md', 'game-spec.md', 'デザインとUIのこだわり.md', 'rarity-list.md', 'standard-ranking.md',
       'cards.csv', 'looks.csv', 'fx.csv', 'battle', 'tools', 'design', 'lobby-design', 'card-design', 'title-design', 'vs-design', 'fx-canvas']
SKIP = {'node_modules', '__pycache__'}

files = []
for name in TOP:
    p = ROOT / name
    files += [p] if p.is_file() else [f for f in sorted(p.rglob('*')) if f.is_file() and not SKIP & set(f.parts)]
OUT.unlink(missing_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in files:
        z.write(f, f.relative_to(ROOT).as_posix())
print(len(files), 'ファイル', round(OUT.stat().st_size / 1e6, 1), 'MB')
