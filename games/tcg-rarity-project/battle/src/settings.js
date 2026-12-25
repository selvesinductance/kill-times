// 設定

function renderSettings(m) {
  const f = S.settings.freqNext || S.settings.freq,
    desc = {なし: '急変は起きない', 少なめ: '対戦6回に1回くらい', ふつう: '対戦3回に1回くらい', 多め: '対戦2回に1回くらい', カオス: '毎回'}[
      f
    ];
  m.innerHTML = `<div class="stg"><b class="pcOnly" style="font-size:24px;font-weight:900;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.45)">設定</b>
    <section class="pn tile" aria-label="見た目"><b style="font-size:16px">見た目</b><div class="seg segin" role="radiogroup"><button role="radio" data-thm="light" aria-checked="${S.settings.theme !== 'dark'}">ライト</button><button role="radio" data-thm="dark" aria-checked="${S.settings.theme === 'dark'}">ダーク</button></div></section>
    <section class="pn tile" aria-label="急変の頻度"><div class="tl" style="margin:0;flex-wrap:wrap"><b>急変の頻度</b><span class="sb">変えると次の対戦から</span></div><div class="seg segin" role="radiogroup">${Object.keys(
      FREQ
    )
      .map(k => `<button role="radio" data-freq="${k}" aria-checked="${k === f}">${k}</button>`)
      .join('')}</div>
      <div><b>${f}</b>：${desc}${f === 'なし' ? '。市場のインサイダー情報も買えない' : '、相場に急変が起きる（バブル崩壊・急騰・系統の暴落と高騰）'}。</div>${S.settings.freqNext ? '<div class="sb">この合間ではインサイダー情報を開けたので、変更は次の対戦のあとの合間から効く（いまの合間の急変は「' + esc(S.settings.freq) + '」で決まっている）。</div>' : ''}</section>
    <section class="pn tile" aria-label="タイトル"><button class="rst ttl" data-title>タイトルへ</button></section>
    <section class="pn tile" aria-label="リセット"><b style="font-size:16px">リセット</b><div>ドラフトからやり直す。</div>
      <div class="kp"><em>消える</em><span class="l">持っているカードとデッキ</span><span class="l">相場（順位は最初から）</span><span class="l">ログ</span><span class="l" data-mny="gone"${rstKeep ? ' hidden' : ''}>お金（最初の額に戻る）</span></div>
      <div class="kp"><em>残る</em><span data-mny="kept"${rstKeep ? '' : ' hidden'}>お金</span><span>図鑑</span><span>実績</span><span>ジョーカー</span><span>理想の並び</span><span>この設定</span></div>
      <div class="rstRow"><button class="rst" data-reset>リセットする</button><label class="chk"><input type="checkbox" id="rstKeep"${rstKeep ? ' checked' : ''}>所持金を残す</label></div><div class="sb">長押しすると、全てのデータを消して完全リセットする</div></section></div>`;
}
