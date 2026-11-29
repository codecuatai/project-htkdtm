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
