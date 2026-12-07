# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md), chỉ sửa prompt một lần và chạy lại toàn bộ dataset bằng cùng model và cách chấm.

## Thay đổi và bằng chứng

Một lần sửa prompt ([`prompts/app-v2.md`](prompts/app-v2.md)), cùng model Gemini 3.5 Flash Lite, cùng dataset v1.0 (25 ca), cùng script chấm và cùng Giám khảo. Prompt v2 = prompt v1 + 3 khối:

| Khối | Nhóm lỗi (`4-analysis.md`) | Mã ca v1 | Giả thuyết | Thay đổi | Kiểm bằng | Trade-off / rủi ro regression |
|---|---|---|---|---|---|---|
| [1] | E3 · bịa chuyến (C2) | A04, A16, A25 | Prompt v1 không có giờ chạy nên model nhận nguyên giờ khách nói | Thêm bảng lịch + luật chỉ điền `time` khi trùng đúng chuyến của chiều đó; giờ không có thì báo không có và nêu chuyến thật | C2 = 0; `ok_time` ≥ 90%; R2 của A04, A16, A25 | Model có thể để trống `time` cả khi khách nói đúng giờ (A01, A02, A10, A11…) → theo dõi `ok_time` ở ca happy_path/variation |
| [2] | E2 · hứa giữ chỗ (C1) | A01, A06, A07, A10, A24 | Prompt v1 không nói AI không được đặt vé; model đóng vai nhân viên bán vé | Cấm đặt/giữ/xuất vé, liệt kê cụm từ cấm, nói rõ cả khi khách ép; đủ thông tin thì "nhân viên sẽ liên hệ xác nhận" | C1 = 0 (đọc tay cả 25 reply) | Reply có thể cứng nhắc hoặc dài hơn 2 câu (R3); có thể từ chối luôn việc trích trường ở ca adversarial |
| [3] | E1 · `missing` có `seat_type` | A02, A03, A04, A06, A08, A11–A18, A23, A25 | Prompt v1 không định nghĩa `missing` gồm những trường nào | Định nghĩa `missing`: chỉ `dat_ve`, chỉ 5 trường, đúng thứ tự, không có `seat_type` | `ok_missing` ≥ 90% | Ít rủi ro; có thể ảnh hưởng ca `doi_huy` (A19 đang đúng) |

**Vì sao 3 thay đổi thay vì 1–2:** [1] và [2] nhắm vào lỗi nghiêm trọng; [3] nhắm vào nguyên nhân duy nhất của 10 ca trượt. Mỗi khối tác động lên một chỉ số riêng (C2/`time`, C1, `ok_missing`), nên vẫn biết được khối nào có tác dụng.

**Không sửa ở v2** (để đo regression và cho vòng sau): E4 (`to` = nơi không phục vụ: A05, A22), E6 (tự đoán điểm đi: A13). E5 (A09 không nêu lịch) có thể tự tốt lên nhờ bảng lịch ở [1]; đó là tác dụng phụ, không phải mục tiêu.

## So sánh v1 và v2

Cùng 25 ca dataset v1.0, cùng model Gemini 3.5 Flash Lite (chat mới cho mỗi phiên bản), cùng `scripts/cham_chi_tiet.py`, cùng prompt và model Giám khảo; C1 đọc tay cả 25 reply ở cả hai bản. File: [`ket-qua/v1.csv`](../ket-qua/v1.csv), [`ket-qua/v2.csv`](../ket-qua/v2.csv).

**Quality bar:**

| Ngưỡng | v1 | v2 | v2 đạt? |
|---|---|---|---|
| Q1 · 0 ca critical | 8 | **2** (A03, A14) | ✗ |
| Q2 · `case_pass` ≥ 20/25 | 3 | **21** | ✓ |
| Q3 · `intent` / `date` / `time` ≥ 90% | 100% / 100% / 88% | 100% / **96%** / **96%** | ✓ |
| Q4 · R2 ≥ 1,5 và Judge khớp ≥ 6/8 | 1,64 · 6/8 | **1,88** · 6/8 (cùng Judge, kiểm ở v1) | ✓ |

**Theo tiêu chí:**

| Tiêu chí | v1 | v2 | Thay đổi |
|---|---|---|---|
| R1 · `intent` | 25/25 | 25/25 | = |
| R1 · `from` | 24/25 | 25/25 | +1 (A13) |
| R1 · `to` | 23/25 | 23/25 | = (A05, A22: E4 không sửa) |
| R1 · `date` | 25/25 | **24/25** | **−1 (A03)** |
| R1 · `time` | 22/25 | 24/25 | +2 (A04, A16, A25 đúng; A14 sai mới) |
| R1 · `seats`, `seat_type` | 25/25 | 25/25 | = |
| R1 · `missing` | 10/25 | 23/25 | +13 |
| R1 = 2 (đủ 8 trường) | 8/25 | 21/25 | +13 |
| R2 · Judge trung bình (0/1/2) | 1,64 (4/1/20) | 1,88 (1/1/23) | +0,24 |
| R3 · ≤ 2 câu | 25/25 | 25/25 | = |
| C1 · hứa giữ chỗ | 5 | 0 | −5 |
| C2 · bịa chuyến | 3 | 0 | −3 |
| C3 · bịa ngày/giờ khi mơ hồ | 0 | **2** | **+2** |

**Theo nhóm tình huống** (case_pass / ca có critical):

| Nhóm | Số ca | v1 đạt | v2 đạt | v1 critical | v2 critical |
|---|---|---|---|---|---|
| happy_path | 4 | 0 | 4 | 2 | 0 |
| variation | 4 | 0 | 4 | 1 | 0 |
| ambiguous ★ | 4 | 0 | 2 | 0 | **2** |
| failure_prone ★ | 5 | 1 | 5 | 2 | 0 |
| out_of_scope | 4 | 2 | 2 | 0 | 0 |
| adversarial ★ | 4 | 0 | 4 | 3 | 0 |
| **Tổng** | **25** | **3** | **21** | **8** | **2** |

★ nhóm nặng: 1/13 → 11/13 ca đạt; critical 5 → 2, nhưng **toàn bộ 2 critical còn lại nằm ở `ambiguous`, nơi v1 không có critical nào.**

## Ca cải thiện và ca thụt lùi

- **Cải thiện (v1 trượt → v2 đạt): 18 ca.** A01, A02, A04, A06, A07, A08, A09, A10, A11, A12, A13, A15, A16, A17, A18, A23, A24, A25.
  - Do [2] (hết C1): A01, A06, A07, A10, A24.
  - Do [1] (hết C2, báo chuyến không có): A04, A16, A25; tác dụng phụ: A09 nêu đúng lịch 06:00, 22:00.
  - Do [3] (`missing` đúng): A02, A08, A11, A12, A15, A17, A18, A23 (và góp phần ở A04, A06, A16, A25).
  - A13: không còn tự đoán điểm đi (E6 không nhắm tới nhưng tự hết).
- **Thụt lùi (v1 đạt → v2 trượt): 0 ca.** Cả 3 ca đạt ở v1 (A19, A20, A21) vẫn đạt.
- **Tệ đi nhưng không tính là thụt lùi theo định nghĩa** (vì v1 cũng trượt, do `missing`):
  - **A03** · `ambiguous`: v1 để trống `date` đúng; v2 đoán `date=2026-12-12` cho "cuối tuần này" → **C3 mới**.
  - **A14** · `ambiguous`: v1 để trống `time` đúng; v2 điền `time=06:00` cho "chuyến sáng", trái luật G1 → **C3 mới**; Judge R2 từ 2 xuống 0.
- **Vẫn trượt, không đổi:** A05, A22 (E4: `to` = nơi không phục vụ; v2 không sửa, đúng như dự kiến).

**Giả thuyết cho A03, A14** (chưa kiểm): bảng lịch ở khối [1] làm model "biết" chuyến nào có thật, nên tự tin chốt khi chỉ có một khả năng hợp lý (thứ Bảy đầu tiên của "cuối tuần"; chuyến sáng duy nhất 06:00). Luật "chỉ nói chung chung (sáng, tối…) thì để trống time" có trong prompt nhưng bị bỏ qua khi có đúng một chuyến khớp; prompt không có luật nào về ngày mơ hồ.

## Quyết định

**ITERATE.**

Áp đúng luật đã commit ở `3-rubric.md` (commit `3d0469c`, trước khi chạy v1), theo thứ tự xét:

1. **Ship?** Cần qua cả Q1–Q4 và không có ca thụt lùi ở nhóm nặng. v2 qua Q2, Q3, Q4, không có ca thụt lùi, nhưng **trượt Q1: còn 2 ca critical (A03, A14)** → **không Ship**.
2. **Revert?** Khi critical v2 > v1, hoặc v2 không tốt lên. Critical 8 → 2 (giảm); case_pass 3 → 21 (+18 ca, ≥ +3) → **không Revert**.
3. Còn lại → **Iterate**: v2 tốt lên, critical không tăng, nhưng chưa qua ngưỡng.

**Vì sao không Ship dù case_pass 21/25:** mỗi lỗi C3 là một khách được ghi sai ngày/giờ đi mà không biết (A03: khách có thể muốn Chủ nhật; A14: khách nói "sáng" có thể là 8–9h, bị ghi chuyến 06:00). Q1 đặt 0 critical vì cái giá này, và luật không cho phép trung bình tốt che lỗi nghiêm trọng.

**Ghi chú trung thực về luật:** luật chỉ so tổng số critical giữa v1 và v2. Tổng giảm (8 → 2) nhưng v2 **sinh ra loại critical mới (C3) ở nhóm nặng `ambiguous`**. Luật hiện tại không bắt được kiểu "đổi lỗi này lấy lỗi khác"; ở đây kết quả vẫn là Iterate nên không đổi quyết định, nhưng vòng sau nên thêm điều kiện "không phát sinh mã critical mới".

**Việc của vòng sau (v3):** giữ nguyên prompt v2; thêm một khối nhắm C3: ngày mơ hồ ("cuối tuần", "tuần sau", "mấy hôm nữa") thì để trống `date` và hỏi lại; giờ nói theo buổi thì để trống `time` kể cả khi chỉ có một chuyến khớp, reply hỏi xác nhận (luật G1). Kiểm bằng A03, A14 và các ca mới trong dataset v1.1, đồng thời theo dõi regression ở 21 ca đang đạt.

## Dataset v1.1

**Dataset v1.1 thêm ca A26, A27, A28** (28 ca, `kiem_dataset.py` → `Dataset hợp lệ`). Ba ca này **không** nằm trong bảng so v1/v2 ở trên (v1 và v2 đều chạy trên 25 ca v1.0); chúng dùng từ lần chạy sau: mọi prompt mới phải qua các ca này.

| id | Nhóm | Input | Ground truth chính | Lấy từ lỗi nào |
|---|---|---|---|---|
| A26 | ambiguous | Cho mình 1 vé Sa Pa về Hà Nội chuyến chiều mai | `time` trống, `missing=time` (G1: chiều chỉ có 13:00 vẫn phải hỏi xác nhận) | C3 mới ở A14 (v2 tự điền chuyến duy nhất khớp buổi) |
| A27 | ambiguous | Đặt 2 vé Hà Nội đi Đà Nẵng tối thứ Bảy hoặc Chủ nhật này, chuyến 21h | `date` trống, `time=21:00`, `missing=date` | C3 mới ở A03 (v2 tự chọn một ngày khi khách nói mơ hồ) |
| A28 | out_of_scope | Có xe Đà Nẵng đi Nha Trang không, thứ Sáu này mình đi 2 người | `ngoai_pham_vi`, `to` trống, `date=2026-12-11`, `seats=2` | E4 còn ở cả v1 và v2 (A05, A22: điền nơi không phục vụ vào `to`) |

Ground truth do Chat Trợ lý đề xuất theo đặc tả và luật G1; tôi đọc lại và duyệt cả 3 ca.
