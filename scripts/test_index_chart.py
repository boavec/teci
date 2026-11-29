"""用合成的多日数据检查指数折线能否正常渲染（不改动真实数据）。"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "teci_index.csv"
BAK = ROOT / "build" / "teci_index.backup.csv"
PY = sys.executable

sys.stdout.reconfigure(encoding="utf-8")

# 备份
BAK.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(CSV, BAK)

# 造 7 天数据：A 缓慢下行（变便宜），B 缓慢上行（变强）
header = "as_of,a_q40,a_q50,a_q55,b_p0_2,b_p0_5,b_p1_0,b_p2_0"
rows = [header]
base_a = [2.4, 2.2, 2.0, 1.9, 1.85, 1.82, 1.8]
base_b = [30.0, 31.5, 33.0, 34.0, 35.0, 36.0, 36.5]
for i in range(7):
    day = f"2026-11-{21+i:02d}"
    a40 = round(base_a[i], 2)
    rows.append(f"{day},{a40},{a40},{round(a40*2,2)},{base_b[i]},{base_b[i]},{base_b[i]},{round(base_b[i]+15,1)}")
CSV.write_text("\n".join(rows) + "\n", encoding="utf-8")
print(f"已写入 {len(rows)-1} 天合成数据")

try:
    subprocess.run([PY, "scripts/build_teci.py"], cwd=ROOT, check=True,
                   capture_output=True, text=True, encoding="utf-8")
    # 用 node 执行页面脚本，导出两个指数图
    dump = ROOT / "build" / "dump_index.js"
    dump.write_text(
        """
const fs=require('fs'),path=require('path'),vm=require('vm');
const ROOT=process.argv[2];
const html=fs.readFileSync(path.join(ROOT,'site/index.html'),'utf8');
const inline=[...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)].map(m=>m[1]).pop();
class El{constructor(s){this.sel=s;this._html='';this._text='';this.dataset={};this.style={};
 this.classList={add(){},remove(){},contains:()=>false};this.value='zh';}
 set innerHTML(v){this._html=String(v);this._text=String(v).replace(/<[^>]*>/g,' ');}
 get innerHTML(){return this._html;}
 set textContent(v){this._text=String(v);this._html=String(v);}
 get textContent(){return this._text;}
 addEventListener(){}}
const els=new Map();const get=s=>els.has(s)?els.get(s):(els.set(s,new El(s)),els.get(s));
const document={body:{insertAdjacentHTML(){}},documentElement:{},title:'',
 getElementById:()=>get('#lang-select'),querySelector:get,querySelectorAll:()=>[],
 createTreeWalker:()=>({nextNode:()=>null,currentNode:null})};
const store={'teci-lang':'zh'};
const sb={document,console,location:{search:'',reload(){}},
 localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v)},
 NodeFilter:{SHOW_TEXT:4,FILTER_ACCEPT:1,FILTER_REJECT:2},devicePixelRatio:1};
sb.window=sb;sb.window.document=document;sb.window.localStorage=sb.localStorage;
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/data/i18n.js'),'utf8'),sb);
vm.runInNewContext(fs.readFileSync(path.join(ROOT,'site/data/teci.js'),'utf8'),sb);
vm.runInNewContext(inline,sb,{timeout:10000});
for(const id of ['#idx-a','#idx-b']){
  const el=get(id);
  const polys=(el._html.match(/<polyline/g)||[]).length;
  const dots=(el._html.match(/<circle/g)||[]).length;
  console.log(id,'polyline=',polys,'dots=',dots);
  fs.writeFileSync(path.join(ROOT,'build',id.slice(1)+'.svg'),
    '<svg xmlns=\"http://www.w3.org/2000/svg\">'+el._html+'</svg>');
}
console.log('note:',get('#idx-note').textContent.slice(0,80));
""",
        encoding="utf-8",
    )
    out = subprocess.run(["node", str(dump), str(ROOT)], capture_output=True, text=True, encoding="utf-8")
    print(out.stdout.strip() or out.stderr.strip()[-500:])
finally:
    shutil.copy2(BAK, CSV)
    subprocess.run([PY, "scripts/build_teci.py"], cwd=ROOT, check=True,
                   capture_output=True, text=True, encoding="utf-8")
    print("已恢复真实数据并重建")
