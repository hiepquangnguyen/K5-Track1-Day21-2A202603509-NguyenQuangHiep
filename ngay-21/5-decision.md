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

<!-- Theo tiêu chí, nhóm tình huống, critical failures, quality bar. -->

## Ca cải thiện và ca thụt lùi

<!-- Liệt kê mã ca cho cả hai nhóm. -->

## Quyết định

<!-- Ship, Iterate hoặc Revert theo đúng luật đã commit; giải thích. -->

## Dataset v1.1

<!-- Ghi ít nhất 2 mã ca mới được bổ sung sau khi so sánh. Không tính các ca này vào bảng so v1 và v2. -->
