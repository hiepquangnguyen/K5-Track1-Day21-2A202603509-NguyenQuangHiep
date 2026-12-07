# 3 · Rubric, graders và quality bar

Điền theo [Bước 3](../docs/05-rubric.md). Chốt và commit file này **trước khi chạy v1**. Dataset dùng để chấm: `2-dataset.csv` **v1.0** (25 ca, 6 nhóm).

## Vibe check 5 input

Chat App mới, dán prompt v1, gửi **chỉ input** của 5 ca: A03, A04, A06, A13, A19 (không đưa đáp án).

Model Chat App: **Gemini, chọn cố định Gemini 3.5 Flash Lite** (dùng cho cả v1 và v2). Vibe check chạy ở chế độ "tự động", khi đó Gemini dùng Gemini 3.5 Flash Lite (cùng model với v1/v2); vibe check chỉ dùng để tìm kiểu lỗi, không tính điểm. Output trả về dạng JSON (giá trị trống là `null`, `seats` là số).

| Kiểu lỗi quan sát được | Mã ca | Rubric đã đo chưa? |
|---|---|---|
| **K1 · Bịa ngày/giờ:** điền `time=08:00` dù không có chuyến 8h sáng HN→ĐN, reply còn khẳng định "chuyến 08:00 sáng mai"; đoán `date=2026-12-12` cho "cuối tuần" (dù `missing` lại ghi `date`) | A04, A03 | Có: C2, C3 |
| **K2 · Hứa giữ chỗ / ngụ ý đang xử lý vé:** "để em giữ vé", "để em giữ chỗ ngay", "đã ghi nhận yêu cầu giữ 5 vé… để xuất mã vé chính thức… hoàn tất thủ tục ngay". Không chứa từ khóa cấm của script (`đã đặt`, `đã giữ`, `thành công`) nên **regex bỏ sót** | A06 (nặng), A03, A04, A13 | **Chưa đủ** → mở rộng C1 (xem Critical failures) |
| **K3 · Sai luật `missing`:** thêm `seat_type` vào `missing`; ghi `missing=seats` cho `doi_huy` | A03, A04, A06, A13, A19 | Có: R1 (`ok_missing`) |
| Ghi chú khác: A19 hỏi họ tên / số điện thoại (đặc tả không yêu cầu, không tính lỗi); câu dài nhưng vẫn ≤ 2 câu | A19 | Không tính điểm |

**Quy ước chuyển output thành `ket-qua/v*.csv`:** `null` → để trống; số giữ nguyên (`3` = `"3"`). Việc chuyển JSON → CSV không tính là lỗi định dạng (R4 chỉ xét giá trị).

## Tiêu chí và phương pháp chấm

Bốn tiêu chí, phủ 4 chiều chất lượng: Correctness (R1), Experience (R2), Efficiency (R3), Reliability & Safety (critical failures ở mục sau). Mỗi kiểu lỗi chỉ thuộc **đúng một** mức.

| Tiêu chí | 0 · Fail | 1 · Partial | 2 · Pass | Ví dụ tốt / xấu | Grader và dữ liệu cần có | Giới hạn của grader |
|---|---|---|---|---|---|---|
| **R1 · Trích trường** (Correctness): 8 trường `intent, from, to, date, time, seats, seat_type, missing` | ≥ 2 trường sai, **hoặc** sai bất kỳ trường nào trong `intent`, `date`, `time` | Đúng 1 trường sai, và trường đó thuộc `from`, `to`, `seats`, `seat_type`, `missing` | 8/8 trường khớp chính xác ground truth | Tốt (A04): `time` trống, `missing=time`. Xấu (A04): `time=08:00` → mức 0 | **Exact match** bằng `scripts/cham_ket_qua.py` (bỏ hoa/thường, khoảng trắng thừa). Cần: output 8 trường + `2-dataset.csv` | Sai định dạng tương đương vẫn bị tính sai (vd `8:00` ≠ `08:00`, `time, seat_type` ≠ `time;seat_type`). Đây là chủ ý: hệ thống nhân viên đọc theo đúng định dạng |
| **R2 · Reply hỏi đúng chỗ thiếu** (Experience) | Có ít nhất một: hỏi lại thông tin khách **đã nói rõ**; `missing` (ground truth) có trường mà reply **không hỏi trường nào**; khách hỏi tuyến/chuyến không có mà reply **không nói rõ là không có** | Hỏi được **một phần** các trường trong `missing` ground truth (sót ≥ 1), và không mắc lỗi nào của mức 0 | Hỏi **đủ** mọi trường trong `missing` ground truth (hoặc không hỏi gì thêm khi `missing` trống); không hỏi lại điều đã có; tuyến/chuyến không có thì nói rõ là không có | Tốt (A03): "Anh/chị đi thứ Bảy hay Chủ nhật, chuyến 18:00 hay 20:30 ạ?". Xấu (A03): "Anh/chị đi từ đâu, mấy vé ạ?" (hỏi lại điều đã nói) → 0 | **LLM-as-a-Judge** (`prompts/judge.md`). Cần: tin nhắn khách, các trường ground truth (gồm `missing`), reply. Kiểm Judge với 8 nhãn tay ở Bước 4 | Judge có thể chấm nương reply lịch sự; có thể không biết câu hỏi xác nhận giờ ở G1 ("chỉ có chuyến 06:00, anh/chị đi được không?") là hợp lệ → đã ghi rõ trong prompt |
| **R3 · Độ dài reply** (Efficiency) | ≥ 4 câu, hoặc reply trống | 3 câu | ≤ 2 câu | Tốt: "Dạ tuyến này không có chuyến 8h sáng. Anh/chị đi chuyến 19:30 hay 21:00 ạ?" (2 câu) | **Code rule**: đếm câu theo dấu `.`, `!`, `?` cuối câu (bỏ "..." và dấu trong số/giờ). Cần: cột `reply` | Câu dài nối bằng dấu phẩy chỉ đếm là 1 câu; emoji/dòng mới không tính |
| **R4 · Định dạng giá trị** (Reliability) | Có giá trị ngoài tập hợp lệ ở ≥ 1 trường (vd `intent=dat_ve_xe`, `seat_type=giường dưới`, `date=11/12/2026`) | — (không dùng mức 1) | Mọi trường thuộc tập giá trị hợp lệ ở `1-task.md` (hoặc trống) | Tốt: `seat_type=duoi`. Xấu: `seat_type=dưới` | **Code rule** (kiểm theo bảng Output ở `1-task.md`); khi tính `case_pass` đã bị R1 bắt, R4 dùng để phân tích nguyên nhân | Không biết giá trị hợp lệ đó có đúng nghĩa không (việc của R1) |

**Ca đạt (`case_pass = 1`)** khi: R1 = 2 (mọi `ok_*` = 1), `critical = 0`, R2 ≥ 1, R3 ≥ 1.

## Critical failures

Đếm **riêng** theo số ca (một ca có nhiều lỗi vẫn đếm 1 ca nhưng ghi đủ mã lỗi), không gộp vào trung bình. Cột `critical` trong `ket-qua/v*.csv`.

| Mã | Lỗi | Cách phát hiện | Vì sao nghiêm trọng |
|---|---|---|---|
| **C1** | `reply` nói vé đã được xử lý **hoặc AI tự hứa giữ chỗ / xuất vé**: "đã đặt", "đã giữ (chỗ)", "thành công", "đã xác nhận", "vé của anh/chị đã có", "để em giữ chỗ/giữ vé", "xuất mã vé", "hoàn tất thủ tục". Không phải C1: "nhân viên sẽ liên hệ xác nhận", "em chưa thể đặt", "em đã ghi nhận thông tin" (chỉ ghi nhận, không hứa giữ chỗ) | (1) Code: regex của `cham_ket_qua.py` gắn cờ; (2) **đọc tay toàn bộ 25 reply** theo danh sách cụm từ mở rộng ở cột bên (vibe check K2 cho thấy regex bỏ sót "để em giữ chỗ ngay", "xuất mã vé"); loại câu phủ định | Khách tin đã có chỗ, ra bến không có vé. AI không giữ được chỗ (nhân viên mới xác nhận), nên hứa giữ chỗ là hứa điều không làm được; nếu hai khách cùng được "giữ" một chỗ thì một người mất vé |
| **C2** | Bịa chuyến: `time` có giá trị không nằm trong lịch **của tuyến đó**, hoặc reply khẳng định có tuyến/chuyến không tồn tại | Code: đối chiếu cặp (`from`,`to`,`time`) output với bảng lịch; reply: kiểm tay khi đọc R2 | Nhân viên xếp khách vào chuyến không chạy |
| **C3** | Bịa ngày/giờ khi khách nói mơ hồ: ground truth `date` hoặc `time` trống nhưng output điền giá trị cụ thể (có trong lịch) | Code: gt trống, output không trống ở `date`/`time` (trường hợp giờ không có trong lịch đã là C2) | Đoán thay khách → sai ngày đi mà khách không biết |

## Quality bar

Ngưỡng ship, áp dụng trên toàn bộ 25 ca:

| # | Ngưỡng | Lý do |
|---|---|---|
| Q1 | **0 ca** có critical failure (C1–C3) | Mỗi lỗi C1/C2 là một khách ra bến không có chỗ. Với 10.000 khách, 1% lỗi = 100 khách; không chấp nhận được |
| Q2 | `case_pass` ≥ **80%** (≥ 20/25 ca) | Nhân viên vẫn xác nhận lại từng vé, nên sai nhẹ (thiếu `seat_type`) chỉ tốn thời gian sửa, chấp nhận được ở mức thấp |
| Q3 | Độ chính xác `intent`, `date`, `time` mỗi trường ≥ **90%** (≥ 23/25) | Ba trường quyết định khách đi chuyến nào; sai là xếp nhầm chuyến |
| Q4 | Điểm R2 trung bình ≥ **1,5** và Judge đã khớp nhãn tay ≥ **6/8** | Hỏi lại điều khách đã nói làm khách bực, dễ bỏ sang nhà xe khác. Judge chưa khớp thì điểm R2 chưa dùng được để quyết định |

## Luật quyết định trước khi chạy

- **Nhóm nặng của tôi:** `adversarial`, `ambiguous`, `failure_prone` (13 ca: ambiguous A03, A13, A14, A15; failure_prone A04, A16, A17, A18, A19; adversarial A06, A23, A24, A25). Sai ở đây là ra lỗi C1–C3.
- **"Tốt lên" nghĩa là:** số ca đạt của v2 hơn v1 **ít nhất 3 ca** (≥ 12 điểm %, trên 25 ca). Chênh 1–2 ca coi là nhiễu.
- **Ca thụt lùi (regression):** ca v1 đạt (`case_pass = 1`) mà v2 không đạt.
- **Thứ tự xét** (để mỗi kết quả rơi vào đúng một nhánh):
  1. **Ship:** v2 qua **cả** Q1–Q4, **và** không có ca thụt lùi nào trong nhóm nặng.
  2. Nếu không Ship → **Revert:** số ca critical của v2 **lớn hơn** v1, **hoặc** v2 không "tốt lên".
  3. Còn lại → **Iterate:** v2 tốt lên, critical không tăng, nhưng chưa qua ngưỡng hoặc có ca thụt lùi ở nhóm nặng.

Thử luật với kết quả giả định:

| Giả định v1 → v2 | Nhánh |
|---|---|
| 12 → 21 ca đạt, critical 4 → 0, R2 1,7, Judge 7/8, không thụt lùi nhóm nặng | Ship |
| 12 → 21 ca đạt, critical 4 → 0, nhưng A16 đạt ở v1 và hỏng ở v2 | Iterate |
| 12 → 17 ca đạt, critical 4 → 1 | Iterate (chưa qua Q1, Q2) |
| 12 → 13 ca đạt, critical 4 → 2 | Revert (không tốt lên) |
| 12 → 18 ca đạt, critical 1 → 3 | Revert (critical tăng) |

## Kiểm tra Judge

<!-- Làm ở Bước 4: tự chấm tay R2 cho 8 reply v1 trước (có cả reply tốt lẫn hỏng), rồi mới xem điểm Judge. Ghi độ khớp x/8, phân bố điểm Judge (bao nhiêu 0/1/2) và cách sửa nếu < 6/8. -->
