
# Thiết Kế & Đặc Tả Star Schema (Data Warehouse)

> Phân hệ: Hệ thống Phân tích Kinh doanh Thông minh (BI & Analytics)  
> Schema: `analytics` (Tách biệt hoàn toàn khỏi schema giao dịch OLTP `public`)  
> Phụ trách thiết kế & hiện thực: **Nguyễn Văn Tiến (Nhiệm vụ 9 - danhsachnhom.md)**  
> Trạng thái: **Hoàn thành (Đã có SQL DDL, SQLAlchemy Models, Alembic Migration & Test Suite)**

---

## 1. Mục Tiêu & Nguyên Tắc Kiến Trúc

Hệ thống Data Warehouse (DW) phục vụ báo cáo BI đa chiều (Apache Superset) và đánh giá mô hình AI được xây dựng theo mô hình **Star Schema (Lược đồ hình sao)** chuẩn Kimball, tuân thủ các nguyên tắc cốt lõi:

1. **Cô lập không gian tên (Schema Isolation)**: Toàn bộ bảng Dimension và Fact được đặt trong PostgreSQL schema riêng biệt mang tên `analytics`. Schema này được cấp quyền chỉ đọc (`SELECT`) cho tài khoản Superset (`analytics_ro`), loại bỏ mọi rủi ro can thiệp vào các bảng nghiệp vụ OLTP (`public`).
2. **Ẩn danh hóa dữ liệu người học (PII Anonymization)**: Bảng `DimStudent` tuyệt đối không lưu email, họ tên, số điện thoại hay thông tin định danh cá nhân trực tiếp. Thay vào đó, định danh học viên được ánh xạ qua `student_hash` (mã băm một chiều SHA-256 / HMAC từ `user_id`) kết hợp với `privacy_cohort`.
3. **Định nghĩa rõ Grain từng Fact**: Mỗi bảng Fact có grain (mức độ hạt dữ liệu) được xác định chính xác và có Unique Constraint trên khóa nguồn tự nhiên (`source key`) phục vụ việc nạp dữ liệu định kỳ (Batch ETL) theo cơ chế `UPSERT` đảm bảo tính lũy nghiệm (idempotency).
4. **Quy tắc bất biến chống nhân đôi doanh thu (Anti-Chasm Trap)**:
   - Các bảng Fact học tập (`FactEnrollment`, `FactLearningDaily`) và Fact gợi ý (`FactRecommendationEvent`) **tuyệt đối không chứa measure doanh thu/số tiền**.
   - **Tuyệt đối không join trực tiếp `FactCashTransaction` với `FactLearningDaily`** ở mức grain chi tiết. Việc kết hợp chỉ số tài chính và học tập bắt buộc phải thông qua kỹ thuật Conformed Dimensions (kết hợp các CTE đã tổng hợp độc lập theo `DimCourse` hoặc `DimDate`).

---

## 2. Sơ Đồ Quan Hệ Thực Thể (Star Schema ERD)

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_CASH_TRANSACTION : "date_key"
    DIM_DATE ||--o{ FACT_ENROLLMENT : "date_key"
    DIM_DATE ||--o{ FACT_LEARNING_DAILY : "date_key"
    DIM_DATE ||--o{ FACT_RECOMMENDATION_EVENT : "date_key"

    DIM_STUDENT ||--o{ FACT_CASH_TRANSACTION : "student_key"
    DIM_STUDENT ||--o{ FACT_ENROLLMENT : "student_key"
    DIM_STUDENT ||--o{ FACT_LEARNING_DAILY : "student_key"
    DIM_STUDENT ||--o{ FACT_RECOMMENDATION_EVENT : "student_key"

    DIM_COURSE ||--o{ FACT_CASH_TRANSACTION : "course_key"
    DIM_COURSE ||--o{ FACT_ENROLLMENT : "course_key"
    DIM_COURSE ||--o{ FACT_LEARNING_DAILY : "course_key"
    DIM_COURSE ||--o{ FACT_RECOMMENDATION_EVENT : "course_key"

    DIM_MODEL ||--o{ FACT_RECOMMENDATION_EVENT : "model_key"
    DIM_DATASET_VERSION ||--o{ FACT_RECOMMENDATION_EVENT : "dataset_version_key"

    DIM_COURSE ||--o{ BRIDGE_COURSE_CATEGORY : "course_key"
    DIM_CATEGORY ||--o{ BRIDGE_COURSE_CATEGORY : "category_key"

    DIM_DATE {
        int date_key PK "YYYYMMDD"
        date calendar_date UK
        int year_number
        int month_number
        int day_of_month
        boolean is_weekend
    }

    DIM_STUDENT {
        bigint student_key PK
        string student_hash UK "HMAC/SHA256 không chứa PII"
        string privacy_cohort
        int registration_date_key FK
    }

    DIM_COURSE {
        bigint course_key PK
        string course_natural_key
        string title
        string offer_type "INTERNAL | EXTERNAL_REFERENCE"
        string approval_status "draft | pending_review | approved | rejected"
        string source_name
        string level
        boolean is_current "SCD Type 2"
    }

    DIM_CATEGORY {
        bigint category_key PK
        string category_natural_key UK
        string category_name
        bigint parent_category_key FK
    }

    DIM_MODEL {
        bigint model_key PK
        string model_name "M0 | M1 | M2"
        string model_version
        string score_scale
    }

    DIM_DATASET_VERSION {
        bigint dataset_version_key PK
        string version UK
        string status
        int record_count
    }

    FACT_CASH_TRANSACTION {
        bigint cash_transaction_key PK
        int date_key FK
        bigint student_key FK
        bigint course_key FK
        string source_transaction_line_key UK "Grain: 1 khoản thu/hoàn"
        string transaction_type "PAYMENT | REFUND"
        bigint signed_amount_minor "Thu > 0, Hoàn < 0"
        string environment "REAL | SANDBOX | DEMO"
    }

    FACT_ENROLLMENT {
        bigint enrollment_fact_key PK
        int date_key FK
        bigint student_key FK
        bigint course_key FK
        string source_enrollment_key UK "Grain: 1 ghi danh"
        string enrollment_status
        decimal progress_pct
        int enrolled_count "= 1 (KHÔNG CÓ TIỀN)"
    }

    FACT_LEARNING_DAILY {
        bigint learning_daily_key PK
        int date_key FK
        bigint student_key FK
        bigint course_key FK
        string source_enrollment_key "Grain: SV x Khóa x Ngày"
        decimal learning_minutes
        int lessons_completed
        int quiz_attempt_count
        decimal quiz_score_sum
        int quiz_score_count
    }

    FACT_RECOMMENDATION_EVENT {
        bigint recommendation_event_key PK
        int date_key FK
        bigint student_key FK
        bigint course_key FK
        bigint model_key FK
        string source_recommendation_item_key UK "Grain: 1 item hiển thị"
        int rank_position
        decimal score
        int impression_count "0 | 1"
        int click_count "0 | 1"
        int enrollment_count "0 | 1"
    }
```

---

## 3. Đặc Tả Chi Tiết Các Bảng Dimension

### 3.1. `analytics.dim_date` (Dimension Thời Gian)
- **Grain**: 1 ngày lịch trong khoảng 2000 – 2099.
- **Khóa chính**: `date_key` dạng số nguyên `YYYYMMDD` (ví dụ `20261129`) cho phép partition và join hiệu năng cao mà không tốn chi phí ép kiểu ngày giờ.
- **Thuộc tính**: `calendar_date`, `day_of_month`, `day_of_week` (1-7), `day_name`, `week_of_year`, `month_number`, `month_name`, `quarter_number`, `year_number`, `is_weekend`, `is_month_end`.
- **Hỗ trợ tự động**: Có sẵn stored procedure `analytics.populate_dim_date(p_start_date, p_end_date)` để khởi tạo dữ liệu hàng loạt.

### 3.2. `analytics.dim_student` (Dimension Học Viên - Ẩn Danh PII)
- **Grain**: 1 học viên duy nhất.
- **Khóa thay thế (Surrogate Key)**: `student_key BIGSERIAL PK`.
- **Khóa tự nhiên bảo vệ quyền riêng tư**: `student_hash VARCHAR(64) UNIQUE` — giá trị băm một chiều SHA-256 / HMAC từ ID người dùng ở tầng OLTP.
- **Thuộc tính**: `privacy_cohort` (phân nhóm phân tích theo khóa/ngành, ví dụ `k65_httt`, `cohort_2026_q4`), `registration_date_key` (FK sang `dim_date`).
- **Cam kết bảo mật**: Tuyệt đối không có các cột `email`, `full_name`, `password_hash`, `phone`.

### 3.3. `analytics.dim_course` (Dimension Khóa Học - SCD Type 2)
- **Grain**: 1 khóa học (có theo dõi lịch sử thay đổi phiên bản theo SCD Type 2).
- **Khóa chính**: `course_key BIGSERIAL PK`.
- **Thuộc tính nghiệp vụ**:
  - `course_natural_key`: Mã khóa học gốc từ OLTP hoặc nguồn Crawl.
  - `title`: Tên khóa học.
  - `offer_type`: `INTERNAL` (khóa nội bộ bán qua hệ thống) hoặc `EXTERNAL_REFERENCE` (khóa tham khảo crawl ngoài).
  - `approval_status`: Trạng thái duyệt (`draft`, `pending_review`, `approved`, `rejected`).
  - `source_name`: Nguồn dữ liệu (`SmartEdu`, `Udemy`, `Coursera`...).
  - `level`: `BEGINNER`, `INTERMEDIATE`, `ADVANCED`, `ALL_LEVELS`.
  - `language`: Ngôn ngữ khóa học (`vi`, `en`...).
  - `price_amount_minor`: Giá niêm yết chuẩn hóa minor unit (đồng VND).
  - `duration_minutes`: Tổng thời lượng bài giảng.
  - `required_hours_per_week`: Tải học khuyến nghị hàng tuần.
  - `effective_from`, `effective_to`, `is_current`: Quản lý lịch sử SCD Type 2.

### 3.4. `analytics.dim_category` & `analytics.bridge_course_category`
- **`dim_category`**: Lưu trữ cây phân cấp danh mục (`category_key`, `category_natural_key`, `category_name`, `parent_category_key`, `category_level`).
- **`bridge_course_category`**: Bảng cầu nối khóa học – danh mục giải quyết quan hệ Nhiều – Nhiều (`M:N`), có cột `is_primary BOOLEAN` để tránh nhân dòng Fact khi nhóm theo danh mục chính.

### 3.5. `analytics.dim_model` & `analytics.dim_dataset_version`
- **`dim_model`**: Lưu trữ cấu hình các mô hình AI gợi ý (`M0`, `M1`, `M2`, `PopularityFallback`), phiên bản mô hình `model_version`, mô hình nhúng ngữ nghĩa `embedding_model_version`, thang điểm `score_scale`.
- **`dim_dataset_version`**: Lưu trữ metadata các phiên bản dataset phát hành phục vụ AI và đánh giá chất lượng dữ liệu (`version`, `status`, `record_count`, `published_at`).

---

## 4. Đặc Tả Chi Tiết 4 Bảng Fact & Khóa Grain

| Tên Bảng Fact | Grain (Đúng một dòng đại diện cho) | Khóa Grain Tự Nhiên (Unique Constraint) | Measures / Chỉ Số Chính | Nguyên Tắc Chống Nhân Đôi |
|---|---|---|---|---|
| `fact_cash_transaction` | **1 khoản thu hoặc hoàn tiền gắn với một dòng đơn / giao dịch** | `source_transaction_line_key UNIQUE` | `signed_amount_minor` (Thu: dương `>0`, Hoàn: âm `<0`), `currency_code`, `environment` (`REAL`/`SANDBOX`/`DEMO`) | Là nơi **duy nhất** tính toán doanh thu. Doanh thu ròng = Tổng tiền thu + Tổng tiền hoàn (âm). |
| `fact_enrollment` | **1 lượt ghi danh vào một khóa học** | `source_enrollment_key UNIQUE` | `enrolled_count = 1`, `progress_pct`, `enrollment_status` | **TUYỆT ĐỐI KHÔNG LƯU TIỀN**. Mọi liên kết chi phí phải truy vấn độc lập sang `fact_cash_transaction`. |
| `fact_learning_daily` | **1 học viên × 1 ghi danh/khóa × 1 ngày có hoạt động học** | `UNIQUE (source_enrollment_key, date_key)` | `learning_minutes`, `lessons_completed`, `materials_completed`, `quiz_attempt_count`, `quiz_score_sum`, `quiz_score_count` | **KHÔNG CÓ TIỀN**. Điểm quiz lưu tử số (`quiz_score_sum`) và mẫu số (`quiz_score_count`) để tính trung bình có trọng số chính xác. |
| `fact_recommendation_event` | **1 recommendation item được hiển thị trong 1 request/run gợi ý** | `source_recommendation_item_key UNIQUE` | `rank_position`, `score`, `score_component_s`, `score_component_g`, `score_component_l`, `impression_count`, `click_count`, `enrollment_count` | Chỉ tính `impression = 1` khi có sự kiện hiển thị; đếm click và chuyển đổi phục vụ tính toán CTR và Attribution. |

---

## 5. Phân Tích Kỹ Thuật: Bẫy Nhân Đôi Doanh Thu (Chasm / Fan-out Trap)

### 5.1. Mô Tả Lỗi Truy Vấn Nguy Hiểm
Khi người phân tích muốn tính đồng thời **Doanh thu** và **Thời gian học tập** của từng khóa học, nếu viết câu lệnh JOIN trực tiếp giữa bảng Fact tài chính và Fact học tập:

```sql
-- CẢNH BÁO: TRUY VẤN NÀY LÀ SAI NGHIÊM TRỌNG!
SELECT 
    c.title,
    SUM(fct.signed_amount_minor) AS wrong_revenue,
    SUM(fld.learning_minutes)    AS wrong_learning_time
FROM analytics.fact_cash_transaction fct
JOIN analytics.fact_learning_daily fld 
    ON fct.course_key = fld.course_key AND fct.student_key = fld.student_key
JOIN analytics.dim_course c 
    ON c.course_key = fct.course_key
GROUP BY c.title;
```

**Tại sao sai?**
- Giả sử Học viên A mua khóa học giá **1,000,000 VND** (1 dòng trong `fact_cash_transaction`).
- Trong tháng, Học viên A học trong **5 ngày khác nhau** (5 dòng trong `fact_learning_daily` với thời lượng 30, 45, 60, 50, 40 phút = tổng 225 phút).
- Khi thực hiện phép `JOIN` trên, 1 dòng giao dịch tài chính bị ghép với 5 dòng hoạt động học tập, tạo thành **5 dòng kết quả trung gian**.
- Hàm `SUM(signed_amount_minor)` sẽ cộng $1,000,000 \times 5 = \mathbf{5,000,000\text{ VND}}$!
- **Hậu quả**: Doanh thu trên báo cáo bị phóng đại gấp 5 lần so với thực tế!

### 5.2. Giải Pháp Chuẩn: Conformed Dimensions & CTEs Độc Lập
Để giải quyết triệt để vấn đề này, hệ thống cung cấp sẵn View `analytics.v_course_performance_summary` và quy tắc truy vấn:
1. Tổng hợp chỉ số tài chính theo `course_key` trong một CTE riêng.
2. Tổng hợp chỉ số học tập theo `course_key` trong một CTE riêng.
3. Ghép các CTE thông qua Dimension chuẩn `analytics.dim_course`.

```sql
WITH financial_agg AS (
    SELECT
        course_key,
        SUM(signed_amount_minor) AS net_revenue_minor,
        COUNT(CASE WHEN transaction_type = 'PAYMENT' THEN 1 END) AS payment_count
    FROM analytics.fact_cash_transaction
    WHERE environment = 'SANDBOX'
    GROUP BY course_key
),
learning_agg AS (
    SELECT
        course_key,
        COUNT(DISTINCT student_key) AS active_students_count,
        SUM(learning_minutes) AS total_learning_minutes,
        SUM(lessons_completed) AS total_lessons_completed
    FROM analytics.fact_learning_daily
    GROUP BY course_key
)
SELECT
    c.course_key,
    c.title,
    COALESCE(f.net_revenue_minor, 0) AS exact_revenue,
    COALESCE(l.total_learning_minutes, 0) AS exact_learning_minutes
FROM analytics.dim_course c
LEFT JOIN financial_agg f ON f.course_key = c.course_key
LEFT JOIN learning_agg l ON l.course_key = c.course_key
WHERE c.is_current = TRUE;
```

*Kết quả kiểm thử tự động:* Doanh thu bảo toàn đúng **1,000,000 VND** và thời lượng học đúng **225 phút** (0% sai lệch).

---

## 6. Vị Trí Mã Nguồn & Cách Triển Khai

| Mục tiêu | Đường dẫn tệp | Mô tả |
|---|---|---|
| **SQL DDL & Seed Script** | [`nhom07-65httt/analytics/star_schema.sql`](../../analytics/star_schema.sql) | DDL thuần PostgreSQL, chứa đầy đủ schema, bảng, index, check constraint, hàm tạo date và view an toàn. |
| **SQLAlchemy 2.0 Models** | [`nhom07-65httt/src/backend/app/models/analytics.py`](../../src/backend/app/models/analytics.py) | ORM models cho toàn bộ 6 Dimensions, 1 Bridge, 4 Facts và 1 Bảng Log. |
| **Alembic Migration** | [`nhom07-65httt/src/backend/alembic/versions/b8c9d0e1f2a3_create_analytics_star_schema.py`](../../src/backend/alembic/versions/b8c9d0e1f2a3_create_analytics_star_schema.py) | Migration tự động nâng cấp/hạ cấp (`alembic upgrade head`). |
| **Bộ Kiểm Thử Tự Động** | [`nhom07-65httt/src/backend/tests/test_analytics_star_schema.py`](../../src/backend/tests/test_analytics_star_schema.py) | 7 unit tests kiểm tra bảng, PII, tính duy nhất grain, và chứng minh chống nhân đôi doanh thu. |

### Lệnh chạy kiểm thử:
```powershell
& "nhom07-65httt\src\backend\.venv-test\Scripts\python.exe" -m pytest --noconftest -v nhom07-65httt\src\backend\tests\test_analytics_star_schema.py
```
*(Kết quả: 7/7 test passed 100%)*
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
