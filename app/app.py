import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "v2"
FAIL = os.environ.get("FAIL", "false") == "true"

PAGE = """<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Demo canary</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0f172a;color:#f8fafc;font-family:-apple-system,Segoe UI,Arial,sans-serif}
main{width:min(720px,92vw);text-align:center}
#card{border-radius:24px;padding:40px;background:#334155;transition:background .3s}
#now{font-size:120px;font-weight:700;line-height:1}
#dots{display:grid;grid-template-columns:repeat(20,1fr);gap:6px;margin:28px 0}
#dots i{aspect-ratio:1;border-radius:6px;background:#1e293b;opacity:.55}
#dots i.new{opacity:1;outline:3px solid #fff;transform:scale(1.25)}
#count{font-size:28px;color:#f8fafc}
#stats{display:flex;gap:16px;justify-content:center;flex-wrap:wrap;font-size:24px}
#stats span{padding:10px 18px;border-radius:999px}
p{color:#94a3b8}
</style></head><body><main>
<p>GitOps canary trên Viettel Cloud VKE</p>
<div id="card"><div>Request mới nhất do phiên bản</div><div id="now">...</div></div>
<div id="dots"></div>
<div id="stats"></div>
<p id="count">Đang gửi request...</p>
<p>Ô viền trắng là request mới nhất. Mỗi giây một request.</p>
</main><script>
const COLORS=["#16a34a","#7c3aed","#2563eb","#ea580c","#0891b2","#db2777"];
const color=v=>v==="lỗi"?"#dc2626":COLORS[(parseInt(v.slice(1))||0)%COLORS.length];
let total=0;
const seen=[],dots=document.getElementById("dots");
for(let i=0;i<60;i++)dots.appendChild(document.createElement("i"));
async function tick(){
  let v="lỗi";
  try{
    const r=await fetch("/version",{cache:"no-store",headers:{Accept:"text/plain"}});
    const t=await r.text();
    if(r.ok&&t.startsWith("version="))v=t.slice(8).trim();
  }catch(e){}
  seen.push(v); if(seen.length>60)seen.shift();
  document.getElementById("now").textContent=v;
  document.getElementById("card").style.background=color(v);
  const cur=total%60; total++;
  [...dots.children].forEach((d,i)=>d.classList.toggle("new",i===cur));
  dots.children[cur].style.background=color(v);
  document.getElementById("count").textContent="Đã gửi "+total+" request";
  const n={}; seen.forEach(x=>n[x]=(n[x]||0)+1);
  const s=document.getElementById("stats"); s.textContent="";
  Object.keys(n).sort().forEach(k=>{
    const e=document.createElement("span");
    e.style.background=color(k);
    e.textContent=k+": "+Math.round(n[k]*100/seen.length)+"%";
    s.appendChild(e);
  });
  setTimeout(tick,1000);
}
tick();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        kind = "text/plain"
        if self.path == "/healthz":
            code, body = 200, "ok"
        elif FAIL:
            code, body = 500, "loi co y"
        elif self.path == "/" and "text/html" in self.headers.get("Accept", ""):
            code, body, kind = 200, PAGE, "text/html"
        else:
            code, body = 200, "version=" + VERSION
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("", 8080), H).serve_forever()
