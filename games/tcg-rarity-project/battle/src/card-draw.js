// カードの絵（ふつうの描き方）と、右上の引用

const SG = '"Space Grotesk","Noto Sans JP",sans-serif',
  JP = '"Noto Sans JP",sans-serif';
const FLAME = new Path2D('M7 1c.5 2.8 4.5 4.6 4.5 8.6A4.5 4.5 0 0 1 2.5 9.6c0-1.8 1-3 2-3.8.2 1.4.9 2.2 1.8 2.5C6.6 6.4 6.2 3.6 7 1z');
function rr(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function hueShift(hex, deg) {
  let r = parseInt(hex.slice(1, 3), 16) / 255,
    g = parseInt(hex.slice(3, 5), 16) / 255,
    b = parseInt(hex.slice(5, 7), 16) / 255;
  const mx = Math.max(r, g, b),
    mn = Math.min(r, g, b),
    l = (mx + mn) / 2;
  let h = 0,
    s = 0;
  if (mx !== mn) {
    const d = mx - mn;
    s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
    h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    h *= 60;
  }
  return `hsl(${(h + deg) % 360},${s * 100}%,${l * 100}%)`;
}
function paint(ctx, c, x0, y0, x1, y1, hue) {
  if (c[0] !== '@') return c;
  const cols = LOOKS[c] || ['#cccccc', '#999999'],
    g = ctx.createLinearGradient(x0, y0, x1, y1);
  cols.forEach((col, i) => g.addColorStop(cols.length === 1 ? 0 : i / (cols.length - 1), hue ? hueShift(col, hue) : col));
  return g;
}
// アイコンの形を、LOOKS の配色で塗った絵（v3.53）：ジョーカーのスペード（@aurora）と、かけらのパズル（@holo）
let lookN = 0;
const lookSVG = (icon, look, cls = '') => {
  const n = 'lk' + ++lookN,
    C = LOOKS[look];
  return `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="${n}" x1="0" y1="0" x2="1" y2="1">${C.map((c, i) => `<stop offset="${i / (C.length - 1)}" stop-color="${c}"/>`).join('')}</linearGradient></defs><path d="${ICONS[icon]}" fill="url(#${n})"/></svg>`;
};
const jokerCard = w =>
  `<div class="cv jkc" role="img" aria-label="ジョーカー" style="width:${w}px;height:${Math.round(w * 1.4)}px">${lookSVG('spade', '@aurora')}</div>`; // 白い地のまん中に、オーロラの配色のスペード
const chipBg = c => (c[0] === '@' ? `linear-gradient(90deg,${(LOOKS[c] || ['#ccc']).join(',')})` : c);
const KIN = '、。，．・ー）」』】〕！？ァィゥェォッャュョヮヵヶぁぃぅぇぉっゃゅょゎ!?),.:;';
function wrapText(ctx, text, maxW) {
  const toks = text.match(/[A-Za-z0-9.'&+\-]+\s?|\s|./gu) || [];
  const lines = [];
  let cur = '';
  for (let t of toks) {
    if (ctx.measureText(cur + t).width <= maxW || !cur) {
      if (!cur && ctx.measureText(t).width > maxW) {
        for (const ch of t) {
          if (ctx.measureText(cur + ch).width > maxW && cur) {
            lines.push(cur);
            cur = '';
          }
          cur += ch;
        }
      } else cur += t;
    } else if (KIN.includes(t[0])) cur += t;
    else {
      lines.push(cur.trimEnd());
      cur = t.trimStart();
    }
  }
  if (cur) lines.push(cur);
  return lines;
}
function quotesOf(id) {
  if (!S) return [];
  // カードの右上に出す引用（新しいものから）：インサイダー情報 → 市況ニュース → 取引停止・新規上場
  const hit = it => (it.ids && it.ids.includes(id)) || (it.g != null && CARDS[id][3] === it.g),
    out = [];
  (S.intel || [])
    .slice()
    .reverse()
    .forEach(it => {
      if (it.badge && hit(it)) out.push({t: it.badge, src: '関係者筋', ic: 'eye'});
    });
  (S.mnews || []).forEach(n => {
    if (hit(n)) out.push({t: n.text, src: n.src || 'レアリティ市況通信', ic: 'news'});
  });
  if (isHalt(id)) out.push({t: `${nameOf(id)}、取引停止`, src: 'レアリティ市況通信', ic: 'news'});
  if (S.ipo && S.ipo[id]) out.push({t: `${nameOf(id)}、新規上場`, src: 'レアリティ市況通信', ic: 'news'});
  return out;
}
const quotesTitle = id =>
  quotesOf(id)
    .map(x => `「${x.t}」— ${x.src}`)
    .join('\n');
function qIcon(ctx, ic, x, y) {
  // 引用の小さなアイコン（新聞・目）。x, y は左上、9×8
  ctx.save();
  ctx.strokeStyle = ctx.fillStyle = '#6A6A70';
  ctx.lineWidth = 1;
  if (ic === 'eye') {
    ctx.beginPath();
    ctx.ellipse(x + 4.5, y + 4, 4.5, 2.8, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x + 4.5, y + 4, 1.5, 0, Math.PI * 2);
    ctx.fill();
  } else {
    ctx.strokeRect(x + 0.5, y + 0.5, 9, 8);
    ctx.fillRect(x + 2, y + 2, 3, 3);
    ctx.fillRect(x + 6, y + 2, 2, 1);
    ctx.fillRect(x + 6, y + 4, 2, 1);
    ctx.fillRect(x + 2, y + 6, 6, 1);
  }
  ctx.restore();
}
function drawCardBase(ctx, id, o = {}) {
  /* ふつうのカードの絵。o.nm 名前を変える / o.stripBg 下の帯の地の色 / o.stripTxt [順位と価値の文字, 大きさ] / o.noAbbr・o.noSmall 略号を描かない / o.abbrPx 大きな略号の大きさ（演出で使う） */
  const [a, n0, c, g] = CARDS[id],
    k = o.k || 2,
    n = o.nm || n0;
  ctx.save();
  ctx.setTransform(k, 0, 0, k, 0, 0);
  ctx.clearRect(0, 0, 250, 350);
  rr(ctx, 0, 0, 250, 350, 14);
  ctx.clip();
  ctx.fillStyle = '#fff';
  ctx.fillRect(0, 0, 250, 350);
  ctx.fillStyle = paint(ctx, c, 0, 0, 250, 0, o.hue);
  ctx.fillRect(0, 0, 250, 12);
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';
  ctx.fillStyle = '#1B1B1F';
  ctx.font = `700 13px ${SG}`;
  if (!o.noSmall) ctx.fillText(a, 14, 23);
  if (!o.hidden && !o.noHeat) {
    // 過熱度のメーター（対戦中は隠す）
    const h = heatOf(id),
      fl = floorOf(S.v[id]),
      hot = h >= 75;
    ctx.fillStyle = '#ECECEF';
    rr(ctx, 16, 70, 8, 222, 4);
    ctx.fill();
    if (h > 0) {
      ctx.save();
      rr(ctx, 16, 70, 8, 222, 4);
      ctx.clip();
      const gr = ctx.createLinearGradient(0, 292, 0, 70);
      gr.addColorStop(0, '#FFD54F');
      gr.addColorStop(0.6, '#FF7043');
      gr.addColorStop(1, '#D32F2F');
      ctx.fillStyle = gr;
      const hh = (222 * h) / 100;
      ctx.fillRect(16, 292 - hh, 8, hh);
      ctx.restore();
    }
    if (fl > 0) {
      ctx.fillStyle = '#A0A0A0';
      ctx.fillRect(14, Math.round(70 + 222 * (1 - fl / 100) - 0.5), 12, 1);
    }
    ctx.save();
    ctx.translate(13, 50);
    if (hot) {
      ctx.shadowColor = '#FF5722';
      ctx.shadowBlur = 7;
      ctx.fillStyle = '#FF7043';
      ctx.fill(FLAME);
      ctx.shadowBlur = 0;
    }
    ctx.strokeStyle = '#D84315';
    ctx.lineWidth = 1.6;
    ctx.lineJoin = 'round';
    ctx.stroke(FLAME);
    ctx.restore();
  }
  // 真ん中の大きな略称（カードの色、灰色の縁取り）
  ctx.font = `700 ${o.abbrPx || 56}px ${SG}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.letterSpacing = o.abbrPx ? '0px' : '-2px';
  const ax = 125 - 1,
    ay = 145;
  if (o.noAbbr) {
  } else if (o.abbrPx) {
    ctx.fillStyle = c[0] === '@' ? paint(ctx, c, ax - 10, ay - 3, ax + 10, ay + 3, o.hue) : c;
    ctx.fillText(a, ax, ay);
  } else if (c[0] !== '@') {
    ctx.lineJoin = 'round';
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#A0A0A0';
    ctx.strokeText(a, ax, ay);
    ctx.fillStyle = c;
    ctx.fillText(a, ax, ay);
  } else {
    const w = ctx.measureText(a).width;
    ctx.fillStyle = paint(ctx, c, ax - w / 2, ay - 28, ax + w / 2, ay + 28, o.hue);
    ctx.fillText(a, ax, ay);
    ctx.lineWidth = 1;
    ctx.strokeStyle = '#A0A0A0';
    ctx.strokeText(a, ax, ay);
  }
  ctx.letterSpacing = '0px';
  // レアリティ名（17px、折り返し）
  ctx.font = `900 17px ${JP}`;
  ctx.fillStyle = '#1B1B1F';
  ctx.textBaseline = 'top';
  wrapText(ctx, n, 222).forEach((ln, i) => ctx.fillText(ln, 125, 184 + i * 23));
  // 系統（「系」は省く）
  ctx.font = `700 11px ${JP}`;
  ctx.fillStyle = '#5A5A60';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'alphabetic';
  ctx.fillText(GROUPS[g], 236, 294);
  // 右上の引用（4.2）：名指しされたときだけ。記事の引用風で、見出しは1行（入らなければ「…」）。1つなら「見出し」と「— アイコン 出どころ」の2行。
  // 2つ以上なら出どころは書かず、見出しの右にアイコンだけ（決まった幅の枠でそろえる）。3つ以上なら新しい2つと「ほか◦件」。対戦中も出す（v2.77）
  const qs = quotesOf(id);
  if (qs.length) {
    const bx = 110,
      by = 18,
      bw = 128,
      many = qs.length > 1,
      bh = qs.length > 2 ? 52 : 38;
    ctx.fillStyle = '#F1F1F3';
    rr(ctx, bx, by, bw, bh, 6);
    ctx.fill();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'top';
    const line = (t, y, w) => {
      ctx.font = `700 11px ${JP}`;
      ctx.fillStyle = '#1B1B1F';
      const fit = u => ctx.measureText('「' + u + '」').width <= w;
      if (!fit(t)) {
        while (t.length > 1 && !fit(t + '…')) t = t.slice(0, -1);
        t += '…';
      }
      ctx.fillText('「' + t + '」', bx + 5, y);
    };
    if (!many) {
      line(qs[0].t, by + 6, bw - 10);
      ctx.font = `400 9px ${JP}`;
      ctx.fillStyle = '#6A6A70';
      ctx.fillText('—', bx + 8, by + 23);
      qIcon(ctx, qs[0].ic, bx + 20, by + 23);
      ctx.fillStyle = '#6A6A70';
      ctx.fillText(qs[0].src, bx + 34, by + 23);
    } else {
      qs.slice(0, 2).forEach((x, i) => {
        line(x.t, by + 5 + i * 15, bw - 24);
        qIcon(ctx, x.ic, bx + bw - 15, by + 8 + i * 15);
      });
      if (qs.length > 2) {
        ctx.font = `400 9px ${JP}`;
        ctx.fillStyle = '#6A6A70';
        ctx.fillText(`ほか${qs.length - 2}件`, bx + 8, by + 37);
      }
    }
  }
  // 相場の帯
  ctx.fillStyle = o.stripBg || '#1B1B1F';
  ctx.fillRect(0, 304, 250, 46);
  const base = 334;
  ctx.textBaseline = 'alphabetic'; // 右上に引用があると 'top' のまま残り、帯の文字が下へずれていた（v3.48）
  ctx.textAlign = 'left';
  ctx.fillStyle = '#C9C9CE';
  ctx.font = `400 11px ${JP}`;
  ctx.fillText('相場', 14, base);
  const ht = !o.hidden && isHalt(id),
    pink = !o.hidden && !ht && !!S.rev; // 価値観の逆転中は、順位を薄いピンク（#FF9EA8。4.2）
  ctx.textAlign = 'center';
  ctx.fillStyle = pink ? '#FF9EA8' : '#fff';
  ctx.font = `700 18px ${JP}`;
  ctx.fillText('位', 125, base);
  ctx.textAlign = 'right';
  ctx.font = `700 18px ${SG}`;
  if (o.stripTxt) {
    const [t, fs] = o.stripTxt;
    ctx.font = `700 ${fs}px ${SG}`;
    ctx.fillText(t, 115, base);
    ctx.font = `500 9px ${SG}`;
    ctx.fillStyle = '#8A8A90';
    ctx.textBaseline = 'top';
    ctx.fillText(t, 240, 308);
  } /* NaNレアなど：順位と価値がその言葉 */
  else if (o.hidden) {
    ctx.fillText('？？？', 115, base);
    ctx.font = `500 9px ${SG}`;
    ctx.fillStyle = '#8A8A90';
    ctx.textBaseline = 'top';
    ctx.fillText('？？？', 240, 308);
  } else {
    ctx.fillText(ht ? '—' : fmt(rankOf(id)), 115, base); // 取引停止中は「— 位　順位表の外」（4.2）
    const d = deltaOf(id);
    ctx.textAlign = 'left';
    ctx.font = `700 11px ${JP}`;
    ctx.fillStyle = ht ? '#8A8A90' : d > 0 ? '#7CE0A3' : d < 0 ? '#FF8A80' : S.ipo && S.ipo[id] ? '#C9C9CE' : '#8A8A90';
    ctx.fillText(ht ? '順位表の外' : deltaText(id), 136, base + 4);
    ctx.textAlign = 'right';
    ctx.font = `500 9px ${SG}`;
    ctx.fillStyle = '#8A8A90';
    ctx.textBaseline = 'top';
    ctx.fillText(fmt(S.v[id]), 240, 308);
  }
  ctx.restore();
}
function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
