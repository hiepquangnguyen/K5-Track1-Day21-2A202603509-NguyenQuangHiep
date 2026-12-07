"""Công cụ đối soát ground truth từng ca, tự ghi vào 2-dataset-review.md và 2-dataset.csv.

Chạy:  py scripts/doi_soat.py   rồi mở http://127.0.0.1:8765 (tự mở trình duyệt).
Chỉ dùng thư viện chuẩn. Tiến độ lưu ở ngay-21/doi-soat.json (soát dở có thể tắt, chạy lại tiếp).
"""
import csv
import json
import re
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from _chung import DATASET, GOC, TRUONG, doc_csv

REVIEW = GOC / "ngay-21" / "2-dataset-review.md"
STATE = GOC / "ngay-21" / "doi-soat.json"
PORT = 8765
BAT_DAU, KET_THUC = "<!-- doi-soat:start -->", "<!-- doi-soat:end -->"


def doc_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {}


def ghi_state(state):
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


LUON_NGOAC = {"input", "rationale"}  # giữ kiểu ghi gốc: hai cột văn bản luôn có ngoặc kép


def _o(cot, v):
    v = v or ""
    if cot in LUON_NGOAC or any(ch in v for ch in ',"\n'):
        return '"' + v.replace('"', '""') + '"'
    return v


def ghi_csv(cot, dong):
    with open(DATASET, "w", encoding="utf-8", newline="") as f:
        f.write(",".join(cot) + "\n")
        for r in dong:
            f.write(",".join(_o(c, r.get(c, "")) for c in cot) + "\n")


def mo_ta(vals, chi_truong=None):
    keys = chi_truong or TRUONG
    return "; ".join(f"{k}={vals.get(k, '') or '∅'}" for k in keys)


def cap_nhat_review(state, tong):
    text = REVIEW.read_text(encoding="utf-8")
    sua = [(i, s) for i, s in state.items() if s["decision"] == "sua"]
    khop = [i for i, s in state.items() if s["decision"] == "khop"]
    giu = [i for i, s in state.items() if s["decision"] == "giu"]
    dong = [
        BAT_DAU,
        f"Đã tự giải trước khi xem đáp án: **{len(state)}/{tong} ca**. "
        f"Khớp ngay: {len(khop)}. Tôi giải khác nhưng giữ đáp án AI (tôi sai): {len(giu)}"
        + (f" ({', '.join(sorted(giu))})" if giu else "")
        + f". Sửa ground truth: {len(sua)}.",
        "",
        "| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |",
        "|---|---|---|---|",
    ]
    for i, s in sorted(sua):
        doi = [k for k in TRUONG if s["ai"].get(k, "") != s["final"].get(k, "")]
        dong.append(f"| {i} | {mo_ta(s['ai'], doi)} | {mo_ta(s['final'], doi)} | {s['reason'] or ''} |")
    if not sua:
        dong.append("| (chưa có ca nào phải sửa) | | | |")
    if giu:
        dong += ["", "Ca tôi giải khác nhưng giữ đáp án AI:", ""]
        for i in sorted(giu):
            s = state[i]
            doi = [k for k in TRUONG if s["my"].get(k, "") != s["ai"].get(k, "")]
            dong.append(f"- **{i}**: tôi ghi `{mo_ta(s['my'], doi)}`, đáp án `{mo_ta(s['ai'], doi)}`. {s['reason'] or ''}")
    dong.append(KET_THUC)
    truoc, con_lai = text.split(BAT_DAU, 1)
    sau = con_lai.split(KET_THUC, 1)[1]

    # Điền cột thứ 4 "Tôi chốt" cho các ca NEEDS_REVIEW (bảng nằm ngoài khối tự ghi).
    for i, s in state.items():
        if s["decision"] == "sua":
            doi = [k for k in TRUONG if s["ai"].get(k, "") != s["final"].get(k, "")]
            chot = f"Sửa: {mo_ta(s['final'], doi)}. {s['reason'] or ''}"
        else:
            chot = f"Giữ đề xuất AI. {s['reason'] or ''}"
        sau = re.sub(rf"^(\| {re.escape(i)} \|(?:[^|\n]*\|){{2}})[^|\n]*\|[ \t]*$",
                     lambda m: f"{m.group(1)} {chot.strip()} |", sau, flags=re.M)
    REVIEW.write_text(truoc + "\n".join(dong) + sau, encoding="utf-8")


def chuan_ngay(v):
    """Nhận dd/mm/yyyy, d/m/yy, dd-mm-yyyy... (kiểu Việt Nam) → YYYY-MM-DD như đặc tả. Giá trị khác giữ nguyên."""
    m = re.fullmatch(r"(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2}|\d{4})", (v or "").strip())
    if not m:
        return (v or "").strip()
    d, mo, y = m.groups()
    y = "20" + y if len(y) == 2 else y
    return f"{y}-{int(mo):02d}-{int(d):02d}"


def luu(payload):
    for nhom in ("my", "final"):
        if nhom in payload and "date" in payload[nhom]:
            payload[nhom]["date"] = chuan_ngay(payload[nhom]["date"])
    cot, dong = doc_csv(DATASET)
    row = next((r for r in dong if r["id"] == payload["id"]), None)
    if row is None:
        raise ValueError(f"Không có ca {payload['id']}")
    state = doc_state()
    cu = state.get(payload["id"], {})
    ai = cu.get("ai") or {k: row.get(k, "") for k in TRUONG}
    my = {k: (payload["my"].get(k) or "").strip() for k in TRUONG}
    decision = payload["decision"]
    final = {k: (payload.get("final", {}).get(k) or "").strip() for k in TRUONG} if decision == "sua" else dict(ai)
    state[payload["id"]] = {"my": my, "ai": ai, "decision": decision, "final": final,
                            "reason": (payload.get("reason") or "").strip()}
    if any(row.get(k, "") != final[k] for k in TRUONG):
        row.update(final)
        ghi_csv(cot, dong)
    ghi_state(state)
    cap_nhat_review(state, len(dong))
    return state


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, HTML, "text/html; charset=utf-8")
        elif self.path == "/api/data":
            _, dong = doc_csv(DATASET)
            self._send(200, json.dumps({"cases": dong, "state": doc_state()}, ensure_ascii=False))
        else:
            self._send(404, "{}")

    def do_POST(self):
        if self.path != "/api/save":
            return self._send(404, "{}")
        try:
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
            state = luu(payload)
            self._send(200, json.dumps({"ok": True, "state": state}, ensure_ascii=False))
        except PermissionError:
            self._send(500, json.dumps({"ok": False, "error": "Không ghi được file: hãy đóng 2-dataset.csv / review trong Excel rồi lưu lại."}, ensure_ascii=False))
        except Exception as e:  # noqa: BLE001
            self._send(500, json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False))


HTML = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đối soát dataset</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--fg:#1a2233;--mut:#667085;--line:#d9dee7;--ok:#2f8f5b;--bad:#c2410c;--acc:#2e548a}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--fg)}
.wrap{display:grid;grid-template-columns:200px 1fr 300px;gap:16px;padding:16px;max-width:1300px;margin:auto}
@media(max-width:900px){.wrap{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}
h1{font-size:18px;margin:0 0 8px}h2{font-size:15px;margin:0 0 8px}
#list button{display:flex;justify-content:space-between;width:100%;border:0;background:none;padding:5px 8px;border-radius:6px;cursor:pointer;font:inherit;text-align:left}
#list button.cur{background:#e4ebf5}#list .tag{font-size:12px;color:var(--mut)}
.done-khop{color:var(--ok)}.done-giu{color:var(--acc)}.done-sua{color:var(--bad)}
.input{font-size:18px;padding:12px;background:#f1f4f9;border-radius:8px;margin:8px 0 14px}
.grid{display:grid;grid-template-columns:110px 1fr 1fr;gap:6px 10px;align-items:center}
.grid .h{font-weight:600;color:var(--mut);font-size:13px}
input,select,textarea{font:inherit;padding:5px 7px;border:1px solid var(--line);border-radius:6px;width:100%;background:#fff;color:var(--fg)}
.ai{padding:5px 7px;border-radius:6px;background:#f1f4f9;min-height:32px}
.diff{background:#fde8dd;color:var(--bad);font-weight:600}.same{background:#e3f3e9}
button.main{background:var(--acc);color:#fff;border:0;padding:8px 14px;border-radius:7px;cursor:pointer;font:inherit;margin-top:12px}
button.main:disabled{opacity:.4;cursor:default}
.hide{display:none}.mut{color:var(--mut);font-size:13px}.rat{margin-top:10px;font-size:13px;color:var(--mut)}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid var(--line);padding:3px 6px;text-align:left}
label.opt{display:block;margin:6px 0;cursor:pointer}label.opt input{width:auto;margin-right:6px}
#msg{margin-top:8px;font-weight:600}
</style></head><body>
<div class="wrap">
 <div class="card"><h1>Ca <span id="prog"></span></h1><div id="list"></div></div>
 <div class="card">
  <div class="mut"><b id="cid"></b> · nhóm <span id="ccat"></span></div>
  <div class="input" id="cinput"></div>
  <p class="mut"><b>1.</b> Tự điền đáp án của bạn (chưa xem đáp án AI). <b>2.</b> Bấm “So với đáp án”. <b>3.</b> Chốt và lưu.</p>
  <div class="grid" id="grid"></div>
  <button class="main" id="reveal">So với đáp án</button>
  <div id="decide" class="hide">
   <div class="rat" id="crat"></div>
   <h2 style="margin-top:14px" id="dhead"></h2>
   <div id="opts"></div>
   <textarea id="reason" rows="2" placeholder="Lý do theo đặc tả (bắt buộc khi sửa)"></textarea>
   <button class="main" id="save">Lưu & sang ca tiếp</button>
   <div id="msg"></div>
  </div>
 </div>
 <div class="card"><h2>Tra cứu</h2>
  <p class="mut">Hôm nay: <b>thứ Hai 07/12/2026</b>. T3 08 · T4 09 · T5 10 · T6 11 · T7 12 · CN 13 · T2 tuần sau 14.</p>
  <table><tr><th>Tuyến</th><th>Giờ</th></tr>
  <tr><td>Hà Nội → Đà Nẵng</td><td>19:30, 21:00</td></tr><tr><td>Đà Nẵng → Hà Nội</td><td>18:00, 20:30</td></tr>
  <tr><td>Hà Nội → Sa Pa</td><td>06:00, 22:00</td></tr><tr><td>Sa Pa → Hà Nội</td><td>13:00, 22:00</td></tr></table>
  <ul class="mut" style="padding-left:18px">
   <li>Mơ hồ → để trống, không đoán.</li><li>time chỉ khi khớp đúng chuyến của tuyến đó.</li>
   <li>G1: “chuyến sáng” khớp 1 chuyến vẫn để trống time.</li><li>G3: 2 người lớn 1 bé → seats 3.</li>
   <li>missing chỉ khi dat_ve, thứ tự from;to;date;time;seats.</li><li>Nơi không phục vụ → trống trường đó.</li></ul>
 </div>
</div>
<script>
const F=["intent","from","to","date","time","seats","seat_type","missing"];
const OPT={intent:["","dat_ve","hoi_lich","doi_huy","ngoai_pham_vi"],from:["","Hà Nội","Đà Nẵng","Sa Pa"],to:["","Hà Nội","Đà Nẵng","Sa Pa"],seat_type:["","duoi","tren"]};
const PH={date:"dd/mm/yyyy",time:"HH:MM",seats:"số",missing:"vd date;time"};
function ngay(v){const m=(v||"").trim().match(/^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{2}|\d{4})$/);if(!m)return (v||"").trim();
 const y=m[3].length===2?"20"+m[3]:m[3];return `${y}-${m[2].padStart(2,"0")}-${m[1].padStart(2,"0")}`}
function hienNgay(v){const m=(v||"").match(/^(\d{4})-(\d{2})-(\d{2})$/);return m?`${m[3]}/${m[2]}/${m[1]}`:v}
let cases=[],state={},cur=0,revealed=false;
const $=id=>document.getElementById(id);
function field(k,pre,val){if(OPT[k])return `<select id="${pre}${k}">${OPT[k].map(o=>`<option ${o===val?"selected":""}>${o}</option>`).join("")}</select>`;
 return `<input id="${pre}${k}" value="${val||""}" placeholder="${PH[k]||""}">`}
function norm(v){return (v||"").replace(/\s+/g,"").trim()}
function mine(){const o={};F.forEach(k=>o[k]=$("m_"+k).value.trim());o.date=ngay(o.date);return o}
function renderList(){$("list").innerHTML=cases.map((c,i)=>{const s=state[c.id];const t=s?{khop:"✓ khớp",giu:"● giữ AI",sua:"✎ sửa"}[s.decision]:"";
 return `<button class="${i===cur?"cur":""}" onclick="go(${i})"><span>${c.id}</span><span class="tag done-${s?s.decision:""}">${t}</span></button>`}).join("");
 $("prog").textContent=`${Object.keys(state).length}/${cases.length}`}
function go(i){cur=i;revealed=false;const c=cases[i],s=state[c.id];
 $("cid").textContent=c.id;$("ccat").textContent=c.category;$("cinput").textContent=c.input;
 $("grid").innerHTML=`<div class="h">Trường</div><div class="h">Đáp án của bạn</div><div class="h">Đáp án AI</div>`+
  F.map(k=>`<div>${k}</div><div>${field(k,"m_",s?(k==="date"?hienNgay(s.my[k]):s.my[k]):"")}</div><div class="ai" id="a_${k}">?</div>`).join("");
 $("decide").classList.add("hide");$("reveal").disabled=false;$("msg").textContent="";$("reason").value=s?s.reason:"";
 renderList();if(s)reveal()}
function reveal(){revealed=true;const c=cases[cur],s=state[c.id],ai=s?s.ai:c,m=mine();let nd=0;
 F.forEach(k=>{const e=$("a_"+k);e.textContent=(k==="date"&&ai[k])?`${hienNgay(ai[k])}  (${ai[k]})`:(ai[k]||"∅");const d=norm(ai[k])!==norm(m[k]);if(d)nd++;e.className="ai "+(d?"diff":"same")});
 $("crat").textContent="Giải thích của AI: "+(c.rationale||"(không có)");$("reveal").disabled=true;$("decide").classList.remove("hide");
 if(nd===0){$("dhead").textContent="✓ Khớp hoàn toàn với đáp án AI";$("opts").innerHTML=`<input type="hidden" name="d" value="khop">`;$("reason").placeholder="Ghi chú (không bắt buộc)"}
 else{$("dhead").textContent=`Lệch ${nd} trường. Ai đúng theo đặc tả?`;const sel=s?s.decision:"";
  $("opts").innerHTML=`<label class="opt"><input type="radio" name="d" value="giu" ${sel==="giu"?"checked":""}>Đáp án AI đúng, tôi giải sai → giữ nguyên</label>
  <label class="opt"><input type="radio" name="d" value="sua" ${sel==="sua"?"checked":""}>Đáp án AI sai → sửa ground truth thành đáp án của tôi (cột giữa)</label>`;
  $("reason").placeholder="Lý do theo đặc tả (bắt buộc khi sửa)"}}
async function save(){const el=document.querySelector('[name=d]:checked')||document.querySelector('input[type=hidden][name=d]');
 if(!el){$("msg").textContent="Chọn một phương án";return}const d=el.value,r=$("reason").value.trim();
 if(d==="sua"&&!r){$("msg").textContent="Ghi lý do khi sửa ground truth";return}
 const c=cases[cur],m=mine();
 const res=await fetch("/api/save",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:c.id,my:m,decision:d,final:m,reason:r})});
 const j=await res.json();if(!j.ok){$("msg").textContent=j.error;return}
 state=j.state;if(d==="sua")F.forEach(k=>c[k]=m[k]);
 const next=cases.findIndex((x,i)=>i>cur&&!state[x.id]);go(next>=0?next:Math.min(cur+1,cases.length-1))}
$("reveal").onclick=reveal;$("save").onclick=save;
fetch("/api/data").then(r=>r.json()).then(j=>{cases=j.cases;state=j.state;const f=cases.findIndex(c=>!state[c.id]);go(f>=0?f:0)});
</script></body></html>"""


if __name__ == "__main__":
    so = [a for a in sys.argv[1:] if a.isdigit()]
    port = int(so[0]) if so else PORT
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"Đối soát đang chạy tại {url}  (Ctrl+C để tắt)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
