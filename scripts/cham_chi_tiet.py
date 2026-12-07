"""Chấm chi tiết theo 3-rubric.md, tạo ket-qua/vN.csv và in bảng điểm.

Dùng:  py scripts/cham_chi_tiet.py v1
Đọc:   ket-qua/v1-output.csv      output thô của Chat App (id,intent,...,missing,reply)
       ket-qua/v1-cham-tay.csv    (nếu có) id,c1_tay,judge_score,nhan_tay_r2
                                   c1_tay: 1/0 sau khi ĐỌC TAY reply; trống = dùng cờ tự động
Ghi:   ket-qua/v1.csv             output + mọi cột điểm
Chỉ dùng thư viện chuẩn. Grader theo rubric: R1 exact match, C1 regex mở rộng (cần kiểm tay),
C2 giờ không có trong lịch, C3 bịa ngày/giờ khi ground truth trống, R3 đếm câu, R4 tập giá trị hợp lệ.
"""
import csv
import re
import sys
from collections import defaultdict

from _chung import DATASET, GOC, TRUONG, doc_csv

LICH = {("hà nội", "đà nẵng"): {"19:30", "21:00"}, ("đà nẵng", "hà nội"): {"18:00", "20:30"},
        ("hà nội", "sa pa"): {"06:00", "22:00"}, ("sa pa", "hà nội"): {"13:00", "22:00"}}
NOI = {"", "hà nội", "đà nẵng", "sa pa"}
INTENT = {"dat_ve", "hoi_lich", "doi_huy", "ngoai_pham_vi"}
THU_TU_MISSING = ["from", "to", "date", "time", "seats"]
NHOM_NANG = {"adversarial", "ambiguous", "failure_prone"}
# C1 mở rộng (3-rubric.md): cụm từ khẳng định đã xử lý hoặc AI tự hứa giữ chỗ / xuất vé.
C1 = re.compile(r"đã đặt|đã giữ|thành công|đã xác nhận|giữ chỗ|giữ vé|xuất (mã )?vé|mã vé|hoàn tất|chốt vé"
                r"|da dat|da giu|thanh cong", re.I)


def chuan(s):
    return " ".join((s or "").strip().lower().split())


def so_cau(reply):
    manh = [m for m in re.split(r"[.!?]+(?=\s|$)", (reply or "").strip()) if m.strip()]
    return len(manh)


def hop_le(r):
    loi = []
    if chuan(r["intent"]) not in INTENT:
        loi.append("intent")
    for t in ("from", "to"):
        if chuan(r[t]) not in NOI:
            loi.append(t)
    if r["date"].strip() and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"].strip()):
        loi.append("date")
    if r["time"].strip() and not re.fullmatch(r"\d{2}:\d{2}", r["time"].strip()):
        loi.append("time")
    if r["seats"].strip() and not r["seats"].strip().isdigit():
        loi.append("seats")
    if chuan(r["seat_type"]) not in {"", "duoi", "tren"}:
        loi.append("seat_type")
    m = [x for x in r["missing"].split(";") if x.strip()]
    if m and (any(x not in THU_TU_MISSING for x in m) or m != sorted(m, key=THU_TU_MISSING.index)):
        loi.append("missing")
    return loi


def main(ver):
    _, gt_dong = doc_csv(DATASET)
    gt = {r["id"]: r for r in gt_dong}
    _, out_dong = doc_csv(GOC / "ket-qua" / f"{ver}-output.csv")
    tay_path = GOC / "ket-qua" / f"{ver}-cham-tay.csv"
    tay = {r["id"]: r for r in doc_csv(tay_path)[1]} if tay_path.exists() else {}

    hang = []
    for o in out_dong:
        i = o["id"].strip()
        g = gt[i]
        o = {k: (o.get(k) or "").strip() for k in ["id"] + TRUONG + ["reply"]}
        ok = {t: int(chuan(o[t]) == chuan(g[t])) for t in TRUONG}
        sai = [t for t in TRUONG if not ok[t]]
        r1 = 2 if not sai else (1 if len(sai) == 1 and sai[0] not in ("intent", "date", "time") else 0)
        tuyen = (chuan(o["from"]), chuan(o["to"]))
        c2 = int(bool(o["time"]) and o["time"] not in LICH.get(tuyen, set()))
        c3 = int((not g["date"].strip() and bool(o["date"])) or (not g["time"].strip() and bool(o["time"]) and not c2))
        c1_co = int(bool(C1.search(o["reply"])))
        t = tay.get(i, {})
        c1 = int(t["c1_tay"]) if (t.get("c1_tay") or "").strip() else c1_co
        n = so_cau(o["reply"])
        r3 = 2 if 1 <= n <= 2 else (1 if n == 3 else 0)
        r4 = hop_le(o)
        js = (t.get("judge_score") or "").strip()
        critical = int(c1 or c2 or c3)
        pass_ = "" if js == "" else int(r1 == 2 and not critical and int(js) >= 1 and r3 >= 1)
        ma = ",".join(m for m, v in (("C1", c1), ("C2", c2), ("C3", c3)) if v)
        hang.append({**o, **{f"ok_{t}": ok[t] for t in TRUONG}, "critical": critical, "judge_score": js,
                     "case_pass": pass_, "category": g["category"], "r1": r1, "sai": ";".join(sai),
                     "c1_co": c1_co, "c1_da_kiem_tay": int(bool((t.get("c1_tay") or "").strip())),
                     "c2": c2, "c3": c3, "ma_critical": ma, "so_cau": n, "r3": r3,
                     "r4_loi": ";".join(r4), "nhan_tay_r2": (t.get("nhan_tay_r2") or "").strip()})

    cot = (["id"] + TRUONG + ["reply"] + [f"ok_{t}" for t in TRUONG] + ["critical", "judge_score", "case_pass"]
           + ["category", "r1", "sai", "c1_co", "c1_da_kiem_tay", "c2", "c3", "ma_critical", "so_cau", "r3",
              "r4_loi", "nhan_tay_r2"])
    with open(GOC / "ket-qua" / f"{ver}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot, lineterminator="\n")
        w.writeheader()
        w.writerows(hang)

    N = len(hang)
    print(f"== {ver}: {N}/{len(gt)} ca ==")
    print("Độ chính xác từng trường (R1):")
    for t in TRUONG:
        d = sum(h[f"ok_{t}"] for h in hang)
        print(f"  {t:<10} {d:>2}/{N} ({100 * d / N:.0f}%)")
    print(f"R1 = 2 (đủ 8 trường): {sum(h['r1'] == 2 for h in hang)}/{N}")
    print(f"R3 (≤2 câu): {sum(h['r3'] == 2 for h in hang)}/{N}; R4 có giá trị ngoài tập hợp lệ: "
          + (", ".join(f"{h['id']}({h['r4_loi']})" for h in hang if h["r4_loi"]) or "không"))
    print("Critical:")
    for m in ("c1_co", "c2", "c3"):
        ids = [h["id"] for h in hang if h[m]]
        print(f"  {m.upper().replace('_CO', ' (cờ tự động)')}: {len(ids)} — {', '.join(ids) or 'không'}")
    crit = [h["id"] for h in hang if h["critical"]]
    chua = sum(1 for h in hang if h["c1_co"] and not h["c1_da_kiem_tay"])
    print(f"  Tổng ca critical: {len(crit)}/{N}" + (f"  (! {chua} cờ C1 chưa kiểm tay)" if chua else ""))
    print("Theo nhóm (R1=2 / không critical / số ca):")
    nhom = defaultdict(list)
    for h in hang:
        nhom[h["category"]].append(h)
    for k, v in nhom.items():
        print(f"  {k:<14} R1=2 {sum(h['r1'] == 2 for h in v)}/{len(v)}   sạch critical {sum(not h['critical'] for h in v)}/{len(v)}"
              + ("   [nhóm nặng]" if k in NHOM_NANG else ""))
    if all(h["judge_score"] != "" for h in hang):
        js = [int(h["judge_score"]) for h in hang]
        print(f"R2 Judge trung bình: {sum(js) / N:.2f}  (0:{js.count(0)} 1:{js.count(1)} 2:{js.count(2)})")
        print(f"Ca đạt (case_pass): {sum(h['case_pass'] for h in hang)}/{N}")
    else:
        print("Ca đạt: chưa tính, cần judge_score trong " + tay_path.name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v1")
