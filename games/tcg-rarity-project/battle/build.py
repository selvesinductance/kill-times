"""ゲームを1つの index.html に組み立てる。

使い方：  python3 build.py            空白とコメントを消して組み立てる（公開用。ふだんはこれ）
          python3 build.py --plain    消さずに組み立てる（中を読みたいとき）

読む順番は、下の JS と CSS の並びのとおり。ほかのファイルの名前をそのまま使える。
ただし、読み込んだときにすぐ使う const と let は、使う側より上に置く。
JS は2つに分けて読む（v3.61）：start までが「先に読む分」（タイトルを出す）、そのあとが「あとで読む分」（3D と合間の画面）。
先に読む分のファイルから、あとで読む分の名前を使ってよいのは、タイトルのボタンが押せるようになってから動く関数の中だけ。
道具が消えていたら：  cd ../tools/build && npm install
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
TOOLS = HERE.parent / 'tools/build/node_modules/.bin'
THREE = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'

JS = [
    ('base', 'いちばん下の道具（乱数・待つ・文字の置きかえなど）と、数の決まり'),
    ('state', '相場の状態：順位、過熱度、価値の動かし方、新規上場'),
    ('save', 'セーブ：始めから・読む・書く・別のタブとの合わせ方・順位の記録'),
    ('opponent', 'カードを手に入れる、相手（CPU）と市場の5枚を決める'),
    ('card-draw', 'カードの絵（ふつうの描き方）と、右上の引用'),
    ('card-fx', 'カードごとの演出（74枚）'),
    ('card-canvas', 'カードの裏、文字の読み込み、画面に出すカード'),
    ('title', 'タイトル、カードの壁、長押しの完全リセット'),
    ('start', '起動の前半：タイトルを出して、残りを読み込む'),
    ('scene', '3D の土台：描画の設定、光、材質、布や木の絵'),
    ('hall', '昼の取引所（まわりの建物・設備・掲示板）'),
    ('gloves', '手袋の形（計算で作る）'),
    ('table', '対戦卓、椅子、名札、山札'),
    ('card-mesh', '3D のカード'),
    ('tween', '物を動かす'),
    ('camera', 'カメラの場所'),
    ('confetti', '紙吹雪'),
    ('hand', '手札の並べ方（自分・相手）'),
    ('match-hud', '対戦中の表示（上の文、点数、ガイド、めくった2枚のあいだの文字）'),
    ('match', '対戦の進み方、一時停止、終わりの窓、対戦を始める'),
    ('settle', '大引け：相場を動かし、結果を手元に入れる'),
    ('windows', '窓（確かめる窓、カードのくわしい説明）'),
    ('tutorial', '説明の窓とチュートリアル'),
    ('draft', 'ドラフト'),
    ('lobby-parts', '合間の画面で使い回す部品（アイコン、行、画面の状態）'),
    ('achievements', '実績'),
    ('toast', 'お知らせと、市場の吹き出し'),
    ('lobby', '合間の画面の切り替え、描き直し、ナビ'),
    ('home', 'ホーム'),
    ('log', 'ログ'),
    ('ranking', '相場：順位表と理想の並び'),
    ('deck', 'デッキ'),
    ('dex', '図鑑'),
    ('settings', '設定'),
    ('lobby-input', '合間の画面の操作'),
    ('news', '次の急変、市況ニュース、インサイダー情報、合間の始まり'),
    ('shop', '市場'),
    ('pack-art', 'パックの袋の絵'),
    ('pack-tear', '袋を破って開けるところ、所持金の数字の動き'),
    ('joker', 'ジョーカーとかけら'),
    ('pack', 'パックの中身'),
    ('quiz', '相場当て'),
    ('hand-input', '手札の操作（マウス・指・キー）'),
    ('versus', '対人モード'),
    ('render', '描画：うしろのぼかしと、画面の大きさ'),
    ('loop', '毎フレームの処理'),
    ('debug', '試験用の窓口（__dbg）'),
    ('boot', '起動の後半：3D を用意して、ボタンを押せるようにする'),
]
CSS = [
    ('base', '色・角丸・文字の決まり、ボタン、読み込み中'),
    ('title', 'タイトル'),
    ('parts', 'カード、一覧の行など、どこでも使う部品'),
    ('lobby', '合間の画面の骨組み、ナビ、共通の部品、プルダウン'),
    ('home', 'ホーム'),
    ('log', 'ログと実績'),
    ('ranking', '相場'),
    ('deck', 'デッキ、図鑑、ジョーカーの数'),
    ('settings', '設定、お知らせ'),
    ('shop', '市場、市場の吹き出し'),
    ('pack', 'パック、ドラフト、相場当て'),
    ('match', '対戦中の画面、終わりの窓、一時停止'),
    ('windows', '窓、カードのくわしい説明'),
    ('dark', '窓と対戦の終わりのダーク'),
    ('versus', '対人モード'),
]


def read(path):
    return (HERE / path).read_text(encoding='utf-8')


def shrink(text, kind):
    """空白とコメントだけを消す。名前は変えない（試験が go() や startMatch() を呼ぶため）。
    JS に esbuild を使わないのは、{ } の中の関数を別の名前に書きかえてしまうから。"""
    if kind == 'js':
        cmd = [str(TOOLS / 'terser'), '--format', 'ascii_only=false,comments=false,max_line_len=2000']
    else:
        cmd = [str(TOOLS / 'esbuild'), '--loader=css', '--minify-whitespace', '--charset=utf8', '--log-level=error']
    return subprocess.run(cmd, input=text, capture_output=True, text=True, check=True).stdout


def build(plain=False):
    names = [name for name, _ in JS]
    cut = names.index('start') + 1
    first, late = (''.join(read(f'src/{name}.js') for name in part) for part in (names[:cut], names[cut:]))
    css = ''.join(read(f'css/{name}.css') for name, _ in CSS)
    if not plain:
        first, late, css = shrink(first, 'js'), shrink(late, 'js'), shrink(css, 'css')
    # あとで読む分は、文字のまま置いておき、タイトルが出てから start.js が動かす
    scripts = f'<script type="text/plain" id="late">\n{late}</script>\n<script>\n{read("data.js")}</script>\n<script>\n{first}</script>'
    page = read('page.html').replace('<!-- THREE -->', THREE)
    return page.replace('<!-- CSS -->', f'<style>\n{css}</style>').replace('<!-- JS -->', scripts)


def check_files():
    """並びに書き忘れたファイルや、なくなったファイルがないか"""
    for folder, listed in (('src', JS), ('css', CSS)):
        have = {p.stem for p in (HERE / folder).iterdir()}
        want = {name for name, _ in listed}
        if have != want:
            sys.exit(f'{folder} の並びとファイルが合わない：{sorted(have ^ want)}')


if __name__ == '__main__':
    check_files()
    page = build('--plain' in sys.argv)
    (HERE / 'index.html').write_text(page, encoding='utf-8')
    print(len(page.encode()))
