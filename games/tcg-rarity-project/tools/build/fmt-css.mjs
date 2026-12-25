// CSS を「1つの決まりを1行」に整える。長いものは中身を1つずつの行に分ける。使い方：node fmt-css.mjs ファイル…
import fs from 'fs';import postcss from 'postcss';
const W=150,sp=s=>s.replace(/\s+/g,' ').trim();
const decl=d=>`${d.prop}:${d.prop.startsWith("--")?"":" "}${sp(d.raws.value?.raw??d.value)}${d.important?' !important':''};`;
function out(n,ind){const p='  '.repeat(ind);
  if(n.type==='comment')return p+'/* '+n.text.split('\n').map(x=>x.trim()).join('\n'+p+'   ')+' */';
  if(n.type==='decl')return p+decl(n);
  const head=n.type==='atrule'?`@${n.name}${n.params?' '+sp(n.params):''}`:sp(n.raws.selector?.raw??n.selector).replace(/,\s*/g,', ');
  if(!n.nodes)return p+head+';';
  if(n.nodes.every(x=>x.type==='decl')){const one=`${p}${head} { ${n.nodes.map(decl).join(' ')} }`;if(one.length<=W)return one;
    const L=[];let cur='';for(const d of n.nodes.map(decl)){if(cur&&(cur+' '+d).length>W-4-ind*2){L.push(cur);cur=d}else cur=cur?cur+' '+d:d}if(cur)L.push(cur);return `${p}${head} {\n${L.map(x=>p+'  '+x).join('\n')}\n${p}}`}
  return `${p}${head} {\n${body(n.nodes,ind+1)}\n${p}}`}
function body(nodes,ind){let s='';nodes.forEach((n,i)=>{const same=n.type==='comment'&&i>0&&!/\n/.test(n.raws.before||'')&&!n.text.includes('\n');
  if(same)s+=' '+out(n,0);else s+=(i?'\n':'')+(i&&/\n\s*\n/.test(n.raws.before||'')?'\n':'')+out(n,ind)});return s}
for(const f of process.argv.slice(2))fs.writeFileSync(f,body(postcss.parse(fs.readFileSync(f,'utf8')).nodes,0)+'\n');
