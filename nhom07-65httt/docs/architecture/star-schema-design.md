# Thiết kế Star Schema cho vùng `analytics`

> **Trạng thái:** Mapping Manifesto / thiết kế mục tiêu để rà soát. Trên nhánh
> `feature/ai-data-analytics` hiện chưa có migration, ORM model hay DDL cho
> schema `analytics`; các bảng bên dưới chưa được xem là đã triển khai.
>
> Hợp đồng payload và data flow AI nằm ở
> [ai-recommendation-analytics-contract.md](./ai-recommendation-analytics-contract.md).

## 1. Nguồn và ranh giới dữ liệu đã kiểm tra

| Nguồn | Schema/thực thể đã có | Dữ liệu phù hợp | Giới hạn nguồn |
|---|---|---|---|
| OLTP PostgreSQL | `courses`, `categories`, `users`, `enrollments`, `payments`, `material_progress`, `lesson_progress`, `quiz_attempts`. | Catalog nội bộ, danh mục, payment/enrollment, trạng thái tiến độ và điểm quiz. | Không có course-skill/prerequisite registry, refund ledger, môi trường payment, hồ sơ recommendation hay offline evaluation run. |
| Dataset pipeline | `data/releases/{version}/courses.jsonl`, `courses.csv`, `metadata.json`; schema normalized nằm trong `data/data/schema_dictionary.md`. | Metadata khóa Crawl, kỹ năng sau taxonomy, quality flags và version phát hành. | Release hiện là file local; `db-load` mô phỏng. Crawler không được gọi nếu chưa có quyền truy cập nguồn. |
| AI | Dataclass `StudentProfile`, `CourseCandidate` và hàm hard filter trong `src/ai/src/recommendations/candidate_filter.py`. | Quy tắc lọc ứng viên đã kiểm thử. | Chưa có API/ranker M0/M1/M2, log recommendation hoặc event ingestion. |

`metadata.json` hiện có `dataset_version`, `created_at`, `total_records`,
`approved_records`, `source_statistics`, `quality_statistics`, `schema_version`,
`pipeline_version`, `reviewer`, `collection_limitations`, `release_status`.
Không có `DatasetVersions` OLTP table, `published_at`, UUID registry hoặc
`manifest_sha256`. `approved_records` phản ánh output của quality gate, không
phải bằng chứng duyệt nghiệp vụ.

## 2. Grain và ERD mục tiêu

Fact giữ grain riêng; mọi key học viên được giả danh hóa bằng HMAC tại ETL.
Không lưu PII trực tiếp trong `analytics`.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_CASH_TRANSACTION : transaction_date
    DIM_DATE ||--o{ FACT_ENROLLMENT : enrollment_date
    DIM_DATE ||--o{ FACT_LEARNING_DAILY : activity_date
    DIM_DATE ||--o{ FACT_DATASET_COURSE : snapshot_date
    DIM_DATE ||--o{ FACT_COURSE_VIEW_EVENT : view_date
    DIM_DATE ||--o{ FACT_RECOMMENDATION_EVENT : recommendation_date
    DIM_DATE ||--o{ FACT_MODEL_EVALUATION : evaluation_date

    DIM_STUDENT ||--o{ FACT_CASH_TRANSACTION : pseudonymous_student
    DIM_STUDENT ||--o{ FACT_ENROLLMENT : pseudonymous_student
    DIM_STUDENT ||--o{ FACT_LEARNING_DAILY : pseudonymous_student
    DIM_STUDENT o|--o{ FACT_COURSE_VIEW_EVENT : optional_identified_view
    DIM_STUDENT ||--o{ FACT_RECOMMENDATION_EVENT : pseudonymous_student

    DIM_COURSE ||--o{ FACT_CASH_TRANSACTION : purchased_course
    DIM_COURSE ||--o{ FACT_ENROLLMENT : enrolled_course
    DIM_COURSE ||--o{ FACT_LEARNING_DAILY : studied_course
    DIM_COURSE ||--o{ FACT_DATASET_COURSE : catalog_snapshot
    DIM_COURSE ||--o{ FACT_COURSE_VIEW_EVENT : viewed_course
    DIM_COURSE ||--o{ FACT_RECOMMENDATION_EVENT : recommended_course
    DIM_COURSE o|--o{ FACT_MODEL_EVALUATION : optional_evaluation_slice
    DIM_CATEGORY o|--o{ FACT_MODEL_EVALUATION : optional_category_slice

    DIM_CATEGORY ||--o{ BRIDGE_COURSE_CATEGORY : category_map
    DIM_COURSE ||--o{ BRIDGE_COURSE_CATEGORY : category_map
    DIM_SKILL ||--o{ BRIDGE_COURSE_SKILL : skill_map
    DIM_COURSE ||--o{ BRIDGE_COURSE_SKILL : skill_map

    DIM_MODEL ||--o{ FACT_RECOMMENDATION_EVENT : ranking_model
    DIM_MODEL ||--o{ FACT_MODEL_EVALUATION : evaluated_model
    DIM_DATASET_VERSION ||--o{ FACT_DATASET_COURSE : versioned_course
    DIM_DATASET_VERSION ||--o{ FACT_RECOMMENDATION_EVENT : input_version
    DIM_DATASET_VERSION ||--o{ FACT_MODEL_EVALUATION : evaluated_version
    DIM_EVALUATION_SET ||--o{ FACT_MODEL_EVALUATION : ground_truth
```

`etl_batch_logs` là bảng kiểm soát tiến trình nạp, không phải Fact nghiệp vụ.
`BRIDGE_COURSE_CATEGORY` và `BRIDGE_COURSE_SKILL` là quan hệ nhiều-nhiều; khi
lọc hoặc tổng hợp Fact phải tránh nhân dòng.

## 3. Mapping Manifesto: Dimension và Bridge

| Target | Grain / trường chính | Source → transformation | Nullability / gap |
|---|---|---|---|
| `dim_date` | Một ngày lịch; `date_key=YYYYMMDD`, `calendar_date`, thuộc tính ngày/tuần/tháng. | Ngày nghiệp vụ từ `payments.paid_at`, `enrollments.enrolled_at/completed_at`, `quiz_attempts.completed_at`, thời điểm event và release; chuẩn hóa về UTC trước khi lấy ngày báo cáo. | Không nạp fact có timestamp không parse được; giữ batch lỗi để sửa, không tạo ngày mặc định. |
| `dim_student` | Một người học; surrogate key, `student_hash`, privacy cohort tùy chọn. | `users.id` → HMAC-SHA256 với secret quản lý ngoài DB; không dùng hash email hoặc xuất ID OLTP. | `privacy_cohort` có thể null; `student_hash` bắt buộc. Không nạp PII khác. |
| `dim_course` | Một phiên bản hiệu lực của khóa; `course_natural_key`, title, `offer_type`, `approval_status`, source, description flag, provider, level, language, price, duration, workload, effective dates. | Nội bộ: `courses.id/title/description/price_vnd/status/level/language/category_id`. Crawl: release `course_id/title/description/provider/language/level/price_amount/price_currency/duration_minutes/source_name/offer_type`. Chuẩn hóa ID ổn định, tiền theo amount + currency, dùng SCD2 khi thuộc tính thay đổi. | `title`, natural key, offer type và approval gate bắt buộc. Nhiều field metadata có thể null. `courses.status` chưa có crosswalk được duyệt sang `approval_status`; không mặc định `published=approved`. |
| `dim_category` | Một node taxonomy; natural key, name, slug, parent key. | Nội bộ: `categories.id/name/slug/parent_id`. Crawl `category/subcategory` chỉ map qua crosswalk taxonomy đã rà soát. | Crawl category có thể null/chưa map; không join theo tên gần giống. |
| `bridge_course_category` | Một cặp course-category; cờ `is_primary`. | `courses.category_id` hoặc CourseSnapshotCategories đã được chuẩn hóa → natural keys của hai dimension. | Chỉ tạo bridge cho mapping hợp lệ; không bung array vào Fact. Nguồn Crawl hiện chưa có bảng crosswalk curated. |
| `dim_skill` | Một skill trong một taxonomy version; natural key, tên hiển thị. | `skills`/`direct_skills`/`inferred_skills` từ release sau chuẩn hóa bằng taxonomy đã được nhóm duyệt. | Skill không map được giữ staging/quarantine; taxonomy version chưa có trong schema normalized hiện tại. |
| `bridge_course_skill` | Một course-skill-provenance; source kind, confidence, review status. | Join course snapshot với skill mappings; tách `DIRECT` khỏi `INFERRED`; chỉ đưa inferred vào báo cáo/AI theo chính sách review. | `confidence` null nếu không được tính; không chuyển null thành 0. Hiện `release.py` chỉ nhận record quality-pass, nhưng schema chưa lưu audit review cho từng skill. |
| `dim_model` | Một model version; name, version, score scale, artifact reference. | Registry/config M0/M1/M2 được phát hành cùng artifact. | Model registry chưa có; `model_version`/score scale không thể suy từ tên M0/M1/M2. |
| `dim_dataset_version` | Một release; version, schema version, status, counts, timestamps, manifest digest. | `metadata.json.dataset_version`, `schema_version`, `created_at`, `approved_records`/`total_records`, `release_status`, reviewer. | `published_at`, actor approval chuẩn và hash manifest hiện không có; bổ sung metadata hoặc để null nếu nullable. Chỉ map release status sang published sau khi nhóm chốt semantics. |
| `dim_evaluation_set` | Một bộ ground truth/split bất biến; name, split, dataset/hash. | Bộ đánh giá offline được version hóa độc lập với catalog. | Chưa có evaluation-set source; không gộp kết quả khi tập ground truth thay đổi. |

## 4. Mapping Manifesto: Fact và batch log

| Target / grain | Source anchor và join path | Measures / kiểm soát | Gap cần xử lý |
|---|---|---|---|
| `fact_cash_transaction`: một dòng payment hoặc refund | Anchor `payments`; join `payments.enrollment_id` (khi có) tới `enrollments`, rồi `course_id`/`student_id`. | Unique source key từ payment transaction; `paid_at` → date; chỉ trạng thái thanh toán thành công; `amount_vnd` giữ `VND`; refund là dòng âm có key riêng. | `payments` hiện không có refund ledger, currency, environment hay order-item line. Không suy `REAL/SANDBOX/DEMO` từ `payment_method`; thiếu provenance thì chưa thể báo cáo môi trường hoặc net receipts đúng. |
| `fact_enrollment`: một enrollment | Anchor `enrollments.id`; join course và HMAC student. | `enrolled_at`, `completed_at`, `status`, `progress_percent`; count mỗi enrollment bằng 1. Không lưu/cộng tiền. | Chốt status domain và thời điểm hoàn thành; không lấy trạng thái payment làm revenue hoặc enrollment completion. |
| `fact_learning_daily`: một enrollment × một ngày hoạt động | `lesson_progress` theo `completed_at`, `material_progress` theo `completed_at`, `quiz_attempts` theo `completed_at`; join từng nguồn về enrollment trước khi tổng hợp ngày. | `lessons_completed`, `materials_completed`, quiz score numerator/denominator; `learning_minutes` chỉ từ heartbeat/session event hợp lệ. | Progress tables là trạng thái hiện tại, không phải event history đầy đủ. Không suy phút học từ `last_position`; score cần chuẩn hóa với `max_score` trước tổng hợp. |
| `fact_dataset_course`: một khóa snapshot trong một dataset version | Anchor `courses.jsonl` trong release; join `dataset_version` từ manifest, course identity và taxonomy mappings. | `course_count=1`, cờ metadata hiện diện, `skills_known`, `skill_count`, unresolved quality flags. Dùng riêng cho D1 supply/quality theo version. | Chưa có table/API nạp release vào DB. Không tính course supply bằng cách join bridge skill/category vào cash fact. |
| `fact_course_view_event`: một view event | Nguồn cần event ID, course ID, occurred_at và student pseudonym tùy chọn. | Một view event một source key; 7-day conversion chỉ dùng identified mature cohort theo attribution được nhóm chốt. | `courses.view_count` chỉ là counter tích lũy, không thể tạo cohort 7 ngày; hiện chưa có event source/endpoint ổn định. |
| `fact_recommendation_event`: một item đã được render trong một recommendation run | Nguồn cần run/request ID + item ID + model/data version; click và enrollment attribution nối bằng item ID ổn định. | Impression chỉ khi exposure được xác nhận; click/enrollment cập nhật idempotent; lưu rank, score/components và environment. | Chưa có run/item tables, event endpoint hoặc attribution contract. Không coi Top-K được sinh ra là impression. |
| `fact_model_evaluation`: một evaluation run × model × dataset version × evaluation set (có thể có slice riêng) | Nguồn `ModelEvaluations`/artifact offline có source run key và ground-truth version. | Lưu `ndcg_at_5`, profile count và metric khác có denominator; tổng hợp NDCG theo weighted numerator/count, không lấy AVG của AVG. | Chưa có evaluation output/ground truth registry. Count bằng 0 thì metric null, không phải 0. |
| `etl_batch_logs`: một lần chạy batch | Batch ETL từ OLTP, release file hoặc event feed. | batch ID, source, version, environment nếu xác định, started/finished, status, rows read/insert/update/reject, error summary đã loại PII. | Chưa có ETL DB writer trên nhánh này; batch fail phải rollback Fact load và không báo success. |

Các tên cột trên là **logical target contract**, không phải DDL đã chạy. Trước
khi migration, cần thống nhất kiểu dữ liệu, unique source key, FK, check
constraints, index và retention. Nếu target bắt buộc `NOT NULL` nhưng source
chưa cung cấp giá trị, hãy giữ record ở staging/quarantine thay vì ghi placeholder
ngụy tạo.

## 5. Grain, join và công thức BI

1. **Không join fact-to-fact ở detail grain.** Tính tiền, enrollment, activity,
   event và evaluation trong các aggregate độc lập theo conformed dimensions rồi
   mới ghép. Bridge category/skill không được làm nhân doanh thu hay số enrollment.
2. **D1 — Dataset & nguồn cung:** `fact_dataset_course` theo published release
   để đếm khóa distinct và tính field/skill coverage; `etl_batch_logs` cho số batch
   lỗi. Nêu riêng “chưa đủ dữ liệu” khi denominator bằng 0.
3. **D2 — Kinh doanh & vận hành:** payment hợp lệ và refund lấy từ cash fact;
   net receipts là tổng signed amount, phân nhóm theo currency và environment.
   7-day conversion cần view event + payment/enrollment attribution, mature cohort
   và identified learner; chưa thể tính từ `courses.view_count`.
4. **D3 — Đào tạo & AI:** enrollment cohort hoàn thành trong 30 ngày chỉ tính
   enrollment đủ 30 ngày quan sát; quiz average là `SUM(score_sum) /
   SUM(score_count)`; CTR là clicks/impressions; NDCG@5 profile-weighted từ
   offline evaluation. Mẫu số bằng 0 trả null + status “chưa đủ dữ liệu”.
5. Date, course, category, source, environment, model và dataset-version filters
   phải áp dụng ở dataset/view phù hợp. Filter multi-value bridge cần `EXISTS`,
   primary-category rule hoặc phân bổ trọng số; không join bridge trực tiếp vào
   tổng tiền.

## 6. Quyết định còn mở và nghiệm thu

| Chủ sở hữu | Cần chốt |
|---|---|
| Tài | Crosswalk trạng thái course/payment/enrollment, chính sách approval, nguồn lịch sử mua/hoàn tiền, environment provenance, quyền/ẩn danh dữ liệu người học. |
| Huy | Schema release manifest, taxonomy/course-skill crosswalk, quality flags, nguồn Crawl được phép và cách ký/hash bất biến release. |
| AI/DW và cả nhóm | Grain/keys của recommendation events, attribution conversion, định nghĩa ground truth/evaluation set, model versions, retention và dashboard semantics. |

**Acceptance trước khi tạo pipeline/migration:** mỗi mapping phải có anchor và
join key; nullable/gap đã được xác định; approval khác quality gate; test
uniqueness/FK/domain/idempotency; tổng tiền đối chiếu độc lập; NDCG/quiz có
denominator; view conversion có event timestamps/cohort; chạy lại batch không
nhân số liệu; PII không rời khỏi Backend ngoài HMAC.

Biên bản xác nhận phải ghi người, ngày, quyết định và version contract. Hiện
trạng thái thống nhất: **chờ Tài, Huy và nhóm review**.

## 7. Blueprint PostgreSQL để chuyển thành migration

Đây là quy ước kiểu dữ liệu và khóa ở mức migration blueprint, chưa phải DDL
đã chạy. Giữ mọi bảng dưới schema `analytics`; migration phải độc lập với các
bảng OLTP và không cấp quyền ghi cho Superset.

| Bảng | PK / unique key đề nghị | Kiểu dữ liệu và constraint chính |
|---|---|---|
| `dim_date` | `date_key integer` PK (`YYYYMMDD`) | `calendar_date date UNIQUE NOT NULL`; thuộc tính năm/quý/tháng/tuần/ngày integer. |
| `dim_student` | `student_key bigint` PK; `student_hash text UNIQUE NOT NULL` | HMAC pseudonym; không lưu `users.id`, email, tên. Thuộc tính cohort có thể null. |
| `dim_course` | `course_key bigint` PK; (`course_natural_key`, `effective_from`) UNIQUE | SCD2: `effective_to timestamptz NULL`, `is_current boolean`; offer type check; tiền `numeric(14,2)` + currency `char(3)` nullable theo cặp; khoảng hiệu lực không chồng lấn cùng natural key. |
| `dim_category`, `dim_skill` | surrogate bigint PK; natural key + taxonomy version UNIQUE | Taxonomy IDs canonical; không join theo tên tự do. |
| `dim_model` | bigint PK; (`model_name`, `model_version`) UNIQUE | Version và score scale bắt buộc; artifact digest/reference theo chính sách lưu artifact. |
| `dim_dataset_version` | bigint PK; `dataset_version text UNIQUE NOT NULL` | Schema/pipeline version, release status, counts, `created_at`; digest nullable đến khi pipeline phát hành hash. Không xem `reviewer` là actor approval nếu thiếu audit chuẩn. |
| `dim_evaluation_set` | bigint PK; (`set_name`, `set_version`, `split`) UNIQUE | Ground-truth digest và sample count; bất biến sau evaluation. |
| `bridge_course_category` | (`course_key`, `category_key`, `effective_from`) PK | FK dimension; cờ primary; tối đa một primary category mỗi version hiệu lực. |
| `bridge_course_skill` | (`course_key`, `skill_key`, `provenance`, `effective_from`) PK | `provenance` check `DIRECT/INFERRED`; `confidence numeric(5,4)` nullable trong `[0,1]`; review status riêng. |
| Fact tables | `bigint` surrogate PK; unique source key/batch key | FK + date keys; amount `numeric(14,2)` signed kèm currency; measure nullable khi nguồn không xác nhận. |
| `etl_batch_logs` | `batch_id uuid` PK | Source/version/status/timestamps/counts; trạng thái check `RUNNING/SUCCEEDED/FAILED/PARTIAL`; lỗi đã loại PII. |

### 7.1. Khóa nguồn và grain bắt buộc

- Cash: unique (`source_system`, `source_payment_id`, `line_type`); refund chỉ
  thêm khi có refund ledger và source refund ID thực. Không tạo refund âm từ
  trạng thái payment hoặc suy từ chênh lệch.
- Enrollment: unique (`source_system`, `source_enrollment_id`), một dòng cho
  mỗi enrollment. Snapshot trạng thái theo thời gian cần fact riêng.
- Learning daily: unique theo learner/course/date/activity type hoặc enrollment/
  ngày đã chốt; aggregate progress sources trước insert để không nhân dòng.
- Dataset course: unique (`dataset_version_key`, `course_natural_key`), một
  dòng mỗi khóa trong release bất biến.
- View event: unique (`source_system`, `event_id`). Không dùng `view_count` làm
  event key hoặc timestamp.
- Recommendation event: unique (`source_system`, `run_id`, `item_id`); chỉ ghi
  impression khi UI xác nhận đã hiển thị. Click/conversion nối qua item ID và
  attribution window có version.
- Model evaluation: unique (`evaluation_run_id`, `model_key`,
  `dataset_version_key`, `evaluation_set_key`, `slice_key`); metric null nếu
  denominator bằng 0.

### 7.2. Index, partition và quyền

Giai đoạn demo dùng bảng thường và index trên date FK, course FK, dataset/model
version và source key; chỉ partition event fact theo tháng khi số liệu kích
thước chứng minh cần thiết. Unique constraint nguồn phải bảo toàn idempotency.
ETL role được ghi schema `analytics`; Superset role chỉ có `USAGE` và `SELECT`
trên view/bảng được phép, không có quyền OLTP. HMAC secret nằm ngoài DB và log.

### 7.3. Trình tự migration và đối chiếu

1. Tạo schema, role/grant, dimensions conformed; seed `dim_date` theo miền ngày.
2. Nạp registry dataset version cùng checksum; khóa release bất biến trước khi
   nạp bridge skill/category.
3. Nạp từng fact trong transaction theo batch; conflict chỉ update field được
   phép sửa. Validation/FK lỗi thì rollback fact của batch và ghi trạng thái
   `FAILED` riêng.
4. Đối chiếu counts và amount theo currency/source/environment với OLTP. Do
   OLTP hiện thiếu environment/refund ledger, net revenue chưa khả dụng cho đến
   khi provenance nguồn được bổ sung.
5. Cấp Superset read-only qua view KPI đã review; xác minh INSERT/UPDATE/DELETE
   bị từ chối bằng đúng tài khoản read-only.

Không tuyên bố Star Schema đã triển khai cho đến khi migration, ETL idempotent,
reconciliation và quyền read-only chạy thành công trên PostgreSQL đích. Thiết
kế cũng chưa “đã thống nhất” trước khi chủ sở hữu xác nhận.
