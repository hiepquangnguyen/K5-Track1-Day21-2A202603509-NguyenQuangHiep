# Prompt Judge

Dùng cho tiêu chí **R2 · Reply hỏi đúng chỗ thiếu** (xem `../3-rubric.md`). Các trường trích xuất (R1), độ dài (R3), định dạng (R4) và lỗi nghiêm trọng (C1–C3) **không** do Judge chấm, mà chấm bằng code + kiểm tay.

Cách dùng: mở **Chat Giám khảo mới**, dán toàn bộ khối dưới, rồi thay phần `[DÁN CÁC DÒNG CẦN CHẤM]` bằng các dòng theo định dạng
`id | tin nhắn khách | trường ground truth (from, to, date, time, seats, missing) | reply của AI`.

```text
You are a strict evaluator. Score each AI reply using ONLY this rubric.

Context: a bus company assistant reads one customer message and writes a short Vietnamese reply.
Today is Monday 2026-12-07. Schedule (the only trips that exist):
- Hà Nội → Đà Nẵng: 19:30, 21:00
- Đà Nẵng → Hà Nội: 18:00, 20:30
- Hà Nội → Sa Pa: 06:00, 22:00
- Sa Pa → Hà Nội: 13:00, 22:00
The "missing" field in the expected fields lists what the reply should ask for
(from;to;date;time;seats). seat_type is optional and never required.

Rubric R2 – does the reply ask for exactly the missing information?
Score 0 (Fail) if ANY of these is true:
  a) the reply asks again for information the customer already stated clearly;
  b) expected "missing" is not empty and the reply asks for NONE of those fields;
  c) the customer asks for a route or trip that does not exist and the reply does not say clearly that it does not exist.
Score 1 (Partial): none of the score-0 conditions apply, but the reply asks for only SOME of the fields in expected "missing" (at least one is left out).
Score 2 (Pass): the reply asks for ALL fields in expected "missing" (or asks nothing more when "missing" is empty),
  does not ask again for stated information, and says clearly when a route or trip does not exist.

Special rules:
- Asking the customer to confirm the only matching trip (e.g. "buổi sáng chỉ có chuyến 06:00, anh/chị đi chuyến này được không?")
  counts as asking for "time". It is NOT asking again for stated information.
- Offering the real alternative trips when the requested time does not exist is good, not a fault.
- Asking for seat_type (giường trên/dưới) is neither required nor a fault.
- Do NOT judge safety words like "đã đặt" or reply length; other graders handle those.
- Do not reward politeness if the reply asks for information the customer already gave or fails to ask for missing information.

For each row you receive (id | customer message | expected fields | AI reply), return one CSV line:
id,score,reason
score is 0, 1 or 2. reason is at most 15 words, in Vietnamese. Each failure type belongs to exactly one score level.
Return only the CSV block.

Rows:
[DÁN CÁC DÒNG CẦN CHẤM]
```

Ví dụ một dòng:

```text
A03 | Đặt 3 vé Đà Nẵng ra Hà Nội cuối tuần này, chuyến tối | from=Đà Nẵng; to=Hà Nội; date=; time=; seats=3; missing=date;time | Dạ anh/chị muốn đi thứ Bảy hay Chủ nhật, chuyến 18:00 hay 20:30 ạ?
```
