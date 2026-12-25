// 2つの組み立てたページで、コードと CSS が「空白・コメント・書き方のちがい」をのぞいて完全に同じかを比べる。使い方：node same.mjs 前.html 後.html
import fs from 'fs';import {transformSync} from 'esbuild';
const pick=f=>{const h=fs.readFileSync(f,'utf8');const S=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]),C=[...h.matchAll(/<style>([\s\S]*?)<\/style>/g)].map(m=>m[1]).join('');
const o={minifyWhitespace:true,minifySyntax:true,charset:'utf8',legalComments:'none'};return {js:transformSync(S[S.length-1],{...o,loader:'js'}).code,data:S[0],css:transformSync(C,{...o,loader:'css'}).code,html:h.replace(/<script>[\s\S]*?<\/script>|<style>[\s\S]*?<\/style>|<!--.*?-->/g,'').replace(/\s+/g,'')}};
const a=pick(process.argv[2]),b=pick(process.argv[3]);let ng=0;for(const k in a){const ok=a[k]===b[k];ng+=!ok;console.log(k,ok?'同じ':'ちがう',a[k].length,b[k].length);if(!ok){let i=0;while(a[k][i]===b[k][i])i++;console.log(' 前',a[k].slice(Math.max(0,i-60),i+100));console.log(' 後',b[k].slice(Math.max(0,i-60),i+100))}}process.exit(ng?1:0);
