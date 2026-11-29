# Hợp đồng feature AI gợi ý và kiến trúc dữ liệu

> **Trạng thái:** đề xuất kỹ thuật để Tài, Huy và nhóm rà soát; chưa có bằng
> chứng xác nhận đồng thuận. Đây là đặc tả, không khẳng định các ranker,
> registry dataset hay kho `analytics` đã được triển khai trên nhánh này.
>
> **Phạm vi:** nguồn dữ liệu khóa học, payload dùng chung cho M0/M1/M2, cách
> xử lý giá trị thiếu, luồng OLTP/Crawl tới AI và DW. Thiết kế Star Schema chi
> tiết ở [star-schema-design.md](./star-schema-design.md).

## 1. Sự thật đã kiểm tra trong repository

| Thành phần | Hiện có | Chưa có / giới hạn |
|---|---|---|
| Dataset khóa ngoài | `data/pipeline/normalize.py` chuẩn hóa record theo từ điển; `release.py` tạo `courses.jsonl`, `courses.csv` và `metadata.json` trong thư mục release. | `DatasetVersions` không phải bảng OLTP; release chưa nạp database, `db-load` hiện là mô phỏng. Không có UUID version hoặc manifest hash trong metadata. |
| Cổng release | Yêu cầu `course_id`, `source_name`, `source_course_id`, `title`, `canonical_url`, `offer_type`, `quality_status`; thêm `description`, `skills`, `level`; quality status phải `approved_candidate`, không còn `quality_flags`, `duplicate_status=unique`. | `approved_candidate` là cổng chất lượng tự động, **không đồng nghĩa** quyết định duyệt nghiệp vụ của quản trị viên. Metadata `reviewer` không thay thế `approval_status`/audit duyệt. |
| OLTP | Có `courses`, `categories`, `users`, `enrollments`, `payments`, `material_progress`, `lesson_progress`, `quiz_attempts`. | Chưa có model hồ sơ chứa goals, kỹ năng hiện có, ngân sách, thời gian học tuần; chưa có bảng prerequisite hoặc registry recommendation/evaluation. |
| Bộ lọc ứng viên | `candidate_filter.py` có `StudentProfile`, `CourseCandidate`, `filter_candidates()` và kiểm thử. | Chưa có API adapter, feature builder hay ranker M0/M1/M2 trong nhánh này. Hàm bộ lọc không quản lý version dataset hoặc chất lượng snapshot. |
| Vùng phân tích | Chưa có migration/model/schema `analytics` trên nhánh `feature/ai-data-analytics`. | Star Schema bên dưới là thiết kế mục tiêu; không dùng nội dung này làm bằng chứng đã triển khai ETL/DW. |

Nguồn kiểm tra: [từ điển dataset](../../data/data/schema_dictionary.md),
[release pipeline](../../data/pipeline/release.py),
[normalizer](../../data/pipeline/normalize.py),
[Course](../../src/backend/app/models/course.py),
[Payment](../../src/backend/app/models/payment.py),
[Enrollment](../../src/backend/app/models/enrollment.py) và
[candidate filter](../../src/ai/src/recommendations/candidate_filter.py).

## 2. Nguyên tắc giá trị thiếu và kiểm duyệt

- `null` = chưa biết/chưa truy vấn/chưa được cung cấp; `[]` = đã kiểm tra và
  danh sách rỗng; `0` chỉ là giá trị số thực được nguồn xác nhận.
- Chuỗi trắng và sentinel `"NULL"`, `"None"`, `"N/A"` được chuẩn hóa thành
  `null`; trim chuỗi, chuẩn hóa mã enum/tiền tệ; parse số và thời gian có kiểm
  tra, không ép kiểu ngầm.
- Không suy diễn kỹ năng từ `courses.tags`, mức độ từ tiêu đề, workload tuần từ
  tổng thời lượng, popularity từ rating, hoặc trạng thái duyệt từ việc bản ghi
  đã tồn tại.
- Tách `quality_status` (kết quả kiểm tra dữ liệu) khỏi
  `approval_status` (quyết định nghiệp vụ). Ứng viên chỉ được phép vào catalog
  sau khi cả hai điều kiện đáp ứng chính sách đã chốt; không map
  `approved_candidate` thành `approved`.
- Không gửi `users.id`, tên, email, token hoặc dữ liệu hồ sơ thô cho ranker.
  Nếu cần nối telemetry, dùng mã giả danh HMAC do Backend tạo; secret không nằm
  trong payload, log hoặc DW.
- Cùng một request phải cố định `dataset_version`, `model_name` và
  `model_version`; M0/M1/M2 nhận cùng profile đã chuẩn hóa và cùng tập ứng viên
  qua hard filter.

## 3. Hợp đồng đầu vào dùng chung (đề xuất v1)

Envelope JSON bên dưới là **đề xuất để tích hợp**; chưa phải API hiện hành.
`StudentProfile` và `CourseCandidate` là dataclass cho bộ lọc, không phải
schema HTTP và không chứa mọi feature dành cho ranker.

```json
{
  "contract_version": "1.0",
  "request_id": "UUID",
  "dataset_version": "0.1.0",
  "model_name": "M0",
  "model_version": null,
  "top_k": 5,
  "learner_key": null,
  "profile": {
    "goals": null,
    "current_skills": null,
    "target_level": null,
    "max_budget_amount": null,
    "budget_currency": null,
    "available_hours_per_week": null,
    "purchased_course_ids": null,
    "enrolled_course_ids": null,
    "completed_course_ids": null,
    "allowed_offer_types": ["EXTERNAL_REFERENCE"]
  },
  "candidates": [
    {
      "course_id": "udemy:course-slug",
      "source_name": "udemy",
      "source_course_id": "course-slug",
      "offer_type": "EXTERNAL_REFERENCE",
      "approval_status": "approved",
      "quality_status": "approved_candidate",
      "title": "Tên khóa học",
      "canonical_url": "https://www.udemy.com/course/course-slug/",
      "description": "Mô tả đã được kiểm tra.",
      "provider": null,
      "category_ids": null,
      "skills": ["sql"],
      "direct_skills": ["sql"],
      "inferred_skills": null,
      "quality_flags": [],
      "language": "vi",
      "level": "BEGINNER",
      "price_amount": null,
      "price_currency": null,
      "duration_minutes": null,
      "required_hours_per_week": null,
      "popularity_score": null,
      "prerequisite_course_ids": []
    }
  ],
  "course_prerequisites": {
    "udemy:course-slug": []
  }
}
```

The sample is a target-shape example, not a record currently available from the
OLTP database. Its `approval_status: "approved"` is valid only after an audited
business approval source is agreed and implemented; `quality_status` alone does
not authorize a candidate.

### 3.1. Feature hồ sơ và constraint

| Trường | Kiểu chuẩn | Có thể `null`? | Mapping / cách dùng |
|---|---|---:|---|
| `request_id` | UUID | Không | Backend tạo cho một lần xếp hạng; không dùng làm định danh người học. |
| `dataset_version` | string | Không | Lấy từ `metadata.json.dataset_version` của release bất biến; không phải `DatasetVersions.id`. |
| `model_name` | `M0 \| M1 \| M2` | Không | Chọn ranker; adapter phải từ chối giá trị ngoài enum. |
| `model_version` | string | Có | Phiên bản artifact/config thực tế; bắt buộc trước khi đưa kết quả vào đánh giá tái lập. |
| `top_k` | integer `> 0` | Không | Giới hạn số kết quả. |
| `learner_key` | HMAC pseudonym | Có | Chỉ khi cần telemetry/linkage; không phải `users.id`. |
| `profile.goals` | `string[]` | Có | Goal label/ID đã chuẩn hóa; chưa có taxonomy hay nguồn hồ sơ trong OLTP. `null` không khai báo; `[]` đã xác nhận rỗng. |
| `profile.current_skills` | `string[]` | Có | Skill ID chuẩn hóa; phù hợp kiểu `Collection[str]` của `StudentProfile`. Nguồn/proficiency chưa có model persistence. |
| `profile.target_level` | enum cấp độ đã thống nhất | Có | Hiện dataclass là `str \| None`; thiếu dữ liệu phải để `null`. |
| `profile.max_budget_amount` | decimal không âm | Có | `null` thì bỏ riêng lọc ngân sách; không đổi thành `0`. |
| `profile.budget_currency` | ISO 4217 | Có | Bắt buộc nếu có ngân sách; parse tiền bằng `Decimal`. |
| `profile.available_hours_per_week` | decimal không âm | Có | `null` thì bỏ riêng lọc workload; `0` là constraint người học đã khai báo. |
| `profile.purchased_course_ids` | `string[]` | Có | `null` = chưa truy vấn; `[]` = đã truy vấn, không có. Nguồn dự kiến là payment thành công, cần chốt tập trạng thái nghiệp vụ. |
| `profile.enrolled_course_ids` | `string[]` | Có | `null` = chưa truy vấn; `[]` = đã xác nhận rỗng. Nguồn dự kiến `enrollments`; mapping trạng thái phải được thống nhất. |
| `profile.completed_course_ids` | `string[]` | Có | Dự kiến từ `enrollments.status`/`completed_at`; cần xác nhận quy tắc hoàn thành. |
| `profile.allowed_offer_types` | mảng không rỗng `INTERNAL \| EXTERNAL_REFERENCE` | Không | Bắt buộc trong API contract. `filter_candidates` hiện mặc định cho phép cả hai khi field bị bỏ qua; adapter không được dựa vào mặc định đó. |

`StudentProfile` hiện nhận đúng các tên `max_budget_amount`, `budget_currency`,
`available_hours_per_week`, `goals`, `current_skills`, `target_level`,
`purchased_course_ids`, `enrolled_course_ids`, `completed_course_ids`,
`allowed_offer_types`. Dataclass mặc định các giá trị profile là `None`; bộ lọc
sẽ cảnh báo nhiều trường chưa biết nhưng không tự kiểm tra quyền truy cập
dataset hoặc hồ sơ người dùng.

### 3.2. Feature khóa học

| Trường | Kiểu chuẩn | Có thể `null`? | Nguồn / quy tắc |
|---|---|---:|---|
| `course_id` | string ổn định | Không | Nội bộ: UUID `courses.id` dạng string. Crawl: `course_id` chuẩn hóa như `udemy:<source_course_id>`. |
| `source_name` | string | Không | Nội bộ: giá trị nguồn do ETL gán có kiểm soát; Crawl: trường normalized `source_name`. |
| `source_course_id` | string | Có | Từ khóa ngoài; `null` với khóa nội bộ nếu không có ID nguồn. |
| `canonical_url` | URL | Có | Bắt buộc với khóa Crawl đã phát hành; null với khóa nội bộ. Dùng URL canonical, không dùng tham số tracking. |
| `offer_type` | `INTERNAL \| EXTERNAL_REFERENCE` | Không | Nội bộ/Crawl phân loại theo nguồn có cấu hình; không suy từ giá. |
| `approval_status` | enum trạng thái | Không trong catalog eligible | Cần quyết định duyệt nghiệp vụ có nguồn audit. `courses.status` là string và không có mapping enum đã xác nhận; nếu chưa biết thì fail-closed. |
| `quality_status` | `approved_candidate \| needs_review \| rejected` | Có ở staging | Từ pipeline quality gate. Đây không phải trạng thái duyệt nghiệp vụ. |
| `title` | string | Không | `courses.title` hoặc normalized `title`. |
| `provider` | string | Có | Từ `provider` nguồn; không lấy tên/PII giảng viên nếu chưa có chính sách công bố. |
| `description` | string | Có | `courses.description` hoặc release field; không tự tạo nội dung. |
| `category_ids` | `string[]` | Có | Nội bộ qua `courses.category_id`; Crawl labels chỉ map sang taxonomy bằng bảng ánh xạ được duyệt. |
| `skills` | `string[]` | Có | Taxonomy ID đã chuẩn hóa; `null` chưa biết, `[]` đã biết rỗng. Pipeline release hiện loại record không có `skills`. |
| `direct_skills` | `string[]` | Có | Kỹ năng nêu trực tiếp; giữ provenance riêng, không cộng lặp với `skills`. |
| `inferred_skills` | `string[]` | Có | Kết quả suy luận; chỉ dùng theo confidence/review policy đã chốt. |
| `language` | mã ngôn ngữ | Có | `courses.language` hoặc normalized `language`; chỉ giữ giá trị được nguồn xác nhận. |
| `level` | enum chuẩn | Có | `courses.level` hoặc normalized `level`; không suy từ title. |
| `price_amount` | decimal không âm | Có | Nội bộ `courses.price_vnd`; Crawl `price_amount`. Không quy đổi tiền tệ thiếu tỷ giá. |
| `price_currency` | ISO 4217 | Có | `VND` cho `price_vnd`; Crawl từ `price_currency`, có thể null. Bắt buộc khi `price_amount` có giá trị. |
| `duration_minutes` | integer không âm | Có | Crawl nếu thời lượng có thể parse rõ; chưa có trường tổng thời lượng khóa trong `Course`. |
| `required_hours_per_week` | decimal không âm | Có | Chưa có nguồn hiện hành; không tính từ `duration_minutes`. Khi người học đặt giới hạn giờ mà workload null, bộ lọc hiện loại candidate. |
| `popularity_score` | decimal không âm | Có | Chưa có công thức thống nhất. Không tự đồng nhất với `view_count`, `rating` hay `student_count`; null xếp sau trong fallback. |
| `prerequisite_course_ids` | `string[]` | Có | Chưa có bảng quan hệ khóa-tiên quyết; văn bản Crawl `prerequisites` không phải ID. Bộ lọc hiện nhận quan hệ riêng ở `course_prerequisites`. |

`CourseCandidate` hiện chỉ nhận `course_id`, `approval_status`, `offer_type`,
`price_amount`, `price_currency`, `required_hours_per_week`,
`popularity_score`. Các feature văn bản/taxonomy trong bảng trên là phần mở
rộng cần adapter/ranker; không được giả vờ rằng bộ lọc hiện đang tiêu thụ
chúng.

`filter_candidates()` cần một `course_prerequisites` mapping có entry cho từng
candidate: collection rỗng nghĩa là đã xác nhận không có tiên quyết; `None`
hoặc thiếu key bị từ chối là chưa biết. Khi lịch sử người học chưa truy vấn
được, hàm hiện cảnh báo và có thể tiếp tục; API online mục tiêu phải chặn request
nếu chính sách không cho phép dùng lịch sử chưa biết.

### 3.3. Mapping nguồn và gaps cần chốt

| Feature đích | Nguồn đã có | Quy tắc / khoảng trống |
|---|---|---|
| Catalog khóa ngoài | Release `courses.jsonl`: `course_id`, `source_name`, `source_course_id`, `canonical_url`, `title`, `description`, `provider`, `language`, `level`, `skills`, `direct_skills`, `inferred_skills`, `prerequisites`, `duration_minutes`, `price_amount`, `price_currency`, `category`, `subcategory`, `quality_status`, `quality_flags`, `dataset_version`, `source_metadata`. | `dataset_version` chuẩn lấy từ manifest `metadata.json`; không dựa vào row field có thể null. Chỉ allowlist feature; không chuyển toàn bộ `source_metadata` vào model. |
| Dataset release | `metadata.json`: `dataset_version`, `created_at`, `total_records`, `approved_records`, `source_statistics`, `quality_statistics`, `schema_version`, `pipeline_version`, `reviewer`, `collection_limitations`, `release_status`. | Chưa có `manifest_sha256`, `published_at`, actor/decision duyệt chuẩn hoặc database registry. |
| Khóa nội bộ | `courses.id`, `title`, `description`, `price_vnd`, `status`, `level`, `language`, `requirements`, `learning_outcomes`, `tags`, `view_count`, `category_id`. | `price_vnd` map VND. `tags` không phải taxonomy skill. `status` cần bảng mapping do chủ nghiệp vụ xác nhận; không suy `approved` từ `published`. `view_count` là tổng tích lũy, không phải sự kiện/cohort. |
| Danh mục | `courses.category_id -> categories.id`; `categories.name`, `slug`, `parent_id`. | Crawl `category`/`subcategory` là nhãn nguồn; cần crosswalk được duyệt, không join theo tên gần giống. |
| Lịch sử mua | `payments.id`, `student_id`, `course_id`, `payment_status`, `paid_at`, `amount_vnd`, `transaction_id`. | Chỉ đưa vào `purchased_course_ids` theo trạng thái thành công đã chốt; nếu truy vấn lỗi dùng `null`, không biến thành `[]`. Không có bảng refund trong OLTP hiện tại. |
| Enrollment/hoàn thành | `enrollments.id`, `student_id`, `course_id`, `status`, `payment_status`, `progress_percent`, `enrolled_at`, `completed_at`. | Cần chốt tập trạng thái hiệu lực/hoàn thành; không lấy `payment_amount_vnd` làm doanh thu. |
| Hồ sơ người học | Không có model persistence cho goals, current skills, target level, budget, weekly hours trong schema OLTP hiện tại. | Nhận từ intake/profile API sau khi có schema và quyền truy cập; nếu chưa có thì giữ null và phát cảnh báo. |
| Prerequisites | Không có quan hệ course prerequisite trong OLTP; normalized Crawl `prerequisites` là text/array nguồn. | Cần taxonomy/ID mapping có người rà soát trước khi dùng hard filter. |

## 4. Quy ước M0/M1/M2

Đầu vào ở mục 3 là dùng chung; chỉ selector `model_name`/`model_version` thay
đổi giữa các lần chạy. Các mô tả dưới đây là **đề xuất để nhóm xác nhận**, chưa
phải implementation hoặc quyết định cuối:

| Model | Vai trò đề xuất | Feature cần dùng |
|---|---|---|
| M0 | Baseline khớp văn bản TF-IDF | Goal/current-skill labels và `title`, `description`, `skills`; bỏ qua text null/rỗng. |
| M1 | So khớp ngữ nghĩa bằng embedding đa ngữ | Cùng nội dung đầu vào M0, có `model_version` embedding; cache phải gắn dataset version và model version. |
| M2 | Hybrid semantic + coverage kỹ năng + level fit | Các component `S/G/L`; thành phần không tính được giữ null, chuẩn hóa trọng số trên component có dữ liệu hoặc trả trạng thái insufficient-data. |

Nhóm cần chốt chính thức: thuật toán từng M, taxonomy/level crosswalk, score
scale, trọng số M2, quality/approval gate, quy tắc history và phiên bản
artifact. Không báo cáo điểm là xác suất nếu chưa hiệu chỉnh.

## 5. Luồng dữ liệu

```mermaid
flowchart LR
  subgraph Crawl["Crawl và phát hành catalog"]
    WEB["Nguồn công khai<br/>chỉ truy cập khi được cho phép"] --> CR["crawler"]
    CR --> LAND["CSV/JSON + batch"]
    LAND --> PIPE["audit → ingest → normalize → quality checks"]
    PIPE --> REL["release command<br/>releases/{version}/courses.jsonl + metadata.json"]
  end

  subgraph OLTP["PostgreSQL OLTP"]
    COURSE["courses / categories"]
    LEARNER["users / enrollments"]
    PAY["payments"]
    STUDY["progress / quizzes"]
  end

  REL -.-> ADAPTER["Backend feature adapter<br/>cần tích hợp"]
  COURSE -.-> ADAPTER
  LEARNER -.-> ADAPTER
  PAY -.-> ADAPTER
  STUDY -.-> ADAPTER
  ADAPTER -.-> FILTER["candidate_filter.py<br/>đã có độc lập"]
  FILTER -.-> RANK["M0 / M1 / M2 rankers<br/>chưa có"]
  RANK -.-> APP["Response Top-K<br/>ứng dụng"]
  APP -.-> TRACK["Impression / click / enrollment events<br/>cần endpoint + event IDs"]

  COURSE -.-> ETL["ETL batch<br/>mục tiêu"]
  PAY -.-> ETL
  STUDY -.-> ETL
  REL -.-> ETL
  TRACK -.-> ETL
  ETL -.-> DW["PostgreSQL analytics<br/>Star Schema mục tiêu"]
  DW -.-> BI["BI / Superset"]
```

Đường liền là crawler, release pipeline và filter độc lập đã có trong
repository; đường chấm là phần cần tích hợp hoặc chưa có trên nhánh này.
`approved` trong pipeline là quality-pass, không phải quyết định duyệt nghiệp
vụ. `db-load` hiện mô phỏng nên không
được hiểu là dữ liệu đã vào PostgreSQL. Recommender chỉ nhận snapshot đã qua
release gate và profile tối thiểu do Backend cho phép; AI không đọc OLTP hoặc
`analytics` trực tiếp.

## 6. Xác nhận cần có trước khi viết adapter hoặc migration

| Người rà soát | Quyết định cần xác nhận | Trạng thái |
|---|---|---|
| Trần Văn Tài | Mapping trạng thái `courses.status`/duyệt khóa; nguồn và trạng thái payment/enrollment; nguồn profile; policy `allowed_offer_types`. | Chờ xác nhận |
| Phạm Quang Huy | Schema normalized/release, semantics `approved_candidate`, danh sách field Crawl, taxonomy và crosswalk skill/category. | Chờ xác nhận |
| Nguyễn Văn Tiến | Envelope chung, version pinning, input từng M, score scale và privacy/telemetry. | Chờ xác nhận |
| Cả nhóm | Chốt M0/M1/M2, zero/missing-data policy, retention và nghiệm thu. | Chờ xác nhận |

Không ghi “đã thống nhất” cho đến khi các chủ sở hữu phản hồi. Trước khi có
phê duyệt mapping, không tạo API/pipeline/migration dựa trên các phần đang ghi
là đề xuất.

## 7. Bản chốt kỹ thuật đề nghị cho lần tích hợp đầu tiên

Phần này cụ thể hóa các lựa chọn an toàn để nhóm review cùng một contract.
Đây vẫn là **đề nghị**, không phải biên bản đồng thuận hay API đã triển khai.
Nếu chủ sở hữu đổi mapping, tăng `contract_version` và ghi quyết định vào
biên bản trước khi phát hành adapter.

### 7.1. Quy tắc presence, null và validation

| Trường hợp | Ý nghĩa chuẩn | Hành vi adapter/ranker |
|---|---|---|
| Field vắng hoặc `null` | Không có dữ liệu đáng tin cậy / chưa truy vấn được | Giữ unknown; phát warning có mã; không thay bằng 0, chuỗi rỗng hay `[]`. |
| Mảng `[]` | Nguồn đã truy vấn và xác nhận không có phần tử | Xem là tập rỗng đã biết. |
| Số `0` | Giá trị số 0 đã được nguồn xác nhận | Áp dụng như constraint thật; ví dụ ngân sách 0 chỉ chấp nhận khóa miễn phí cùng currency. |
| Chuỗi rỗng / whitespace / sentinel | Dữ liệu không hợp lệ | Chuẩn hóa thành null trước validation. |
| Enum không nhận diện, tiền không có currency, timestamp không parse | Dữ liệu lỗi | Từ chối request/record liên quan; ghi mã lỗi không chứa PII. |

Validation cấp request đề nghị: `request_id` UUID; `contract_version` được hỗ
trợ; `top_k` trong `[1, 100]`; `dataset_version` resolve thành release bất
biến; model thuộc `M0`, `M1`, `M2`; `budget_currency` bắt buộc khi
`max_budget_amount` có giá trị; `course_id` candidate không trùng. Ứng viên
đưa vào ranker cần `approval_status=approved`, offer được phép và prerequisite
mapping đã biết. Đây là contract đề nghị; `filter_candidates()` chưa kiểm tra
toàn bộ envelope và chưa kiểm tra `quality_status`.

### 7.2. Missing-data policy theo model

| Model | Tính điểm khi thiếu feature | Xếp hạng / fallback |
|---|---|---|
| M0 TF-IDF | Bỏ qua document/token rỗng; nếu profile không còn goal/skill text thì không tạo điểm cá nhân hóa. | Fallback deterministic trên cùng pool đã qua hard filter; score null nếu không có tín hiệu. |
| M1 embedding | Không embed null/chuỗi rỗng; cache key gồm dataset version, model/artifact version và normalized content hash. | Thiếu profile text thì fallback an toàn; lỗi model không được bỏ qua hard filter. |
| M2 hybrid | `S`, `G`, `L` nullable độc lập. `G` chỉ tính khi taxonomy/mapping và skills-known; `L` chỉ tính khi target level và course level map được. | Chỉ chuẩn hóa trọng số trên component có dữ liệu nếu còn ít nhất một component; trả `insufficient_data` nếu không có component. Trả availability và warning. |

Không biến missing component thành 0 vì 0 nghĩa là đã so sánh và không phù
hợp. Chỉ trả `score` M2 trên thang `[0,100]` sau khi nhóm chốt công thức;
component không phải xác suất. `popularity_score` không thay thế model score.

### 7.3. Hình dạng response và khả năng tái lập

Response mục tiêu gồm `request_id`, `contract_version`, `dataset_version`,
`model_name`, `model_version`, `status`, `warnings`, `results[]` và
`generated_at`. Mỗi result gồm `course_id`, `rank`, `score` nullable,
`score_components` (`S/G/L`, có thể null), `explanation_codes[]` và
`explanation_evidence[]`. Evidence trỏ tới field/source đã dùng, không chứa
PII hoặc lý do không kiểm chứng được. Đánh giá tái lập cần snapshot/hash của
profile đã loại PII, candidate set version, filter policy version, model
artifact version và evaluation set version.

`dataset_version` hiện là string trong release `metadata.json`. Nếu lưu vào
PostgreSQL, dimension registry giữ version string unique, schema version,
pipeline version, `created_at`, counts và digest; không giả định có UUID
`DatasetVersions.id`. Chỉ tạo registry/migration sau khi duyệt semantics
release và provenance.

### 7.4. Ma trận quyết định nguồn hồ sơ

| Input | Nguồn dự kiến | Trạng thái hiện tại | Ranh giới an toàn |
|---|---|---|---|
| Goals, skill, target level, budget, giờ/tuần | Profile/intake được người học lưu và Backend authorize | Chưa có model persistence xác nhận trong OLTP | Không suy từ hành vi hay tên khóa; chỉ gửi tối thiểu cần thiết. |
| Purchased/enrolled/completed IDs | Payment/enrollment/progress qua Backend | Các bảng nguồn có, semantics trạng thái chưa chốt | Query lỗi trả null + warning; không gửi giao dịch hoặc PII. |
| Candidate catalog ngoài | Release JSONL bất biến sau quality gate | Pipeline file có; database load chưa triển khai | `approved_candidate` không phải business approval; fail closed nếu thiếu quyết định duyệt. |
| Candidate catalog nội bộ | `courses` qua Backend | Bảng có; `status` là string, crosswalk approval chưa xác nhận | Không suy `approved` từ `published`; Backend áp chính sách trước khi gọi AI. |

### 7.5. Điều kiện hoàn tất hạng mục

- Tài xác nhận source/crosswalk course, payment, enrollment, profile và policy
  offer/approval; Huy xác nhận release, taxonomy và quality gate; Tiến xác nhận
  envelope, version pinning, privacy và metric.
- Lưu người xác nhận, ngày, contract version và quyết định; nếu chưa có phản
  hồi, trạng thái vẫn là “đề nghị chờ review”.
- Trước adapter: tạo schema HTTP (không dùng trực tiếp dataclass filter),
  fixtures null/empty/zero, validation enum/currency, cùng candidate pool cho
  M0/M1/M2 và kiểm tra approval gate.
- Trước analytics migration: chốt DDL, key/idempotency, retention, environment
  provenance, quyền đọc, pseudonym secret management và reconciliation queries.

Chỉ khi các điều kiện được ký nhận mới đổi trạng thái sang “đã thống nhất”; việc
push tài liệu lên GitHub tự nó không tạo đồng thuận của các thành viên.
