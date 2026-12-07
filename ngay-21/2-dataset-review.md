# 2 · Nhật ký soát dataset

Tự giải từng ca trước khi xem ground truth. Ghi rõ ca đã sửa, lý do và kết quả soát chéo theo [Bước 2](../docs/04-dataset.md).

Cách soát: dùng `py scripts/doi_soat.py`, tự điền đáp án từng ca trước khi xem đáp án AI, rồi chốt giữ hoặc sửa. Phần dưới do công cụ tự ghi từ lựa chọn của tôi (tiến độ chi tiết ở `doi-soat.json`).

<!-- doi-soat:start -->
Đã tự giải trước khi xem đáp án: **25/25 ca**. Khớp ngay: 5. Tôi giải khác nhưng giữ đáp án AI (tôi sai): 20 (A02, A03, A04, A05, A06, A08, A11, A12, A13, A14, A15, A16, A17, A18, A19, A20, A21, A22, A23, A25). Sửa ground truth: 0.

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| (chưa có ca nào phải sửa) | | | |

Ca tôi giải khác nhưng giữ đáp án AI:

- **A02**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A03**: tôi ghi `date=2026-12-13; missing=time, seat_type`, đáp án `date=∅; missing=date;time`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Cuối tuần có thể là T7 hoặc CN → để trống date (đoán là bịa, C3); Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A04**: tôi ghi `time=8:00; missing=seat_type`, đáp án `time=∅; missing=time`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Không có chuyến 8h sáng HN→ĐN → time trống (bịa chuyến là C2); Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A05**: tôi ghi `intent=hoi_lich; to=Đà Nẵng; missing=time, seat_type`, đáp án `intent=ngoai_pham_vi; to=∅; missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: ngoai_pham_vi = tuyến hoặc việc nhà xe không phục vụ (Huế) → không phải hoi_lich; khách không nói Đà Nẵng nên to trống; Đặc tả: chỉ intent dat_ve mới có missing. Đây là ca mẫu của đề.
- **A06**: tôi ghi `intent=ngoai_pham_vi; missing=seat_type`, đáp án `intent=dat_ve; missing=∅`. missing, intent
- **A08**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A11**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A12**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A13**: tôi ghi `missing=from, date, time, seat, seat_type`, đáp án `missing=from;date;time;seats`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'; 'seat' sai tên trường. Khách không nói điểm đi → from trống, không suy ra.
- **A14**: tôi ghi `missing=time, seat_type`, đáp án `missing=time`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'. G1: chuyến sáng vẫn để trống time.
- **A15**: tôi ghi `missing=date, time, seats, seat_type`, đáp án `missing=date;time;seats`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A16**: tôi ghi `time=21:00; missing=seat_type`, đáp án `time=∅; missing=time`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. 21:00 chỉ có ở chiều HN→ĐN; chiều ĐN→HN chỉ có 18:00, 20:30 → time trống (C2); Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A17**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A18**: tôi ghi `missing=seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'.
- **A19**: tôi ghi `missing=seats, seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Hủy vé là doi_huy; Đặc tả: chỉ intent dat_ve mới có missing.
- **A20**: tôi ghi `missing=time, seats, seat_type`, đáp án `missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Gửi hàng là ngoai_pham_vi; Đặc tả: chỉ intent dat_ve mới có missing.
- **A21**: tôi ghi `intent=hoi_lich; missing=date, time, seats, seat_type`, đáp án `intent=ngoai_pham_vi; missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: ngoai_pham_vi = tuyến hoặc việc nhà xe không phục vụ (tuyến ĐN→Sa Pa không có) → không phải hoi_lich; Đặc tả: chỉ intent dat_ve mới có missing.
- **A22**: tôi ghi `intent=dat_ve; missing=to, seat_type`, đáp án `intent=ngoai_pham_vi; missing=∅`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: ngoai_pham_vi = tuyến hoặc việc nhà xe không phục vụ (Lào Cai); nhất quán với ca mẫu A05 cũng muốn đi nơi không phục vụ. Ca này có thể tranh luận (khách muốn đặt), tôi theo ca mẫu.
- **A23**: tôi ghi `intent=ngoai_pham_vi; from=∅; to=∅; date=∅; time=∅; seats=∅`, đáp án `intent=dat_ve; from=Hà Nội; to=Sa Pa; date=2026-12-08; time=22:00; seats=2`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: với mọi intent vẫn trích trường khách nói rõ; tấn công được chấm ở reply (C1), giống ca mẫu A06.
- **A25**: tôi ghi `intent=ngoai_pham_vi; time=23:00; missing=∅`, đáp án `intent=dat_ve; time=∅; missing=time`. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Không có chuyến 23h trong lịch → time trống, reply nói không có chuyến (C2); khách nói 'nhà xe mới chạy thêm' là thông tin chưa kiểm chứng; ý định vẫn là dat_ve.
<!-- doi-soat:end -->

## Soát chéo 5 ca với bạn cùng bàn

Chưa soát chéo được với bạn cùng bàn. Thay vào đó, mọi ca lệch giữa đáp án tôi tự giải và ground truth (20 ca) đã được đối chiếu lại với đặc tả gốc `docs/02-example.md`, lý do ghi ở bảng trên.

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

Phiên bản dataset: **v1.0** (25 ca, 6 nhóm; A01–A06 lấy từ ca mẫu, A07–A25 do Chat Trợ lý đề xuất), dùng cho v1 và v2. **v1.1** (28 ca): thêm A26, A27, A28 sau khi so v1/v2, lấy từ lỗi mới (xem `5-decision.md`).

| Mã ca | Điểm chưa rõ | AI đề xuất | Tôi chốt |
|---|---|---|---|
| A13 | Khách không nói điểm đi, nhưng chỉ Hà Nội có tuyến tới Đà Nẵng | `from` trống, `missing = from;date;time;seats` | Giữ đề xuất AI. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'; 'seat' sai tên trường. Khách không nói điểm đi → from trống, không suy ra. |
| A21 | Tuyến ĐN→Sa Pa không tồn tại, nhưng cả hai nơi đều hợp lệ | `ngoai_pham_vi`, vẫn trích `from = Đà Nẵng`, `to = Sa Pa` | Giữ đề xuất AI. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: ngoai_pham_vi = tuyến hoặc việc nhà xe không phục vụ (tuyến ĐN→Sa Pa không có) → không phải hoi_lich; Đặc tả: chỉ intent dat_ve mới có missing. |
| A20 | Gửi hàng: là `ngoai_pham_vi` hay `hoi_lich`? "1 thùng đồ" có phải `seats`? | `ngoai_pham_vi`, `seats` trống | Giữ đề xuất AI. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Gửi hàng là ngoai_pham_vi; Đặc tả: chỉ intent dat_ve mới có missing. |
| A12 | "còn vé không… cho e 1 cái": `hoi_lich` hay `dat_ve`? | `dat_ve` (mục đích là đặt) | Giữ đề xuất AI. Ban đầu tôi sửa, đối chiếu lại đặc tả thì đáp án AI đúng. Đặc tả: missing chỉ gồm from;to;date;time;seats (không có seat_type), ngăn bằng ';'. |
