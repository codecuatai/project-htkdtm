# Dataset BI cho ba dashboard Superset

Migration `g1a2b3c4d5e6` tạo ba dataset view để Superset dùng trực tiếp. Mỗi view
giữ grain độc lập, vì vậy không nối Fact tiền với Fact học tập ở mức dòng.
Trong D3, dữ liệu học/enrollment và impression/model nằm ở hai view khác nhau;
không cộng enrollment/quiz sau khi join với nhiều model vì sẽ nhân đôi.

| Dashboard | Dataset view | KPI có nguồn hiện tại | KPI chưa có nguồn |
|---|---|---|---|
| D1 — Dataset & Nguồn cung | `analytics.v_bi_d1_dataset_supply` | Khóa hiện hành/đã duyệt distinct theo course key, source, offer, category; batch lỗi. | Skill coverage và missing-field rate trả `NULL` cùng trạng thái “chưa đủ dữ liệu” vì schema hiện chưa lưu course-skill bridge hay snapshot metadata completeness. |
| D2 — Kinh doanh & Vận hành | `analytics.v_bi_d2_business_operations` | Dòng thanh toán hợp lệ; tiền ròng theo currency/environment (payment dương + refund âm). | Conversion view→purchase cohort 7 ngày trả `NULL`/“chưa đủ dữ liệu”: chưa có view event và OLTP chưa có refund ledger/environment provenance đầy đủ. |
| D3 — Đào tạo & AI | `analytics.v_bi_d3_learning_ai` | Enrollment, completion cohort 30 ngày chỉ trên cohort đã đủ 30 ngày, quiz trung bình có trọng số, recommendation CTR theo model. | `NDCG@5` trả `NULL`/“chưa đủ dữ liệu” vì chưa có ground-truth evaluation registry/FactModelEvaluation. |

## Bộ lọc chung

Tạo native filters trên các cột cùng tên trong từng dataset: `calendar_date`,
`course_key`, `category_key`, `source_name`, và `model_key`/`model_name`.
Dataset D1 lấy ngày snapshot từ `dim_course.effective_from`; D2 và D3 dùng ngày
Fact. Filter model chỉ có ý nghĩa ở D3. Category được lấy từ category primary
để một khóa không nhân đôi KPI. D2 bắt buộc lọc `environment='SANDBOX'` cho
KPI thu ròng demo; không cộng chéo currency.

## Đối chiếu và Superset MCP

Chạy `analytics/reconciliation_queries.sql` sau migration. Query trả 11 dòng
KPI, gồm đối chiếu nguồn và dataset view, chênh lệch, và trạng thái
`MATCHED`/`MISMATCH`/`UNAVAILABLE_AS_EXPECTED`. Các KPI thiếu nguồn được kiểm
tra cả hai phía cùng null thay vì quy thành 0.

Biên bản Superset MCP nằm tại `analytics/dashboards/mcp-experiment.md`. Nếu
Superset/MCP chưa kết nối, dùng biên bản để ghi rõ lần thử không thực hiện
được; không coi dashboard spec là chart đã tạo trong Superset.

## Hiển thị số liệu thiếu

Chart tỷ lệ dùng `CASE`/`NULLIF` và cột status tương ứng. Superset nên cấu hình
NULL thành nhãn “chưa đủ dữ liệu”; không thay NULL bằng 0 cho coverage,
conversion, CTR hoặc NDCG vì mẫu số/nguồn có thể chưa tồn tại. Count bằng 0 có
thể hiển thị 0 khi metric là số dòng thực.

Các view cung cấp dataset/query layer, không tự tạo dashboard object trong
Superset metadata database. Sau khi migration chạy, đăng ký từng view thành
dataset read-only rồi tạo chart/dashboard theo mapping trên. Đánh dấu mục KPI
thiếu nguồn là unavailable, không nhập số minh họa thành kết quả thật.
