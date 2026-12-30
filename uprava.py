#!/usr/bin/env python3
"""Jednorázově upraví index.html, aby načítal kvízy ze složky dml/."""
import re, shutil, sys

JS = r"""// Názvy původních kvízů (klíč = jméno souboru bez .json). Neměňte je, váže se na ně uložený postup.
const NAZVY={uvod_do_logiky:'Úvod do logiky',logika_pokracovani:'Logika pokračování',mnoziny_zobrazeni:'Množiny, zobrazení',teorie_cisel:'Teorie čísel',relace_ekvivalence_usporadani:'Relace, ekvivalence, uspořádání',kombinatorika:'Kombinatorika'};
const get=async url=>{const r=await fetch(url,{cache:'no-cache'});if(!r.ok)throw new Error(url+': '+r.status);return r.text()};
async function listDir(){
  // GitHub Pages: seznam.json sestaví Jekyll; jinde se přečte výpis adresáře
  try{return JSON.parse(await get('seznam.json')).filter(Boolean)}catch{}
  const doc=new DOMParser().parseFromString(await get('dml/'),'text/html');
  return [...new Set([...doc.querySelectorAll('a[href]')].map(a=>decodeURIComponent(a.getAttribute('href').split('/').pop())).filter(f=>f.endsWith('.json')))];
}
// jednorázově převede postup z ručně nahrané kopie (ta má id podle jména souboru)
function migrate(from,to){
  const a=P[from],b=P[to];
  if(!a||b?.m)return;
  P[to]={a:{...a.a,...b?.a},done:Math.max(a.done,b?.done||0),best:Math.max(a.best,b?.best||0),fin:a.fin||!!b?.fin,m:1};
  save('p_'+to,P[to]);
}
async function loadDir(){
  let files;
  try{files=await listDir();if(!files.length)throw 0}catch{note='Nepodařilo se zjistit, jaké kvízy jsou ve složce dml/.';return}
  const bad=[];
  await Promise.all(files.map(async f=>{
    try{
      const base=f.replace(/\.json$/,''),plain=base.replace(/_/g,' ');
      const id=add(NAZVY[base]||plain,await get('dml/'+encodeURIComponent(f)),false),old=hash(plain);
      if(old!==id){migrate(old,id);delete Q[old]}
    }catch{bad.push(f)}
  }));
  if(bad.length)note='Nepodařilo se načíst: '+bad.join(', ');
}

"""

html = open('index.html', encoding='utf-8').read()

def swap(pattern, new, flags=re.M):
    global html
    html, n = re.subn(pattern, lambda m: new(m), html, flags=flags)
    if n != 1:
        sys.exit(f'Nic se nezměnilo: místo {pattern!r} nalezeno {n}×.')

swap(r'<!-- =+ SEM VKLÁDEJTE KVÍZY =+ -->.*?<!-- =+ KONEC KVÍZŮ =+ -->\n*', lambda m: '', re.S)
swap(r'fixed:!keep\};', lambda m: m[0] + '\n  return id;')
swap(r"textContent:'v kódu'", lambda m: "textContent:'ze složky'")
swap(r"^[ \t]*for\(const b of document\.querySelectorAll\('script\.kviz'\)\).*$", lambda m: '    await loadDir();')
swap(r'^\(async\(\)=>\{', lambda m: JS + m[0])

shutil.copy('index.html', 'index.html.bak')
open('index.html', 'w', encoding='utf-8').write(html)
print('Hotovo. Původní verze je v index.html.bak.')
