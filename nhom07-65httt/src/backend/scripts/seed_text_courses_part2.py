"""Text-only textbook courses Part 2 (#36-#40): 5 complete reading courses across
Design Systems & WCAG, Marketing Analytics & Growth, Business Strategy & Canvas,
Stock Investing & Portfolio Management, and Applied Business & Technical English.

10 detailed Vietnamese text lessons per course (50 lessons total) + 50 dedicated per-lesson Quizzes
(150 questions with explanations) + Mindmaps + Assignments.
"""

from __future__ import annotations

from typing import Any

from scripts.seed_text_courses_part1 import _lesson

TEXT_COURSES_PART2: list[dict[str, Any]] = [
    # ─── 36. DESIGN SYSTEMS, UX WRITING & WCAG ACCESSIBILITY ──────────────
    {
        "title": "Hệ thống Thiết kế (Design Systems), UX Writing & Khả năng Tiếp cận (WCAG)",
        "category_name": "Thiết kế",
        "price_vnd": 199000,
        "level": "INTERMEDIATE",
        "language": "vi",
        "thumbnail_video": None,
        "description": (
            "Giáo trình chuyên sâu dạng văn bản giúp Product Designer và Frontend Engineer xây dựng giao diện đồng bộ, "
            "rõ ràng và thân thiện với mọi người dùng. Gồm 10 bài học chi tiết kèm 10 bài Quiz kiểm chứng từng nội dung: "
            "Design Tokens 3 tầng, Atomic Design, UX Writing, chuẩn tiếp cận WCAG 2.2, Heuristic Evaluation và Usability Testing."
        ),
        "requirements": "Biết cơ bản về thiết kế giao diện web/mobile hoặc HTML/CSS.",
        "learning_outcomes": [
            "Xây dựng kiến trúc Design Tokens 3 tầng (Primitive → Semantic → Component) hỗ trợ mượt Light/Dark Mode",
            "Viết micro-copy, nhãn nút và thông báo lỗi rõ ràng, nhân văn giúp giảm ma sát cho người dùng",
            "Đánh giá giao diện theo 10 Heuristic của Jakob Nielsen, đạt chuẩn WCAG 2.2 và tổ chức Usability Testing hiệu quả",
        ],
        "tags": ["Design Systems", "UX Writing", "WCAG", "Accessibility", "Usability"],
        "sections": [
            {
                "title": "Chương 1: Kiến trúc Design System, Tokens & UX Writing (Bài 1–5)",
                "description": "Chuẩn hóa thành phần giao diện và ngôn từ sản phẩm nhất quán.",
                "lessons": [
                    _lesson(
                        "Bài 1: Kiến trúc Design Tokens 3 Tầng (Primitive → Semantic → Component)",
                        "Thiết kế hệ thống biến màu, chữ, khoảng cách mở rộng linh hoạt và hỗ trợ Dark Mode.",
                        [
                            "Phân biệt 3 tầng token: Primitive (`purple-600`), Semantic (`color-primary-bg`) và Component (`button-primary-bg`)",
                            "Hiểu vì sao dùng Semantic Token giúp đổi theme Light/Dark chỉ trong 1 file CSS mà không sửa hàng trăm component",
                        ],
                        """Nếu lập trình viên viết cứng `#9333EA` ở 200 file, khi đổi màu thương hiệu hoặc bật Dark Mode sẽ thành thảm họa bảo trì. **Design Tokens 3 tầng** giải quyết triệt để:
1. **Primitive (Raw):** bảng giá trị thô (`--slate-900`, `--indigo-600`, `--space-4: 16px`).
2. **Semantic (Ngữ nghĩa):** gắn ý định sử dụng (`--surface-elevated`, `--text-muted`, `--border-default`).
3. **Component (Tùy chọn):** tinh chỉnh riêng cho từng thành phần (`--btn-primary-hover`).

Khi chuyển sang Dark Mode, bạn chỉ đổi ánh xạ ở tầng **Semantic** (`--surface-elevated: var(--slate-900)`), toàn bộ ứng dụng tự thích ứng đồng bộ!""",
                        "Không đặt tên Semantic Token theo tên màu vật lý (VD: `--bg-white` sẽ rất vô lý khi chuyển sang Dark Mode!) — hãy đặt theo vai trò (`--bg-surface`, `--text-primary`).",
                        "Design Tokens 3 tầng là ngôn ngữ chung giữa Figma và CSS/Tailwind, bảo đảm nhất quán dài hạn và hỗ trợ đa giao diện sạch sẽ.",
                        "# Bài 1: Design Tokens\n## 3 Tầng\n- Primitive (Giá trị gốc)\n- Semantic (Vai trò ngữ nghĩa)\n- Component (Thành phần)\n## Lợi ích\n- Light/Dark Mode sạch\n- Đồng bộ Figma ↔ Code",
                        [
                            ("Cách đặt tên Semantic Token nào dưới đây là ĐÚNG chuẩn để dễ hỗ trợ cả Light Mode và Dark Mode?", ["`--bg-white` và `--text-black`", "`--bg-surface` và `--text-primary`", "`--color-1` và `--color-2`", "`--hex-ffffff`"], 1, "Đặt tên theo vai trò ngữ nghĩa giúp giá trị thay đổi linh hoạt theo theme mà tên biến vẫn đúng nghĩa."),
                            ("Tầng nào trong kiến trúc Design Tokens 3 tầng ánh xạ mục đích sử dụng (như nền thẻ, chữ phụ, trạng thái lỗi)?", ["Tầng Semantic Token", "Tầng Primitive thô", "Tầng Database", "Tầng DNS"], 0, "Semantic Token đứng giữa bảng màu thô (Primitive) và từng Component cụ thể."),
                            ("Lợi ích lớn nhất của việc dùng chung Design Tokens giữa Figma và Frontend CSS Variables là gì?", ["Đổi màu thương hiệu, khoảng cách hoặc theme ở một nơi giúp đồng bộ toàn bộ sản phẩm không bỏ sót", "Giảm tốc độ tải trang", "Loại bỏ hoàn toàn HTML", "Chỉ dùng được 1 màu duy nhất"], 0, "Single source of truth giảm sai lệch thiết kế ↔ lập trình và tăng tốc độ bảo trì."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 2: Hệ lưới Responsive, Breakpoints & Khoảng cách theo Hệ 8pt Grid",
                        "Tổ chức bố cục co giãn mượt mà từ điện thoại 360px đến màn hình rộng 1440px+.",
                        [
                            "Áp dụng hệ lưới 12 cột trên Desktop, 8 cột trên Tablet và 4 cột trên Mobile",
                            "Dùng bội số của **8px** (và 4px cho chi tiết nhỏ) tạo nhịp điệu thị giác chuyên nghiệp",
                        ],
                        """### Vì sao chọn 8pt Grid?
Phần lớn độ phân giải màn hình hiện đại đều chia hết cho 8 (và 4), giúp hiển thị sắc nét trên màn hình mật độ điểm ảnh cao (Retina 2x/3x) mà không bị mờ nửa pixel.
- **Nhóm liên quan chặt:** `4px`–`8px` (icon + nhãn).
- **Bên trong một thẻ (Card padding):** `16px`–`24px`.
- **Khoảng cách giữa các phần lớn (Section gap):** `32px`–`48px`.

### Chiến lược Mobile-First
Thiết kế cho màn hình nhỏ trước giúp bạn buộc phải chọn ra **nội dung quan trọng nhất**, rồi mở rộng bố cục đa cột ở các mốc `sm (640px)`, `md (768px)`, `lg (1024px)`, `xl (1280px)`.""",
                        "Tránh tạo thanh cuộn ngang ngoài ý muốn trên Mobile (`375px`) do đặt chiều rộng cố định (`w-[500px]`) thay vì `w-full max-w-[500px]`.",
                        "Hệ 8pt Grid + Mobile-First + lưới 4/8/12 cột giúp giao diện gọn gàng, nhất quán trên mọi kích thước màn hình.",
                        "# Bài 2: Grid & Responsive\n## 8pt Grid\n- 4/8px (Nhỏ)\n- 16/24px (Card)\n- 32/48px (Section)\n## Responsive\n- Mobile-First\n- w-full max-w-[...]",
                        [
                            ("Trong hệ thống khoảng cách 8pt Grid, bộ giá trị nào tuân thủ đúng quy chuẩn?", ["5px, 11px, 19px, 37px", "4px, 8px, 16px, 24px, 32px", "3px, 7px, 13px, 29px", "1px, 2px, 3px, 5px"], 1, "Bội số của 8px (cùng 4px cho khoảng cách vi mô) tạo sự đồng đều và sắc nét trên màn hình độ phân giải cao."),
                            ("Tại sao phương pháp thiết kế Mobile-First thường mang lại trải nghiệm tốt hơn?", ["Không gian nhỏ buộc phải ưu tiên nội dung cốt lõi trước, tránh nhồi nhét rồi cắt gọt chắp vá sau", "Vì người dùng không bao giờ dùng laptop", "Vì CSS không chạy trên Desktop", "Để bỏ qua thanh điều hướng"], 0, "Bắt đầu từ ràng buộc chặt giúp phân cấp thông tin sắc nét hơn khi mở rộng lên màn hình lớn."),
                            ("Lớp Tailwind nào an toàn hơn để một hộp thoại không bị tràn ngang màn hình điện thoại?", ["`w-[600px]` cố định", "`w-full max-w-[600px]`", "`min-w-[900px]`", "`w-[1200px]`"], 1, "`w-full max-w-[600px]` cho phép co vừa màn hình nhỏ nhưng không vượt quá 600px trên màn hình lớn."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 3: Phân rã Giao diện theo Atomic Design & Thiết kế API Component Sạch",
                        "Xây dựng thư viện Component tái sử dụng cao mà không rơi vào bẫy 'prop explosion'.",
                        [
                            "Phân tầng **Atoms → Molecules → Organisms → Templates → Pages** theo mô hình Brad Frost",
                            "Thiết kế component linh hoạt bằng Composition (`children`, slots) thay vì nhồi 25 props boolean",
                        ],
                        """### 5 Cấp độ Atomic Design
1. **Atoms:** phần tử nhỏ nhất không tách được nữa (`Button`, `Input`, `Badge`, `Icon`).
2. **Molecules:** nhóm 2–3 Atoms phối hợp thực hiện 1 nhiệm vụ (`SearchBar` = Input + Icon + Button).
3. **Organisms:** khối giao diện hoàn chỉnh (`Header`, `CourseCard`, `AiTutorComposer`).
4. **Templates:** khung bố cục trang chưa có dữ liệu thật (Dashboard Layout).
5. **Pages:** trang hoàn chỉnh gắn dữ liệu thực tế để kiểm thử nội dung dài/ngắn/rỗng.

### Tránh bẫy 'Prop Explosion'
Thay vì tạo `<Card hasIcon hasFooter footerButtonText footerButtonColor ... />` với 20 props khó hiểu, hãy dùng **Compound Components / Slots** (`<Card><CardHeader>...</CardHeader><CardBody>...</CardBody></Card>`).""",
                        "Đừng quên thiết kế đủ **5 trạng thái dữ liệu** cho mọi Organism: *Ideal (đầy đủ), Empty (trống), Loading (skeleton), Error (lỗi có nút thử lại), và Partial/Overflow (tên siêu dài 120 ký tự)*!",
                        "Atomic Design + Composition giúp thư viện UI gọn, dễ mở rộng và không bị vỡ giao diện khi dữ liệu thật dài hoặc rỗng.",
                        "# Bài 3: Atomic Design\n## 5 Cấp độ\n- Atoms → Molecules → Organisms\n- Templates → Pages\n## 5 Trạng thái UI\n- Ideal / Empty / Loading / Error / Overflow",
                        [
                            ("Trong mô hình Atomic Design, một thanh tìm kiếm gồm ô nhập liệu, icon kính lúp và nút tìm thuộc cấp độ nào?", ["Molecule (Phân tử)", "Page", "Database", "Token"], 0, "Molecule là tập hợp nhỏ các Atom (Input, Icon, Button) kết hợp thành một đơn vị chức năng đơn giản."),
                            ("Vì sao nên kiểm thử thiết kế UI với 5 trạng thái (Ideal, Empty, Loading, Error, Overflow) thay vì chỉ vẽ trạng thái đẹp nhất?", ["Vì dữ liệu thực tế thường rất dài, trống hoặc mạng chậm; thiết kế sẵn 5 trạng thái tránh vỡ layout và giúp người dùng không bối rối", "Chỉ để tốn thêm thời gian", "Vì trạng thái Empty không bao giờ xảy ra", "Do trình duyệt yêu cầu"], 0, "Nhiều giao diện đẹp trên mockup bị vỡ ngay khi gặp tên khóa học tiếng Việt dài 2 dòng hoặc danh sách trống."),
                            ("Cách thiết kế React Component nào giúp tránh tình trạng 'Prop Explosion' (nhồi 20–30 props tùy chỉnh)?", ["Sử dụng Composition (`children` / Compound Components) để tách rõ các phần con", "Gộp toàn bộ ứng dụng vào 1 file duy nhất", "Không cho phép truyền props", "Sao chép component ra 20 bản giống nhau"], 0, "Composition cho phép linh hoạt kết hợp cấu trúc bên trong mà API component vẫn tối giản."),
                        ],
                    ),
                    _lesson(
                        "Bài 4: Trạng thái Tương tác (Interactive States) & Phản hồi Vi mô (Micro-interactions)",
                        "Làm giao diện có cảm giác 'sống', phản hồi rõ ràng từng thao tác click, hover, focus.",
                        [
                            "Thiết kế đủ 6 trạng thái tương tác: `Default`, `Hover`, `Focus-Visible`, `Active`, `Disabled`, `Loading`",
                            "Hiểu nguyên tắc phản hồi tức thì (< 100ms) và sử dụng Skeleton Screen thay cho vòng xoay vô hồn",
                        ],
                        """Người dùng cần luôn biết **hệ thống đang ở đâu và đã nhận thao tác hay chưa**:
- **`focus-visible`:** vòng viền rõ nét khi điều hướng bằng phím `Tab` — tuyệt đối không xóa `outline: none` mà không có kiểu focus thay thế!
- **`Loading` trên nút gửi:** vô hiệu hóa nút và hiện spinner nhỏ ngay lúc bấm gửi để chống bấm đúp (double submit).
- **Skeleton Screen vs Spinner:** khi tải danh sách khóa học hoặc bảng BI, khung xương (Skeleton) giữ nguyên bố cục giúp giảm cảm giác chờ đợi và tránh hiện tượng nhảy trang (**Cumulative Layout Shift — CLS**).
- **Optimistic UI:** cập nhật trạng thái ngay (như bấm Tim yêu thích) rồi đồng bộ nền, hoàn tác nếu API lỗi.""",
                        "Hiệu ứng chuyển động (animation) chỉ nên kéo dài `150ms–250ms` để tạo cảm giác mượt mà; hiệu ứng dài 800ms lặp đi lặp lại sẽ làm người dùng chuyên nghiệp thấy chậm chạp.",
                        "Đầy đủ trạng thái tương tác + phản hồi tức thì + Skeleton tránh nhảy bố cục tạo nên cảm giác sản phẩm cao cấp, tin cậy.",
                        "# Bài 4: Micro-interactions\n## 6 Trạng thái\n- Default / Hover / Focus-Visible\n- Active / Disabled / Loading\n## Trải nghiệm mượt\n- Skeleton chống CLS\n- Animation 150–250ms",
                        [
                            ("Tại sao KHÔNG nên viết CSS `*:focus { outline: none; }` mà không có kiểu focus thay thế?", ["Phá hỏng khả năng điều hướng bằng bàn phím của người dùng (người dùng nhấn Tab không biết con trỏ đang đứng ở nút nào)", "Làm hỏng màu chữ", "Tăng tốc độ tải ảnh", "Không ảnh hưởng gì"], 0, "Hãy dùng `:focus-visible` để hiển thị vòng viền rõ khi dùng bàn phím mà vẫn gọn gàng khi bấm chuột."),
                            ("Ưu điểm chính của Skeleton Loading so với một biểu tượng vòng xoay (Spinner) đơn lẻ khi tải danh sách khóa học là gì?", ["Giữ ổn định khung bố cục chống nhảy trang (CLS) và tạo cảm giác tốc độ tải nhanh hơn", "Không cần gọi API", "Tự động dịch ngôn ngữ", "Bỏ qua lỗi mạng"], 0, "Skeleton báo trước hình dáng nội dung sắp hiện ra, giúp mắt người dùng không bị giật cục."),
                            ("Thời lượng chuyển động (transition duration) lý tưởng cho các phản hồi vi mô như hover nút, mở dropdown là bao nhiêu?", ["Khoảng 150ms – 250ms (nhanh, dứt khoát, không gây chờ đợi)", "2.000ms (2 giây)", "5.000ms (5 giây)", "10 giây"], 0, "Hiệu ứng ngắn gọn hỗ trợ định hướng thị giác mà không cản trở thao tác liên tục của người dùng."),
                        ],
                    ),
                    _lesson(
                        "Bài 5: UX Writing — Viết Nhãn Nút, Empty State & Thông báo Lỗi Nhân văn",
                        "Chữ viết trên giao diện là một nửa của UX: ngắn gọn, rõ hành động và không đổ lỗi người dùng.",
                        [
                            "Viết nhãn nút bằng **Động từ + Đối tượng cụ thể** thay vì chữ mơ hồ `OK / Đồng ý / Xác nhận`",
                            "Viết thông báo lỗi theo công thức **3 phần**: Chuyện gì xảy ra + Tại sao + Cách khắc phục ngay",
                        ],
                        """### So sánh Micro-copy Kém vs Tốt
- **Nút xóa khóa học:** thay vì `Có / Không`, hãy viết **`Xóa khóa học`** và **`Giữ lại`** — người dùng đọc lướt 1 giây biết ngay hậu quả!
- **Thông báo lỗi:** thay vì *"Error 400: Invalid input"*, hãy viết *"Email chưa đúng định dạng (ví dụ: ten@gmail.com). Vui lòng kiểm tra lại."*
- **Empty State hữu ích:** thay vì màn hình trắng ghi *"Không có dữ liệu"*, hãy giải thích ngắn gọn + đặt **1 nút hành động tiếp theo** (*"Bạn chưa lưu khóa học nào. Khám phá 40 khóa học nổi bật ngay →"*).
- **Tránh lặp thừa:** không lặp cùng một tiêu đề bài học ở 3–4 chỗ trên cùng một khung nhỏ (như bài học thực tế khi tối ưu khung Gia sư AI!).""",
                        "Không dùng từ ngữ kỹ thuật nội bộ (null pointer, JWT expired, HTTP 503) hoặc giọng điệu đổ lỗi (*'Bạn đã nhập sai!'*) khi giao tiếp với người dùng cuối.",
                        "UX Writing tốt rút ngắn thời gian hiểu giao diện: rõ ràng (Clear), súc tích (Concise) và hữu ích (Useful).",
                        "# Bài 5: UX Writing\n## 3 Tiêu chí\n- Clear (Rõ ràng)\n- Concise (Súc tích)\n- Useful (Hữu ích)\n## Mẫu chuẩn\n- Nút: Động từ + Đối tượng\n- Lỗi: Gì + Sao + Cách sửa",
                        [
                            ("Trong hộp thoại xác nhận xóa vĩnh viễn một bài học, cặp nhãn nút nào đạt chuẩn UX Writing tốt nhất?", ["`OK` và `Cancel`", "`Xóa bài học` và `Giữ lại`", "`Tiếp tục` và `Quay lại`", "`Đúng` và `Sai`"], 1, "Nhãn nêu rõ hành động cụ thể giúp người dùng không bấm nhầm khi đọc lướt."),
                            ("Một thông báo lỗi giao diện tốt nên bao gồm những thông tin nào?", ["Chỉ mã lỗi kỹ thuật `ERR_500_NULL`", "Mô tả dễ hiểu điều vừa xảy ra và hướng dẫn rõ cách người dùng khắc phục bước tiếp theo", "Đổ lỗi cho người dùng đã thao tác sai", "Để trống không thông báo gì"], 1, "Thông báo lỗi tốt giúp người dùng tự giải quyết vấn đề ngay thay vì bỏ cuộc."),
                            ("Empty State (trạng thái danh sách trống) nên được thiết kế như thế nào để tăng trải nghiệm?", ["Giải thích ngắn gọn vì sao đang trống kèm một nút CTA rõ ràng dẫn người dùng thực hiện hành động đầu tiên", "Hiển thị màn hình trắng hoàn toàn", "Hiển thị lỗi 404 màu đỏ", "Tự động đăng xuất người dùng"], 0, "Empty State là cơ hội hướng dẫn (onboarding) tự nhiên nhất cho người dùng mới."),
                        ],
                    ),
                ],
            },
            {
                "title": "Chương 2: Tiếp cận WCAG, Kiến trúc Thông tin & Kiểm thử UX (Bài 6–10)",
                "description": "Đảm bảo sản phẩm tiếp cận được với mọi người và kiểm chứng bằng dữ liệu người dùng thật.",
                "lessons": [
                    _lesson(
                        "Bài 6: Khả năng Tiếp cận WCAG 2.2 — Tương phản Màu, Bàn phím & Screen Reader",
                        "Thiết kế bao trùm (Inclusive Design) đạt chuẩn quốc tế WCAG 2.2 AA.",
                        [
                            "Nắm 4 nguyên lý **POUR** (Perceivable, Operable, Understandable, Robust) và tỷ lệ tương phản **4.5:1**",
                            "Áp dụng Semantic HTML (`<button>`, `<nav>`, `<main>`), thuộc tính `aria-label` và điều hướng bàn phím đầy đủ",
                        ],
                        """### 4 Quy tắc WCAG 2.2 AA dễ áp dụng nhất ngay hôm nay
1. **Độ tương phản màu:** văn bản thường đạt tối thiểu **4.5:1** (chữ lớn ≥ 18pt đạt **3:1**). Tránh đặt chữ xám nhạt trên nền trắng.
2. **Không chỉ dùng màu sắc để truyền đạt thông tin:** trạng thái lỗi/thành công phải kèm **icon hoặc văn bản** để người mù màu vẫn nhận biết chính xác.
3. **Thao tác trọn vẹn bằng bàn phím:** mọi nút, modal, dropdown mở/đóng được bằng `Tab`, `Enter`, `Space`, `Esc` và bẫy focus trong dialog.
4. **Semantic HTML & Alt Text:** dùng `<button>` cho hành động (không dùng `<div onClick>`), gắn `alt` mô tả ý nghĩa cho ảnh thông tin và `alt=""` cho ảnh trang trí.""",
                        "Khả năng tiếp cận không chỉ dành cho người khuyết tật vĩnh viễn — nó giúp ích cho tất cả mọi người (xem điện thoại ngoài nắng chói, dùng web bằng 1 tay, gõ phím nhanh).",
                        "Tương phản ≥ 4.5:1 + không chỉ dựa vào màu + Semantic HTML + điều hướng phím tắt là 4 trụ cột thực tế nhất của WCAG 2.2 AA.",
                        "# Bài 6: WCAG 2.2 AA\n## POUR\n- Perceivable & Operable\n- Understandable & Robust\n## Thực hành\n- Contrast ≥ 4.5:1\n- Không chỉ dựa vào màu\n- Keyboard + Semantic HTML",
                        [
                            ("Theo chuẩn WCAG 2.2 mức AA, tỷ lệ tương phản tối thiểu giữa văn bản kích thước thông thường và màu nền là bao nhiêu?", ["1.5 : 1", "4.5 : 1", "2.0 : 1", "Không có yêu cầu"], 1, "Tỷ lệ 4.5:1 đảm bảo văn bản dễ đọc với người thị lực kém hoặc khi xem màn hình ở môi trường sáng mạnh."),
                            ("Vì sao trạng thái lỗi của ô nhập liệu không nên CHỈ đổi màu viền sang đỏ mà cần thêm icon và dòng chữ giải thích?", ["Người dùng bị mù màu đỏ–xanh hoặc dùng trình đọc màn hình sẽ không nhận biết được lỗi nếu chỉ có tín hiệu màu sắc", "Vì màu đỏ không hiển thị trên Chrome", "Để làm biểu mẫu dài gấp 3 lần", "Không có lý do nào"], 0, "Kết hợp màu + biểu tượng + văn bản đảm bảo mọi đối tượng người dùng đều nắm bắt thông tin."),
                            ("Thẻ HTML nào đúng chuẩn ngữ nghĩa và tự hỗ trợ điều hướng bàn phím tốt nhất cho hành động mở hộp thoại?", ["`<div onClick={...}>`", "`<span onClick={...}>`", "`<button type=\"button\" onClick={...}>`", "`<p onClick={...}>`"], 2, "Thẻ `<button>` tự động hỗ trợ phím Tab, Enter/Space và được Screen Reader đọc đúng vai trò nút bấm."),
                        ],
                    ),
                    _lesson(
                        "Bài 7: Kiến trúc Thông tin (IA), Điều hướng & Kỹ thuật Card Sorting",
                        "Tổ chức menu, danh mục và phân cấp trang giúp người dùng tìm thấy mọi thứ trong tối đa 3 cú nhấp.",
                        [
                            "Hiểu 4 hệ thống của IA: Tổ chức (Organization), Nhãn (Labeling), Điều hướng (Navigation) và Tìm kiếm (Search)",
                            "Ứng dụng **Card Sorting** và **Tree Testing** để cấu trúc danh mục đúng mô hình tâm trí người dùng",
                        ],
                        """### Mô hình tâm trí (Mental Model)
Đội kỹ thuật thường tổ chức menu theo cấu trúc phòng ban hoặc bảng DB nội bộ, nhưng người dùng tìm kiếm theo **mục tiêu của họ** (*Khám phá khóa học → Lộ trình cá nhân → Khóa của tôi → Luyện tập*).

### 2 Kỹ thuật kiểm chứng IA cực kỳ hiệu quả
- **Card Sorting (Phân loại thẻ):** đưa người dùng 30 thẻ tính năng/chủ đề và xem họ tự gom nhóm & đặt tên nhóm như thế nào (Open Card Sorting) hoặc xếp vào nhóm có sẵn (Closed Card Sorting).
- **Tree Testing:** kiểm tra xem người dùng có tìm đúng tính năng trong cây menu thuần văn bản hay không trước khi vẽ giao diện đẹp — phát hiện ngay nhãn menu mơ hồ!""",
                        "Giữ thanh điều hướng chính gọn trong **5–7 mục cấp 1** (định luật Hick — quá nhiều lựa chọn làm tăng mạnh thời gian ra quyết định) và luôn hiển thị trạng thái trang hiện tại (*Active state / Breadcrumb*).",
                        "IA tốt khiến giao diện trở nên 'hiển nhiên' — người dùng biết ngay mình đang ở đâu và bấm vào đâu tiếp theo mà không cần đọc hướng dẫn.",
                        "# Bài 7: Information Architecture\n## 4 Trụ cột\n- Organization & Labeling\n- Navigation & Search\n## Kiểm chứng\n- Card Sorting\n- Tree Testing & Breadcrumbs",
                        [
                            ("Kỹ thuật 'Open Card Sorting' trong thiết kế Kiến trúc Thông tin giúp ích gì nhất?", ["Khám phá mô hình tâm trí tự nhiên của người dùng: họ gom các nội dung nào chung nhóm và gọi tên nhóm đó ra sao", "Đo tốc độ truy vấn SQL", "Chọn mã màu Hex", "Viết Unit Test"], 0, "Open Card Sorting giúp cấu trúc danh mục khớp cách nghĩ của khách hàng thay vì suy đoán nội bộ."),
                            ("Theo Định luật Hick (Hick's Law), việc nhồi 20 mục menu đồng cấp vào thanh điều hướng chính sẽ gây hậu quả gì?", ["Tăng đáng kể thời gian quyết định và tải nhận thức của người dùng, làm họ khó tìm mục cần thiết", "Giúp người dùng bấm nhanh gấp đôi", "Giảm kích thước màn hình", "Tự động tăng chuyển đổi"], 0, "Gom nhóm hợp lý thành 5–7 mục rõ ràng giúp quét mắt nhanh và dễ ghi nhớ hơn."),
                            ("Breadcrumb (đường dẫn phân cấp `Khóa học > Lập trình > Bài 3`) mang lại lợi ích chính nào?", ["Cho người dùng biết chính xác vị trí hiện tại trong cấu trúc trang và quay ngược lên cấp cha chỉ bằng 1 cú nhấp", "Thay thế nút đăng nhập", "Tăng giá khóa học", "Ẩn tiêu đề bài học"], 0, "Breadcrumb đặc biệt hữu ích với các hệ thống có cấu trúc nhiều tầng như LMS và thương mại điện tử."),
                        ],
                    ),
                    _lesson(
                        "Bài 8: Đánh giá Heuristic (10 Nguyên tắc Khả dụng của Jakob Nielsen)",
                        "Bộ khung kiểm tra nhanh giúp phát hiện 70% lỗi UX nghiêm trọng trước cả khi đưa ra người dùng thật.",
                        [
                            "Áp dụng 10 Heuristic kinh điển của Nielsen vào kiểm toán giao diện web thực tế",
                            "Chấm mức độ nghiêm trọng lỗi UX (0–4) để ưu tiên sửa các điểm nghẽn lớn nhất trước",
                        ],
                        """### 6 Nguyên tắc hay vi phạm nhất trong sản phẩm số
1. **Visibility of System Status:** luôn cho biết trạng thái (đang lưu, tiến độ 40%, gửi thành công).
2. **Consistency & Standards:** cùng một biểu tượng/màu sắc phải mang cùng một ý nghĩa xuyên suốt mọi trang.
3. **Error Prevention:** ngăn lỗi trước khi xảy ra (chặn ngày kết thúc < ngày bắt đầu, cảnh báo trước khi xóa) tốt hơn là báo lỗi sau!
4. **Recognition Rather Than Recall:** hiển thị gợi ý, lịch sử tìm kiếm, tùy chọn rõ ràng thay vì bắt người dùng nhớ mã lệnh.
5. **Aesthetic & Minimalist Design:** mỗi yếu tố thừa trên màn hình đều cạnh tranh sự chú ý với nội dung chính.
6. **User Control & Freedom:** luôn có "lối thoát khẩn cấp" rõ ràng (`Hủy`, `Hoàn tác`, `Esc` đóng modal).""",
                        "Heuristic Evaluation nên do 2–3 người đánh giá độc lập rồi tổng hợp lại — một người đơn lẻ thường chỉ tìm thấy khoảng 35% vấn đề khả dụng.",
                        "10 Heuristic của Nielsen là bộ checklist vàng để tự kiểm toán mọi màn hình mới trước khi bàn giao hoặc phát hành.",
                        "# Bài 8: Nielsen Heuristics\n## Trọng tâm\n- System Status Visibility\n- Error Prevention\n- Recognition > Recall\n- Minimalism & User Control",
                        [
                            ("Nguyên tắc 'Error Prevention' (Phòng ngừa lỗi) của Jakob Nielsen khuyến khích giải pháp nào?", ["Thiết kế giao diện chặn sẵn thao tác nhầm (VD: vô hiệu hóa nút Gửi khi trống, yêu cầu xác nhận khi xóa) thay vì chỉ báo lỗi sau khi đã xảy ra", "Hiển thị thông báo lỗi dài 3 trang sau khi dữ liệu đã bị xóa mất", "Tắt toàn bộ kiểm tra đầu vào", "Ẩn nút Hủy"], 0, "Ngăn ngừa lỗi từ đầu tiết kiệm rất nhiều ức chế và công sức khắc phục cho người dùng."),
                            ("Nguyên tắc 'Recognition Rather Than Recall' (Nhận diện thay vì phải ghi nhớ) được thể hiện qua ví dụ nào?", ["Hiển thị sẵn 4 câu hỏi gợi ý và tên bài học ngay trong khung Gia sư AI thay vì bắt sinh viên tự nhớ cú pháp câu lệnh", "Bắt người dùng tự nhớ mã UUID 36 ký tự của khóa học để gõ vào ô tìm kiếm", "Ẩn toàn bộ nhãn menu", "Xóa lịch sử học tập"], 0, "Con người nhận diện thông tin hiển thị sẵn nhanh và chính xác hơn nhiều so với phải lục lại trí nhớ."),
                            ("Nguyên tắc 'Aesthetic and Minimalist Design' KHÔNG có nghĩa là xóa hết tính năng, mà có nghĩa là gì?", ["Loại bỏ các yếu tố dư thừa, lặp lại không phục vụ mục tiêu chính của màn hình để giảm nhiễu thị giác", "Chỉ dùng màu trắng và xóa hết văn bản", "Xóa bỏ thanh điều hướng", "Bỏ hết nút hành động"], 0, "Mỗi khối thông tin dư thừa đều làm giảm độ nổi bật của các thông tin quan trọng thực sự."),
                        ],
                    ),
                    _lesson(
                        "Bài 9: Thiết kế Biểu mẫu (Forms) & Luồng Đăng ký/Thanh toán Chuyển đổi Cao",
                        "Loại bỏ mọi ma sát ở nơi quan trọng nhất quyết định tỷ lệ đăng ký và doanh thu.",
                        [
                            "Áp dụng bố cục biểu mẫu 1 cột, nhãn đặt phía trên ô nhập (Top-aligned Label) và kiểm tra lỗi đúng lúc",
                            "Giảm số trường bắt buộc xuống tối thiểu và thiết kế luồng thanh toán nhiều bước minh bạch",
                        ],
                        """### 5 Quy tắc vàng thiết kế Biểu mẫu chuyển đổi cao
1. **Bố cục 1 cột duy nhất:** mắt quét thẳng từ trên xuống nhanh hơn và ít bỏ sót trường hơn bố cục 2 cột zigzag.
2. **Nhãn cố định phía trên ô nhập:** không bao giờ dùng `placeholder` thay cho `<label>` — khi người dùng vừa gõ chữ đầu tiên, placeholder biến mất khiến họ quên mất ô này đòi thông tin gì!
3. **Reward Early, Punish Late (Validation đúng thời điểm):** không báo lỗi đỏ lòm ngay lúc người dùng mới gõ ký tự đầu tiên; chỉ kiểm tra khi rời khỏi ô (`onBlur`) và xóa lỗi ngay lập tức khi họ sửa đúng (`onChange`).
4. **Cắt bỏ mọi trường không thực sự cần thiết:** mỗi trường bắt buộc thừa làm rớt thêm 5–10% tỷ lệ hoàn thành đăng ký.
5. **Tóm tắt rõ ràng lúc thanh toán:** hiện rõ khóa học, giảm giá, tổng tiền cuối và dấu hiệu bảo mật ngay cạnh nút thanh toán.""",
                        "Hỗ trợ đầy đủ thuộc tính `autocomplete` (`email`, `current-password`, `name`) và đúng `inputMode` (`numeric`, `email`) để người dùng di động nhập liệu nhanh gấp đôi.",
                        "Form 1 cột + Label rõ phía trên + Validation nhân văn + tối giản số trường là bí quyết nâng tỷ lệ chuyển đổi trực tiếp.",
                        "# Bài 9: High-Converting Forms\n## Bố cục\n- 1 cột thẳng hàng\n- Label phía trên (không thay bằng placeholder)\n## Validation\n- Báo lỗi lúc onBlur\n- Xóa lỗi ngay khi sửa đúng",
                        [
                            ("Tại sao KHÔNG nên dùng thuộc tính `placeholder` thay thế hoàn toàn cho thẻ `<label>` của ô nhập liệu?", ["Placeholder biến mất ngay khi người dùng bắt đầu gõ, làm họ quên ngữ cảnh của ô và gây khó khăn cho Screen Reader", "Placeholder không hiển thị được tiếng Việt", "Placeholder làm chậm server", "Thẻ label bị cấm trong HTML5"], 0, "Label cố định phía trên giúp người dùng rà soát lại thông tin đã nhập nhanh và chính xác."),
                            ("Nguyên tắc 'Reward Early, Punish Late' trong kiểm tra hợp lệ biểu mẫu (Form Validation) nghĩa là gì?", ["Không báo lỗi quá sớm khi người dùng đang gõ dở (chờ onBlur/submit), nhưng xóa cảnh báo lỗi ngay lập tức khi họ vừa sửa đúng", "Báo lỗi đỏ ngay khi vừa mở trang chưa gõ gì", "Không bao giờ báo lỗi dù nhập sai", "Chỉ báo lỗi qua email sau 24 giờ"], 0, "Tránh làm người dùng khó chịu vì cảnh báo đỏ liên tục khi đang nhập bình thường."),
                            ("Trong biểu mẫu đăng ký/thanh toán dài, bố cục nào giúp người dùng quét mắt nhanh và ít bỏ sót nhất?", ["Bố cục 1 cột dọc rõ ràng (chỉ gom cùng dòng các cặp siêu ngắn như Họ + Tên)", "Bố cục 4 cột xen kẽ ngẫu nhiên", "Đặt tất cả ô nhập trên 1 hàng ngang", "Ẩn nhãn ô nhập"], 0, "Đường quét mắt chữ I thẳng đứng theo 1 cột giảm gánh nặng thị giác và tăng tỷ lệ hoàn tất."),
                        ],
                    ),
                    _lesson(
                        "Bài 10: Kiểm thử Khả dụng (Usability Testing) & Đo lường UX bằng Chỉ số thực",
                        "Quan sát 5 người dùng thật thao tác để phát hiện những lỗi mà cả đội sản phẩm không bao giờ tự thấy.",
                        [
                            "Tổ chức buổi **Usability Test với 5 người dùng** (Think-Aloud Protocol) không dẫn dắt câu trả lời",
                            "Đo lường chất lượng UX định lượng bằng **Task Success Rate**, **Time-on-Task** và **SUS (System Usability Scale)**",
                        ],
                        """### Quy tắc '5 người dùng' của Nielsen Norman Group
Kiểm thử định tính chỉ với **5 người dùng đại diện** đã đủ phát hiện khoảng **80–85% lỗi khả dụng nghiêm trọng** của một luồng tính năng — nhanh và rẻ hơn nhiều so với chờ sau khi ra mắt mới sửa!

### Cách đặt kịch bản Test chuẩn (Không dẫn dắt!)
- **Kém (dẫn dắt):** *"Hãy bấm vào nút màu tím góc phải để mở Gia sư AI."*
- **Tốt (giao mục tiêu thực tế):** *"Bạn đang đọc Bài 3 nhưng chưa hiểu rõ khái niệm Thiên kiến Xác nhận. Hãy tìm cách nhờ hệ thống giải thích dễ hiểu hơn."*
- Hãy **im lặng quan sát** (khuyến khích họ nói thành lời suy nghĩ — *Think-Aloud*), ghi lại điểm họ chần chừ hoặc bấm nhầm, tuyệt đối không bào chữa cho thiết kế của mình!

### Chỉ số đo UX định lượng
- **Task Success Rate (%):** tỷ lệ hoàn thành đúng nhiệm vụ không cần trợ giúp.
- **Time-on-Task:** thời gian hoàn thành thao tác chính.
- **SUS Score (0–100):** thang đo 10 câu chuẩn quốc tế (điểm ≥ 68 là trên trung bình, ≥ 80 là xuất sắc).""",
                        "Sự khác biệt giữa lời nói (*'Giao diện này đẹp lắm!'*) và hành vi thực tế (*mất 40 giây vẫn không tìm thấy nút làm Quiz*) rất lớn — luôn tin vào **hành vi quan sát được** hơn lời khen lịch sự!",
                        "5 buổi Usability Test không dẫn dắt + đo Task Success Rate & SUS giúp đội ngũ sửa đúng điểm đau thực sự trước khi tốn công lập trình lại.",
                        "# Bài 10: Usability Testing\n## Thực thi\n- 5 người dùng đại diện (~85% lỗi)\n- Giao mục tiêu, không dẫn dắt\n- Think-Aloud Protocol\n## Đo lường\n- Task Success Rate & Time-on-Task\n- SUS Score (≥ 80 xuất sắc)",
                        [
                            ("Theo nghiên cứu của Nielsen Norman Group, kiểm thử khả dụng định tính với khoảng bao nhiêu người dùng đại diện đã đủ phát hiện phần lớn (~80–85%) lỗi UX nghiêm trọng?", ["Khoảng 5 người dùng", "Ít nhất 50.000 người dùng", "Chỉ cần lập trình viên tự thử 1 lần", "1.000 người cho mỗi nút bấm"], 0, "Sau người thứ 5, các lỗi lớn bắt đầu lặp lại rất nhiều; tốt hơn nên sửa lỗi rồi test vòng mới với 5 người tiếp theo."),
                            ("Lỗi nghiêm trọng nhất người điều phối cần tránh khi chạy buổi Usability Testing là gì?", ["Gợi ý trực tiếp vị trí nút bấm hoặc giải thích bào chữa cho thiết kế khi người dùng đang lúng túng", "Ghi chép lại những chỗ người dùng dừng lại suy nghĩ", "Khuyến khích người dùng nói ra suy nghĩ (Think-Aloud)", "Giao tình huống sát thực tế"], 0, "Sự lúng túng của người dùng chính là dữ liệu quý giá nhất chỉ ra lỗi của thiết kế."),
                            ("Thang đo chuẩn quốc tế SUS (System Usability Scale) có ngưỡng điểm nào thường được xem là mức khả dụng trên trung bình?", ["Từ 68 điểm trở lên trên thang 100", "Từ 10 điểm trở lên", "Chỉ tính điểm âm", "Không có thang điểm"], 0, "Điểm SUS trung bình ngành là ~68; điểm trên 80 thể hiện trải nghiệm rất tốt và mượt mà."),
                        ],
                    ),
                ],
            },
        ],
        "assignment": {
            "title": "Bài tập tổng hợp: Kiểm toán UX Heuristic & Bảng Design Tokens cho Trang Học bài",
            "description": "Áp dụng Design Tokens, WCAG 2.2 và 10 Heuristic để kiểm toán và đề xuất cải tiến trang học tập LMS.",
            "instructions": (
                "1. Thiết kế bảng Semantic Design Tokens (tối thiểu 10 token) hỗ trợ cả Light Mode và Dark Mode đảm bảo độ tương phản ≥ 4.5:1.\n"
                "2. Thực hiện Heuristic Evaluation trên 1 màn hình bất kỳ (VD: Trang Học bài hoặc Trang Thanh toán), chỉ ra 4 điểm cần cải thiện theo nguyên tắc Nielsen và viết lại 3 mẫu UX Writing (nhãn nút, lỗi, empty state).\n"
                "3. Viết kịch bản Usability Testing gồm 3 nhiệm vụ không dẫn dắt cho 5 sinh viên."
            ),
        },
    },
    # ─── 37. MARKETING ANALYTICS, GROWTH FUNNEL & RETENTION ───────────────
    {
        "title": "Phân tích Marketing Số (Marketing Analytics), Phễu Tăng trưởng & Giữ chân",
        "category_name": "Marketing",
        "price_vnd": 199000,
        "level": "INTERMEDIATE",
        "language": "vi",
        "thumbnail_video": None,
        "description": (
            "Làm chủ tư duy tăng trưởng dựa trên dữ liệu (Data-Driven Growth) qua 10 bài đọc hệ thống kèm 10 bài Quiz kiểm chứng. "
            "Học viên nắm vững phễu AARRR, các mô hình phân bổ kênh (Attribution), đơn vị kinh tế CAC/LTV, phân tích Cohort giữ chân, "
            "UTM Tracking, tối ưu chuyển đổi CRO, thử nghiệm A/B, Email Lifecycle và phân khúc khách hàng RFM."
        ),
        "requirements": "Hiểu cơ bản về Digital Marketing và phép tính tỷ lệ phần trăm/Excel.",
        "learning_outcomes": [
            "Đo lường và chẩn đoán điểm rò rỉ trên toàn bộ phễu tăng trưởng AARRR từ thu hút đến giới thiệu",
            "Tính toán chính xác CAC, LTV, tỷ lệ LTV/CAC, Payback Period và đọc biểu đồ Cohort Retention",
            "Triển khai chuẩn gắn thẻ UTM, phân khúc khách hàng RFM và tối ưu tỷ lệ chuyển đổi (CRO) khoa học",
        ],
        "tags": ["Marketing Analytics", "Growth", "AARRR", "CAC LTV", "Cohort", "RFM", "CRO"],
        "sections": [
            {
                "title": "Chương 1: Phễu AARRR, Kinh tế Khách hàng & Đo lường (Bài 1–5)",
                "description": "Xây dựng hệ thống chỉ số đo lường hiệu quả Marketing chuẩn xác.",
                "lessons": [
                    _lesson(
                        "Bài 1: Phễu Tăng trưởng AARRR (Pirate Metrics) & Chỉ số Sao Bắc Đẩu (North Star)",
                        "Nhìn xuyên suốt hành trình khách hàng thay vì chỉ chạy theo lượt thích/lượt xem ảo.",
                        [
                            "Nắm 5 tầng AARRR: **Acquisition, Activation, Retention, Revenue, Referral**",
                            "Phân biệt **Vanity Metrics** (chỉ số phù phiếm) với **North Star Metric** gắn chặt giá trị thực",
                        ],
                        """Nhiều đội Marketing đổ ngân sách lớn vào quảng cáo kéo traffic (**Acquisition**) nhưng quên mất 80% người dùng đăng ký xong không bao giờ học bài đầu tiên (**Activation** bị thủng!).

### 5 Tầng AARRR áp dụng cho nền tảng EdTech
1. **Acquisition (Thu hút):** khách truy cập từ SEO, Facebook, YouTube, giới thiệu.
2. **Activation (Kích hoạt — 'Aha! Moment'):** sinh viên hoàn thành hồ sơ năng lực và học xong bài học/quiz đầu tiên.
3. **Retention (Giữ chân):** tỷ lệ học viên quay lại học ở tuần 2, tuần 4, tháng 2.
4. **Revenue (Doanh thu):** chuyển đổi xem khóa học → thanh toán thành công (D2 BI Dashboard!).
5. **Referral (Giới thiệu):** học viên hài lòng rủ bạn bè đăng ký.""",
                        "Đừng bao giờ rót thêm tiền chạy quảng cáo (Acquisition) khi tầng Retention đang rơi thẳng về 0% — đó là 'đổ nước vào cái xô thủng đáy'!",
                        "AARRR giúp định vị đúng tầng đang nghẽn nhất; ưu tiên vá Activation và Retention trước khi mở rộng chi tiêu Acquisition.",
                        "# Bài 1: AARRR & North Star\n## 5 Tầng\n- Acquisition → Activation\n- Retention → Revenue → Referral\n## Trọng tâm\n- Tránh Vanity Metrics\n- Vá xô thủng trước khi scale Ads",
                        [
                            ("Hành động nào dưới đây phản ánh đúng tầng 'Activation' (Aha! Moment) trên một nền tảng học trực tuyến?", ["Người dùng nhìn thấy quảng cáo trên Facebook", "Học viên đăng ký xong, chọn được khóa học phù hợp và hoàn thành bài học hoặc Quiz đầu tiên", "Trang web có 100.000 lượt hiển thị banner nhưng không ai bấm", "Chưa ai đăng ký"], 1, "Activation là khoảnh khắc người dùng lần đầu cảm nhận trực tiếp giá trị cốt lõi của sản phẩm."),
                            ("Vì sao nên tối ưu tầng Retention (giữ chân) trước khi tăng mạnh ngân sách quảng cáo Acquisition?", ["Nếu người dùng vào rồi bỏ đi ngay, tăng ngân sách quảng cáo chỉ làm đốt tiền nhanh hơn vào 'chiếc xô thủng đáy'", "Vì quảng cáo không cần khách hàng", "Vì Retention không đo được", "Do quy định của trình duyệt"], 0, "Retention tốt khuếch đại hiệu quả của mọi đồng chi cho Acquisition về lâu dài."),
                            ("Chỉ số nào sau đây thường được xem là 'Vanity Metric' (chỉ số phù phiếm) nếu đứng đơn lẻ?", ["Tổng số lượt xem trang lũy kế từ ngày mở web không phân tách người quay lại hay chuyển đổi", "Tỷ lệ chuyển đổi xem sang mua 7 ngày", "Tỷ lệ giữ chân Cohort tuần 4", "Tỷ lệ LTV / CAC"], 0, "Tổng lượt xem lũy kế luôn chỉ tăng lên theo thời gian, không giúp ra quyết định hành động cụ thể."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 2: Kinh tế Đơn vị Marketing — CAC, LTV, Tỷ lệ LTV/CAC & Thời gian Hoàn vốn",
                        "Chứng minh hiệu quả sinh lời thực sự của từng kênh Marketing bằng con số tài chính.",
                        [
                            "Tính đúng **CAC** (Chi phí thu hút 1 khách trả tiền), **LTV** (Giá trị vòng đời ròng theo biên lợi nhuận gộp) và **CAC Payback Period**",
                            "Hiểu chuẩn lành mạnh **LTV / CAC ≥ 3x** và cách tối ưu đồng thời hai vế",
                        ],
                        """### Công thức cốt lõi
- **CAC (Customer Acquisition Cost):** Tổng chi phí Marketing & Sales chia cho số **khách hàng trả tiền mới** trong kỳ (tính riêng theo từng kênh: SEO, Facebook Ads, Google Search Ads!).
- **LTV (Lifetime Value):** $\\text{ARPU} \\times \\text{Biên lợi nhuận gộp (\\%)} \\times \\text{Thời gian gắn bó trung bình}$ (hoặc $\\frac{\\text{ARPU} \\times \\text{Gross Margin}}{\\text{Churn Rate}}$).
- **CAC Payback Period:** số tháng để thu hồi lại chi phí CAC ban đầu.

### Quy tắc đánh giá nhanh
- **LTV / CAC < 1:** càng bán càng lỗ.
- **LTV / CAC ≥ 3 và Payback ≤ 12 tháng:** mô hình tăng trưởng khỏe mạnh, sẵn sàng mở rộng ngân sách!""",
                        "Sai lầm phổ biến nhất khi tính LTV là dùng **Doanh thu** thay vì **Lợi nhuận gộp** (bỏ quên chi phí hoa hồng giảng viên, phí cổng thanh toán, chi phí AI/server) khiến LTV bị thổi phồng ảo!",
                        "Kiểm soát CAC từng kênh và nâng LTV bằng giữ chân & bán chéo khóa học là nền tảng để Marketing sinh lời bền vững.",
                        "# Bài 2: CAC & LTV\n## Công thức\n- CAC = Chi phí MKT+Sales / Khách mới\n- LTV tính trên Biên Lợi nhuận Gộp\n## Chuẩn khỏe\n- LTV / CAC ≥ 3x\n- Payback Period ngắn",
                        [
                            ("Nếu một chiến dịch chi 30.000.000đ và mang về 100 khách hàng trả tiền mới, CAC của chiến dịch là bao nhiêu?", ["300.000đ", "3.000.000đ", "30.000đ", "100.000đ"], 0, "CAC = 30.000.000 / 100 = 300.000đ mỗi khách hàng trả tiền mới."),
                            ("Sai lầm phổ biến nào thường làm giá trị LTV bị ước lượng quá cao so với thực tế?", ["Tính LTV dựa trên tổng doanh thu thay vì nhân với biên lợi nhuận gộp (sau khi trừ chi phí trực tiếp)", "Tính LTV theo đơn vị VNĐ", "Chia cho số khách hàng", "Theo dõi theo từng tháng"], 0, "Chỉ phần lợi nhuận gộp thu về mới thực sự dùng để bù đắp chi phí CAC và chi phí cố định."),
                            ("Tỷ lệ LTV / CAC chuẩn mực thường được coi là dấu hiệu của một mô hình kinh doanh số khỏe mạnh là bao nhiêu?", ["Nhỏ hơn 0.5 lần", "Từ 3 lần trở lên (LTV / CAC ≥ 3)", "Bằng đúng 0", "Nhỏ hơn 1 lần"], 1, "LTV ≥ 3x CAC tạo đủ biên an toàn cho chi phí vận hành, R&D và tái đầu tư tăng trưởng."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 3: Mô hình Phân bổ Kênh (Attribution) — First-Touch, Last-Touch & Multi-Touch",
                        "Hiểu kênh nào thực sự tạo ra đơn hàng khi khách hàng đi qua 4–5 điểm chạm trước khi mua.",
                        [
                            "So sánh **Last-Touch**, **First-Touch**, **Linear** và **Time-Decay Attribution**",
                            "Tránh bẫy cắt nhầm ngân sách kênh tạo nhận biết (YouTube/Blog) chỉ vì Last-Touch ghi công cho Brand Search",
                        ],
                        """Hành trình thật của một học viên: *Đọc bài blog SEO (Ngày 1) → Xem video YouTube (Ngày 4) → Nhận email nhắc (Ngày 6) → Gõ tên thương hiệu trên Google và thanh toán (Ngày 7).*

- **Last-Touch (Chạm cuối):** ghi 100% công cho Google Brand Search → dễ đánh giá quá thấp Blog & YouTube!
- **First-Touch (Chạm đầu):** ghi 100% công cho Blog SEO → đánh giá thấp Email chốt đơn.
- **Multi-Touch (Linear / Time-Decay / Position-Based 40-20-40):** chia công bằng hoặc ưu tiên điểm mở đầu & điểm chốt đơn.
- **Incrementality Test:** cách chuẩn xác nhất để biết một kênh quảng cáo có tạo ra đơn hàng *tăng thêm thực sự* hay không (tắt/giảm quảng cáo ở 1 khu vực đối chứng).""",
                        "Không có mô hình Attribution nào hoàn hảo 100% — hãy luôn xem song song First-Touch (kênh nào kéo người mới) và Last-Touch (kênh nào chốt đơn) thay vì chỉ nhìn một góc.",
                        "Hiểu Attribution giúp phân bổ ngân sách cân bằng giữa các kênh tạo nhu cầu mới và các kênh thu hoạch chuyển đổi.",
                        "# Bài 3: Attribution\n## Mô hình\n- First-Touch vs Last-Touch\n- Linear / Time-Decay / U-Shaped\n## Thực chiến\n- Tránh bẫy Brand Search\n- Incrementality Testing",
                        [
                            ("Nhược điểm lớn nhất của mô hình Last-Touch Attribution (ghi 100% công cho điểm chạm cuối) là gì?", ["Đánh giá quá thấp các kênh tạo nhận biết ban đầu (như Blog SEO, YouTube) và dồn hết công cho kênh chốt cuối như tìm tên thương hiệu", "Không tính được tổng doanh thu", "Bắt buộc phải có 100 điểm chạm", "Chỉ áp dụng cho báo giấy"], 0, "Nếu cắt ngân sách các kênh đầu phễu chỉ vì Last-Touch thấp, lưu lượng tìm thương hiệu cũng sẽ sụt theo."),
                            ("Trong mô hình phân bổ theo vị trí (Position-Based / U-Shaped 40–20–40), hai điểm chạm nào nhận trọng số lớn nhất?", ["Điểm chạm đầu tiên (40%) và điểm chạm chốt chuyển đổi cuối cùng (40%)", "Hai điểm chạm bất kỳ ở giữa", "Chỉ duy nhất điểm chạm thứ 2", "Tất cả đều 0%"], 0, "U-Shaped nhấn mạnh cả kênh mở phễu thu hút khách mới lẫn kênh trực tiếp thúc đẩy quyết định mua."),
                            ("Thử nghiệm Incrementality (đo lường tăng trưởng gia tăng) trả lời câu hỏi nào?", ["Bao nhiêu đơn hàng thực sự phát sinh NHỜ có quảng cáo này so với trường hợp không chạy quảng cáo đó (nhóm đối chứng)", "Màu banner nào đẹp nhất", "Số lượng bài viết trên blog", "Tốc độ tải trang"], 0, "Incrementality tách biệt hiệu quả thật khỏi những khách hàng vốn dĩ đã định tự mua."),
                        ],
                    ),
                    _lesson(
                        "Bài 4: Phân tích Cohort Giữ chân (Cohort Retention) & Đường cong Giữ chân",
                        "Đọc bảng tam giác Cohort để biết sản phẩm có thực sự đạt Product-Market Fit hay không.",
                        [
                            "Đọc và diễn giải chính xác **Bảng Cohort Retention** theo tuần/tháng gia nhập",
                            "Nhận diện **Flattening Curve** (đường cong đi ngang ổn định) — dấu hiệu vàng của giữ chân bền vững",
                        ],
                        """**Cohort** là nhóm người dùng cùng thực hiện một hành động khởi đầu trong cùng khoảng thời gian (VD: nhóm học viên đăng ký trong Tháng 10 vs Tháng 11).

### Tại sao Cohort tốt hơn con số trung bình gộp?
Con số trung bình gộp che giấu xu hướng! Bảng Cohort cho thấy ngay: sau khi cải tiến giao diện Gia sư AI vào Tháng 11, tỷ lệ giữ chân Tuần 4 của Cohort Tháng 11 tăng từ **22% lên 36%**.

### Đọc hình dạng Đường cong Retention
- **Rơi dần về 0%:** sản phẩm chưa giữ được giá trị lặp lại.
- **Đi ngang (Flattening) ở mức 30–40%:** tồn tại nhóm người dùng cốt lõi gắn bó lâu dài → nền tảng bền vững để phát triển!""",
                        "Luôn chọn **cửa sổ trưởng thành (Mature Cohort)** công bằng — ví dụ chỉ tính tỷ lệ hoàn thành 30 ngày cho những học viên đã ghi danh từ ít nhất 30 ngày trước (giống hệt cách view BI D3 đang tính!).",
                        "Cohort Retention là chiếc kính hiển vi trung thực nhất đo sức khỏe sản phẩm và hiệu quả thực sự của các cải tiến qua từng tháng.",
                        "# Bài 4: Cohort Retention\n## Đọc bảng Cohort\n- Nhóm theo tháng/tuần gia nhập\n- So sánh cải tiến qua thời gian\n## Đường cong\n- Flattening Curve = Bền vững\n- Mature Cohort công bằng",
                        [
                            ("Trong phân tích Cohort Retention, dấu hiệu nào trên biểu đồ đường cong giữ chân cho thấy sản phẩm có nền tảng khách hàng trung thành bền vững?", ["Đường cong giữ chân giảm ở giai đoạn đầu rồi đi ngang ổn định (flattening) ở một mức dương đáng kể", "Đường cong rơi thẳng xuống 0% ở tuần 3", "Chỉ có dữ liệu của ngày hôm nay", "Đường cong vượt 200%"], 0, "Đường cong đi ngang chứng tỏ có tập khách hàng nhận được giá trị liên tục và quay lại lâu dài."),
                            ("Tại sao khi tính 'Tỷ lệ hoàn thành khóa học trong 30 ngày' (như trên BI D3), ta chỉ nên tính trên nhóm ghi danh đã trưởng thành (`enrolled_at <= hôm nay - 30 ngày`)?", ["Vì học viên mới ghi danh hôm qua chưa có đủ 30 ngày để hoàn thành; đưa họ vào mẫu số sẽ làm tỷ lệ bị kéo tụt sai lệch", "Để giảm số dòng SQL", "Vì người mới không được tính điểm Quiz", "Không có lý do thống kê nào"], 0, "Lọc Mature Cohort tránh sai số cắt cụt bên phải (right-censoring bias)."),
                            ("Phân tích Cohort giúp trả lời câu hỏi nào tốt hơn hẳn chỉ số trung bình toàn thời gian?", ["Liệu nhóm người dùng đăng ký sau đợt nâng cấp sản phẩm tháng này có ở lại lâu hơn nhóm tháng trước hay không", "Tổng số bảng trong PostgreSQL", "Màu logo thương hiệu", "Cấu hình DNS"], 0, "Cohort tách biệt rõ hiệu suất theo từng lứa người dùng qua thời gian."),
                        ],
                    ),
                    _lesson(
                        "Bài 5: Quy chuẩn Gắn thẻ UTM & Xây dựng Kế hoạch Đo lường (Tracking Plan)",
                        "Đảm bảo dữ liệu Marketing sạch 100% trước khi đổ vào Kho dữ liệu và BI Dashboard.",
                        [
                            "Chuẩn hóa 5 tham số UTM (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`)",
                            "Xây dựng **Event Tracking Plan** đặt tên sự kiện nhất quán theo cấu trúc `Object_Action` (VD: `course_viewed`, `checkout_completed`)",
                        ],
                        """Dữ liệu BI đẹp bắt đầu từ kỷ luật gắn thẻ sạch (**Garbage In → Garbage Out**):
- **`utm_source`:** nguồn cụ thể (`facebook`, `youtube`, `newsletter`, `google`).
- **`utm_medium`:** loại kênh (`cpc`, `organic_social`, `email`, `referral`).
- **`utm_campaign`:** tên chiến dịch chuẩn chữ thường nối gạch dưới (`back_to_school_2026`).
- **`utm_content`:** phân biệt mẫu sáng tạo A/B (`banner_video_v1`, `cta_button_top`).

### Quy tắc sống còn về UTM
1. **Luôn viết chữ thường nhất quán** (`facebook` ≠ `Facebook` ≠ `FB` — nếu viết lẫn lộn, báo cáo BI sẽ vỡ thành 3 dòng khác nhau!).
2. **TUYỆT ĐỐI không gắn UTM cho các link nội bộ** bên trong cùng website (sẽ ghi đè làm mất nguồn gốc thật ban đầu của phiên truy cập!).""",
                        "Tạo một file Google Sheet dùng chung tự sinh link UTM theo dropdown cố định để cả đội Marketing không bao giờ gõ lệch chính tả tên nguồn.",
                        "UTM chuẩn hóa chữ thường + Tracking Plan sự kiện rõ ràng là gốc rễ để mọi báo cáo Marketing Analytics đáng tin cậy.",
                        "# Bài 5: UTM & Tracking Plan\n## 5 Tham số UTM\n- source / medium / campaign\n- content / term\n## Kỷ luật dữ liệu\n- Luôn chữ thường đồng nhất\n- Cấm gắn UTM link nội bộ",
                        [
                            ("Tại sao TUYỆT ĐỐI KHÔNG nên gắn tham số UTM lên các đường link điều hướng nội bộ giữa các trang trong cùng website của mình?", ["Sẽ tạo phiên mới và ghi đè làm mất thông tin nguồn gốc thực sự (SEO/Ads) ban đầu đưa người dùng tới web", "Làm trình duyệt bị sập", "Vì URL không được chứa dấu hỏi chấm", "Làm mất CSS"], 0, "UTM chỉ dành cho các liên kết bên ngoài dẫn lưu lượng vào website."),
                            ("Nếu nhân viên A ghi `utm_source=Facebook`, nhân viên B ghi `utm_source=facebook` và nhân viên C ghi `utm_source=fb`, hậu quả trực tiếp trên BI Dashboard là gì?", ["Dữ liệu của cùng một kênh bị phân mảnh thành 3 nhóm riêng lẻ, làm sai lệch báo cáo tổng hợp", "Hệ thống tự đoán chính xác 100%", "Không có ảnh hưởng gì", "Tăng gấp 3 lần doanh thu"], 0, "Quy ước chữ thường nhất quán và bộ sinh UTM chuẩn giúp giữ dữ liệu phân tích sạch sẽ."),
                            ("Tham số UTM nào dùng để phân biệt hiệu quả giữa hai mẫu thiết kế quảng cáo khác nhau trong cùng một chiến dịch Facebook Ads?", ["`utm_content`", "`utm_source`", "`utm_medium`", "`utm_date`"], 0, "`utm_content` giúp tách rõ mẫu banner/copy/CTA nào mang lại chuyển đổi cao hơn trong cùng chiến dịch."),
                        ],
                    ),
                ],
            },
            {
                "title": "Chương 2: Tối ưu Chuyển đổi (CRO), RFM & Tự động hóa Vòng đời (Bài 6–10)",
                "description": "Biến phân tích dữ liệu thành hành động tăng trưởng doanh thu cụ thể.",
                "lessons": [
                    _lesson(
                        "Bài 6: Tối ưu Tỷ lệ Chuyển đổi (CRO) — Tìm Điểm rò rỉ & Khung Ưu tiên ICE",
                        "Tăng doanh thu từ chính lưu lượng hiện có bằng cách gỡ bỏ ma sát trên phễu mua hàng.",
                        [
                            "Kết hợp dữ liệu định lượng (Funnel Drop-off) và định tính (Session Replay, Khảo sát thoát trang) để tìm điểm rò rỉ",
                            "Chấm điểm ưu tiên ý tưởng cải tiến theo khung **ICE (Impact × Confidence × Ease)**",
                        ],
                        """Nếu website đang có 10.000 lượt xem khóa học/tháng với tỷ lệ mua 2% (200 đơn), nâng chuyển đổi lên **3% (300 đơn)** giúp tăng **+50% doanh thu** mà không tốn thêm 1 đồng quảng cáo nào!

### Quy trình CRO 4 bước
1. **Định vị điểm rò rỉ lớn nhất:** bước nào rớt nhiều nhất? (*Xem khóa → Thêm giỏ hàng → Mở trang thanh toán → Hoàn tất*).
2. **Tìm nguyên nhân 'Tại sao':** thiếu học thử miễn phí? Phí ẩn? Thiếu đánh giá thật? Lỗi giao diện mobile?
3. **Đặt giả thuyết rõ ràng:** *"Nếu thêm nút Học thử Bài 1 miễn phí ngay đầu trang chi tiết khóa, tỷ lệ bấm Đăng ký sẽ tăng +15% vì học viên yên tâm về chất lượng giảng dạy."*
4. **Ưu tiên bằng khung ICE** (chấm 1–10 cho Impact, Confidence, Ease) để làm các việc tác động lớn & dễ triển khai trước.""",
                        "Đừng đổi màu nút ngẫu nhiên theo cảm hứng rồi gọi là CRO — mọi thay đổi phải xuất phát từ điểm ma sát thực tế của người dùng.",
                        "CRO khoa học kết hợp phân tích điểm rớt phễu + giả thuyết rõ ràng + ưu tiên ICE mang lại ROI cao nhất trong Marketing số.",
                        "# Bài 6: CRO & ICE\n## Quy trình\n- Tìm điểm rớt phễu\n- Giả thuyết nhân quả\n## Ưu tiên ICE\n- Impact (Tác động)\n- Confidence (Độ tin cậy)\n- Ease (Độ dễ triển khai)",
                        [
                            ("Trong khung chấm điểm ưu tiên ý tưởng tăng trưởng ICE, ba chữ cái I–C–E đại diện cho yếu tố nào?", ["Impact (Tác động), Confidence (Độ tin cậy), Ease (Độ dễ thực thi)", "Internet, CSS, Email", "Income, Cost, Error", "Index, Cache, Event"], 0, "ICE giúp đội ngũ chọn nhanh các thử nghiệm mang lại giá trị lớn nhất với nguồn lực thấp nhất."),
                            ("Bước đầu tiên đúng đắn nhất trong một dự án tối ưu tỷ lệ chuyển đổi (CRO) là gì?", ["Đo lường phễu hành vi để xác định chính xác bước đang bị rớt người dùng nhiều nhất và tìm hiểu nguyên nhân", "Đổi màu toàn bộ website sang màu vàng neon ngay lập tức", "Xóa phần đánh giá của học viên", "Tăng gấp đôi số trường bắt buộc khi đăng ký"], 0, "Cải thiện đúng điểm nghẽn có lưu lượng lớn và tỷ lệ rớt cao mang lại hiệu quả lớn nhất."),
                            ("Một giả thuyết CRO chuẩn nên chứa đủ những thành phần nào?", ["Thay đổi đề xuất + Kết quả kỳ vọng đo được + Lý do tâm lý/hành vi giải thích tại sao", "Chỉ ghi 'Tôi thích nút này to hơn'", "Chỉ ghi ngày thực hiện", "Không cần viết giả thuyết"], 0, "Giả thuyết rõ giúp cả khi test thua bạn vẫn rút ra bài học giá trị về hành vi khách hàng."),
                        ],
                    ),
                    _lesson(
                        "Bài 7: Phân khúc Khách hàng theo Mô hình RFM (Recency – Frequency – Monetary)",
                        "Chia tệp khách hàng thành các nhóm hành vi rõ ràng để gửi đúng thông điệp cho đúng người.",
                        [
                            "Chấm điểm 3 trục **Recency** (gần đây nhất), **Frequency** (tần suất mua/học) và **Monetary** (tổng chi tiêu)",
                            "Xây dựng kịch bản chăm sóc riêng cho nhóm Champions, Loyal, Potential và At-Risk",
                        ],
                        """Thay vì gửi cùng 1 email khuyến mãi giống hệt nhau cho toàn bộ 10.000 người dùng (dễ bị hủy đăng ký), **RFM** phân chia khách hàng theo 3 chỉ số đo trực tiếp từ SQL:
- **R (Recency):** số ngày kể từ lần mua/hoạt động gần nhất (càng nhỏ điểm càng cao, 1–5).
- **F (Frequency):** tổng số đơn hàng / khóa học đã đăng ký (1–5).
- **M (Monetary):** tổng giá trị chi tiêu (1–5).

### 4 Phân khúc hành động ngay
- **Champions (R5-F5-M5):** mời làm đại sứ giới thiệu (Referral), tặng quyền truy cập sớm khóa mới.
- **Potential Loyalists (R4-F2-M3):** gợi ý lộ trình khóa nâng cao kế tiếp (Upsell).
- **At-Risk (R1-F4-M4):** từng mua nhiều nhưng đã lâu không quay lại → gửi khảo sát hỏi thăm + ưu đãi cá nhân hóa kéo quay lại!
- **Hibernating (R1-F1-M1):** gửi chiến dịch tái kích hoạt nhẹ nhàng, tránh spam làm giảm uy tín tên miền email.""",
                        "Mặc dù RFM cổ điển dùng cho mua hàng, trong EdTech bạn hoàn toàn có thể xây phiên bản **RFE (Recency – Frequency – Engagement)** dựa trên số buổi học & Quiz để cứu học viên sắp bỏ cuộc!",
                        "RFM biến cơ sở dữ liệu giao dịch thành chiến dịch cá nhân hóa sắc bén, tăng tỷ lệ mở và doanh thu lặp lại.",
                        "# Bài 7: RFM Segmentation\n## 3 Trục (1–5)\n- Recency (Gần đây)\n- Frequency (Tần suất)\n- Monetary (Chi tiêu)\n## Phân khúc\n- Champions / Loyal\n- At-Risk / Hibernating",
                        [
                            ("Trong mô hình phân khúc RFM, khách hàng có điểm Recency thấp (đã rất lâu không quay lại) nhưng Frequency và Monetary từng rất cao thuộc nhóm nào?", ["At-Risk (Khách giá trị cao có nguy cơ rời bỏ — cần ưu tiên chăm sóc kéo lại ngay)", "Khách chưa từng mua bao giờ", "Champions đang hoạt động sôi nổi", "Người dùng mới đăng ký hôm nay"], 0, "Cứu giữ một khách hàng từng rất trung thành thường rẻ và hiệu quả hơn nhiều so với tìm khách mới."),
                            ("Ba chữ cái R – F – M đại diện cho các chỉ số hành vi nào?", ["Recency (Độ gần đây), Frequency (Tần suất), Monetary (Giá trị chi tiêu)", "Reach, Funnel, Media", "Revenue, Forecast, Margin", "Rank, Filter, Metric"], 0, "RFM sử dụng dữ liệu giao dịch thực tế thay vì chỉ dựa vào nhân khẩu học (tuổi, giới tính)."),
                            ("Đối với nhóm khách hàng 'Champions' (R5-F5-M5), chiến lược Marketing nào phù hợp nhất?", ["Tặng đặc quyền sớm, mời tham gia chương trình giới thiệu bạn bè (Referral) và xin đánh giá/case study", "Gửi cảnh báo khóa tài khoản", "Giảm giá 90% phá giá thương hiệu", "Bỏ qua hoàn toàn"], 0, "Nhóm trung thành nhất là động cơ truyền miệng (Word-of-Mouth) mạnh nhất của doanh nghiệp."),
                        ],
                    ),
                    _lesson(
                        "Bài 8: Email Lifecycle Marketing & Tự động hóa Kịch bản Chăm sóc (Automation Flows)",
                        "Xây dựng cỗ máy chăm sóc tự động chạy 24/7 theo đúng hành vi thực tế của học viên.",
                        [
                            "Thiết kế 4 luồng tự động hóa sinh lời cao nhất: Onboarding, Abandoned Cart, Milestone Streak và Win-back",
                            "Hiểu chỉ số uy tín gửi mail (Deliverability, SPF/DKIM/DMARC, Open Rate, CTR, Unsubscribe Rate)",
                        ],
                        """Khác với email phát sóng hàng loạt (Broadcast), **Automated Lifecycle Flows** kích hoạt tự động đúng thời điểm người dùng cần nhất:
1. **Welcome / Onboarding (Ngày 0, 2, 5):** chào mừng, gợi ý lộ trình phù hợp hồ sơ năng lực và nhắc hoàn thành bài học đầu tiên.
2. **Abandoned Cart (Sau 1 giờ & 24 giờ):** nhắc giỏ hàng còn khóa học đang quan tâm kèm giải đáp băn khoăn phổ biến.
3. **Learning Streak & Completion:** chúc mừng hoàn thành 50%, 100% khóa học và gợi ý khóa học nối tiếp tự nhiên.
4. **Win-back (Sau 21 ngày không học):** gợi ý 1 bài đọc ngắn 5 phút giúp quay lại nhịp học dễ dàng.""",
                        "Luôn giữ nút **Hủy đăng ký (Unsubscribe)** rõ ràng 1 cú nhấp và xác thực đầy đủ **SPF, DKIM, DMARC** — bị đánh dấu Spam nhiều sẽ kéo toàn bộ email hệ thống (kể cả email quên mật khẩu!) vào hộp thư rác.",
                        "4 luồng Email tự động theo hành vi giúp tăng mạnh Activation, thu hồi giỏ hàng bỏ quên và nuôi dưỡng học viên bền bỉ.",
                        "# Bài 8: Lifecycle Automation\n## 4 Luồng cốt lõi\n- Onboarding (Ngày 0-2-5)\n- Abandoned Cart\n- Streak & Completion\n- Win-back\n## Deliverability\n- SPF / DKIM / DMARC",
                        [
                            ("Luồng tự động hóa (Automation Flow) nào thường mang lại tỷ lệ chuyển đổi trực tiếp cao nhất trong thương mại điện tử và bán khóa học?", ["Abandoned Cart Flow (nhắc nhở người dùng đã thêm khóa vào giỏ hàng nhưng chưa hoàn tất thanh toán)", "Email chúc mừng năm mới chung chung", "Email thông báo bảo trì hệ thống", "Gửi 10 email mỗi ngày cho người chưa đăng ký"], 0, "Người đã thêm vào giỏ hàng có ý định mua rất cao, thường chỉ cần lời nhắc kịp thời hoặc giải đáp thắc mắc nhỏ."),
                            ("Vì sao việc cấu hình đúng bản ghi DNS SPF, DKIM và DMARC lại thiết yếu cho Email Marketing?", ["Xác thực danh tính máy chủ gửi, chống giả mạo và giúp email vào Hộp thư đến (Inbox) thay vì bị chặn vào Spam", "Làm phông chữ email to hơn", "Tự động dịch email sang 20 ngôn ngữ", "Thay thế tên miền website"], 0, "Các nhà cung cấp lớn như Gmail và Yahoo yêu cầu chặt chẽ SPF/DKIM/DMARC cho mọi hệ thống gửi mail."),
                            ("Đâu là lợi ích lớn nhất của Email kích hoạt theo hành vi (Lifecycle Trigger) so với gửi bản tin đồng loạt (Batch & Blast)?", ["Đúng người, đúng ngữ cảnh, đúng thời điểm nên tỷ lệ mở, tỷ lệ nhấp cao hơn nhiều và tỷ lệ báo spam thấp hơn", "Gửi được nhiều thư rác hơn", "Không cần nội dung", "Không cần danh sách người dùng"], 0, "Thông điệp gắn với hành động vừa diễn ra luôn có mức độ liên quan vượt trội."),
                        ],
                    ),
                    _lesson(
                        "Bài 9: Tăng trưởng Lan truyền (Referral Loops) & Tối ưu SEO Nội dung theo Cụm Chủ đề",
                        "Xây dựng vòng lặp tăng trưởng tự nhiên giúp giảm dần chi phí CAC theo thời gian.",
                        [
                            "Hiểu hệ số lan truyền $K = i \\times c$ và thiết kế ưu đãi hai chiều (Give–Get Referral)",
                            "Tổ chức **Topic Cluster (Pillar Page + Cluster Posts)** tăng thứ hạng bền vững trên công cụ tìm kiếm",
                        ],
                        """### Vòng lặp Tăng trưởng (Growth Loops)
Phễu tuyến tính buộc bạn liên tục đổ tiền mới vào đầu phễu, còn **Growth Loop** biến đầu ra của người dùng hiện tại thành đầu vào kéo người dùng mới:
- **Referral Loop (Give–Get):** *"Tặng bạn bè 100.000đ học phí và nhận ngay 100.000đ cho khóa tiếp theo khi bạn hoàn thành đăng ký."*
- **Content/SEO Loop:** học viên chia sẻ chứng chỉ hoàn thành khóa học / dự án thực hành lên LinkedIn & Facebook → bạn bè click vào xem trang khóa học → đăng ký học → lại chia sẻ!
- **Topic Cluster SEO:** 1 trang trụ cột toàn diện (*Lộ trình học Backend Python 2026*) liên kết chặt với 8–10 bài chuyên sâu (*FastAPI, PostgreSQL Indexing, Docker Compose...*) giúp Google nhận diện thẩm quyền chuyên môn (Topical Authority).""",
                        "Chương trình giới thiệu chỉ thành công khi **sản phẩm cốt lõi thực sự tốt** — không ai muốn đánh cược uy tín cá nhân để giới thiệu một khóa học kém chất lượng cho bạn bè.",
                        "Kết hợp Referral Loop hai chiều + Chứng chỉ dễ chia sẻ + SEO Topic Cluster tạo đòn bẩy tăng trưởng kép, hạ thấp CAC dài hạn.",
                        "# Bài 9: Growth Loops & SEO\n## Referral Loop\n- Give-Get 2 chiều\n- Chia sẻ chứng chỉ / dự án\n## Topic Cluster SEO\n- Pillar Page ↔ Cluster Posts\n- Topical Authority",
                        [
                            ("Điểm khác biệt cốt lõi giữa Vòng lặp tăng trưởng (Growth Loop) và Phễu tuyến tính truyền thống là gì?", ["Đầu ra của một chu kỳ người dùng (chia sẻ, giới thiệu, nội dung) tự động tạo ra đầu vào thu hút người dùng mới cho chu kỳ tiếp theo", "Growth Loop không cần sản phẩm tốt", "Phễu tuyến tính không có bước doanh thu", "Cả hai hoàn toàn giống nhau"], 0, "Growth Loop tạo hiệu ứng lãi kép giúp giảm sự phụ thuộc hoàn toàn vào quảng cáo trả phí."),
                            ("Cấu trúc SEO 'Topic Cluster' bao gồm những thành phần nào?", ["Một trang trụ cột tổng quan (Pillar Page) liên kết nội bộ chặt chẽ hai chiều với các bài viết chuyên sâu (Cluster Content) cùng chủ đề", "100 bài viết trùng lặp y hệt nhau", "Một trang chỉ toàn hình ảnh không có chữ", "Ẩn trang web khỏi Google"], 0, "Topic Cluster giúp cả người đọc lẫn bộ máy tìm kiếm hiểu rõ chiều sâu chuyên môn của website."),
                            ("Trong công thức hệ số lan truyền cơ bản $K = i \\times c$, hai yếu tố $i$ và $c$ biểu thị điều gì?", ["$i$ là số lời mời trung bình mỗi người dùng gửi đi, và $c$ là tỷ lệ chuyển đổi từ lời mời thành người dùng mới", "Thu nhập và chi phí", "Số ảnh và số video", "Tốc độ CPU và RAM"], 0, "Tăng đồng thời số lời mời chất lượng ($i$) và sức hấp dẫn của ưu đãi cho người được mời ($c$) giúp tăng K."),
                        ],
                    ),
                    _lesson(
                        "Bài 10: Trình bày Báo cáo Marketing BI & Ra quyết định Phân bổ Ngân sách",
                        "Biến hàng chục bảng số liệu thành báo cáo 1 trang giúp Ban Lãnh đạo ra quyết định ngay.",
                        [
                            "Cấu trúc báo cáo Marketing chuẩn cho lãnh đạo: **Mục tiêu → Thực đạt vs Kế hoạch → Nguyên nhân → Hành động tiếp theo**",
                            "Áp dụng nguyên tắc phân bổ ngân sách **70–20–10** và nhận diện quy luật lợi suất giảm dần trên từng kênh",
                        ],
                        """### Cấu trúc Báo cáo BI Marketing thuyết phục (Executive Summary)
Đừng ném 25 biểu đồ rời rạc lên slide! Mỗi báo cáo tuần/tháng nên đi theo trình tự:
1. **Headline KPI (3–5 số chính):** Thu ròng, Số đơn hợp lệ, CAC trung bình, Tỷ lệ chuyển đổi 7 ngày, Retention 30 ngày (so với mục tiêu & kỳ trước).
2. **Điều gì hoạt động tốt (Wins):** kênh/khóa học nào vượt kỳ vọng và tại sao?
3. **Điểm nghẽn & Nguyên nhân gốc (Bottlenecks):** chỉ rõ phân khúc nào sụt giảm.
4. **Quyết định & Đề xuất hành động (Next Actions):** chuyển bao nhiêu ngân sách, chạy thử nghiệm CRO nào tuần tới, ai phụ trách và hạn hoàn thành.

### Nguyên tắc phân bổ ngân sách 70–20–10
- **70%** cho các kênh đã chứng minh hiệu quả (CAC ổn định, LTV/CAC ≥ 3).
- **20%** cho mở rộng các kênh tiềm năng đang tăng trưởng tốt.
- **10%** cho thử nghiệm kênh/định dạng mới (chấp nhận rủi ro có kiểm soát để tìm nguồn tăng trưởng kế tiếp).""",
                        "Khi tăng gấp 3 ngân sách trên cùng một tệp quảng cáo nhỏ, **CAC biên (Marginal CAC)** sẽ tăng mạnh do bão hòa tần suất hiển thị — luôn theo dõi hiệu suất biên thay vì chỉ nhìn trung bình cũ!",
                        "Báo cáo BI xuất sắc không kết thúc ở con số quá khứ mà kết thúc ở **quyết định phân bổ nguồn lực rõ ràng** cho tuần tiếp theo.",
                        "# Bài 10: Marketing BI Reporting\n## Executive Report\n- Headline KPI vs Target\n- Wins & Root Causes\n- Action Plan rõ người/hạn\n## Ngân sách\n- Quy tắc 70–20–10\n- Theo dõi Marginal CAC",
                        [
                            ("Nguyên tắc phân bổ ngân sách Marketing 70–20–10 gợi ý tỷ lệ nào?", ["70% cho kênh cốt lõi đã chứng minh ROI, 20% mở rộng kênh tiềm năng, 10% thử nghiệm ý tưởng/kênh mới", "70% thử nghiệm ngẫu nhiên, 30% tắt quảng cáo", "100% dồn vào 1 banner duy nhất", "Không cần theo dõi ngân sách"], 0, "Cân bằng giữa bảo vệ doanh thu hiện tại và liên tục tìm kiếm động cơ tăng trưởng tương lai."),
                            ("Điều gì thường xảy ra với 'CAC biên' (Marginal CAC) khi bạn tăng ngân sách quảng cáo quá nhanh trên cùng một tệp đối tượng hẹp?", ["CAC biên tăng mạnh do bão hòa đối tượng và lặp tần suất hiển thị (ad fatigue)", "CAC biên giảm về 0 đồng", "Số lượng khách hàng tăng vô hạn miễn phí", "Không thay đổi gì"], 0, "Cần mở rộng sáng tạo nội dung, đa dạng hóa kênh hoặc mở rộng tệp mục tiêu thay vì chỉ tăng tiền vào 1 nhóm quảng cáo."),
                            ("Thành phần quan trọng nhất biến một bảng số liệu BI thành báo cáo lãnh đạo thực sự hữu ích là gì?", ["Diễn giải nguyên nhân gốc của biến động và đề xuất hành động cụ thể kèm người phụ trách và kỳ vọng tác động", "Dán càng nhiều bảng số thô 100 cột càng tốt", "Ẩn toàn bộ các chỉ số giảm", "Chỉ hiển thị màu sắc đẹp mà không có đơn vị đo"], 0, "Số liệu chỉ tạo ra giá trị khi dẫn tới quyết định và hành động cải thiện rõ ràng."),
                        ],
                    ),
                ],
            },
        ],
        "assignment": {
            "title": "Bài tập tổng hợp: Xây dựng Kế hoạch Đo lường AARRR & Phân bổ Ngân sách 100 Triệu",
            "description": "Thiết kế bộ chỉ số AARRR, quy chuẩn UTM, phân khúc RFM và đề xuất phân bổ ngân sách 70-20-10 cho Learning Hub.",
            "instructions": (
                "1. Định nghĩa North Star Metric và 1 chỉ số chính cho từng tầng AARRR của nền tảng Learning Hub.\n"
                "2. Lập bảng chuẩn 5 link UTM mẫu cho chiến dịch khai giảng (Facebook Ads, YouTube, Email Onboarding, Blog SEO, Referral).\n"
                "3. Đề xuất kế hoạch phân bổ ngân sách 100 triệu đồng/quý theo quy tắc 70-20-10 kèm chỉ tiêu CAC mục tiêu và kịch bản CRO ưu tiên theo điểm ICE."
            ),
        },
    },
    # ─── 38. BUSINESS STRATEGY, CANVAS & COMPETITIVE ANALYSIS ─────────────
    {
        "title": "Quản trị Chiến lược Kinh doanh, Mô hình Canvas & Phân tích Đối thủ",
        "category_name": "Kinh doanh",
        "price_vnd": 249000,
        "level": "BEGINNER",
        "language": "vi",
        "thumbnail_video": None,
        "description": (
            "Bộ công cụ tư duy chiến lược bài bản dành cho sinh viên kinh tế/CNTT, quản lý sản phẩm và nhà sáng lập. "
            "Qua 10 bài đọc súc tích và 10 bài Quiz riêng cho từng khung tư duy, bạn thành thạo Business Model Canvas, "
            "Value Proposition, 5 Áp lực Porter, ma trận TOWS, Đại dương Xanh, Định giá theo giá trị, Unit Economics và OKR."
        ),
        "requirements": "Không yêu cầu nền tảng kinh tế trước. Có ví dụ áp dụng trực tiếp vào sản phẩm số và EdTech.",
        "learning_outcomes": [
            "Thiết kế trọn vẹn mô hình kinh doanh 9 khối (Business Model Canvas) và Tuyên bố Giá trị sắc bén",
            "Phân tích ngành và đối thủ bằng 5 Áp lực cạnh tranh Porter, ma trận hành động TOWS và Chiến lược Đại dương Xanh",
            "Định giá sản phẩm theo giá trị, tính điểm hòa vốn và vận hành quản trị mục tiêu OKR hiệu quả",
        ],
        "tags": ["Chiến lược kinh doanh", "Business Model Canvas", "Porter 5 Forces", "OKR", "Pricing"],
        "sections": [
            {
                "title": "Chương 1: Mô hình Kinh doanh & Phân tích Thị trường Cạnh tranh (Bài 1–5)",
                "description": "Định hình mô hình tạo giá trị và vị thế cạnh tranh khác biệt.",
                "lessons": [
                    _lesson(
                        "Bài 1: Business Model Canvas 9 Khối — Bản đồ Kinh doanh trên 1 Trang giấy",
                        "Nhìn rõ toàn bộ cỗ máy tạo ra, phân phối và thu về giá trị của một doanh nghiệp.",
                        [
                            "Hiểu mối liên kết chặt chẽ giữa 9 khối BMC: phía Tạo giá trị (trái) và phía Khách hàng/Doanh thu (phải)",
                            "Tránh liệt kê chung chung; ghép chính xác từng Phân khúc khách hàng với Tuyên bố giá trị và Dòng doanh thu tương ứng",
                        ],
                        """**Business Model Canvas (Alexander Osterwalder)** chia doanh nghiệp thành 9 khối logic:
- **Phía Khách hàng & Thị trường (Bên phải):** (1) Phân khúc khách hàng (CS), (2) Tuyên bố giá trị (VP), (3) Kênh phân phối (CH), (4) Quan hệ khách hàng (CR), (5) Dòng doanh thu (RS).
- **Phía Vận hành & Hạ tầng (Bên trái):** (6) Nguồn lực chính (KR), (7) Hoạt động chính (KA), (8) Đối tác chính (KP), (9) Cơ cấu chi phí (C$).

**Nguyên tắc vàng:** Dòng doanh thu (RS) phải lớn hơn Cơ cấu chi phí (C$) trong dài hạn, và **mỗi Phân khúc khách hàng** (VD: Sinh viên tự học vs Doanh nghiệp mua đào tạo) cần được gắn màu riêng xuyên suốt 9 khối!""",
                        "Sai lầm phổ biến nhất là viết mục Phân khúc khách hàng là *'Tất cả mọi người từ 18–60 tuổi'* — phục vụ tất cả mọi người đồng nghĩa không phục vụ xuất sắc ai cả.",
                        "Business Model Canvas là công cụ trực quan giúp cả đội thống nhất nhanh giả thuyết kinh doanh trên một trang duy nhất.",
                        "# Bài 1: Business Model Canvas\n## Bên phải (Giá trị)\n- Customer Segments & Value Prop\n- Channels, Relationships, Revenue\n## Bên trái (Hạ tầng)\n- Key Resources, Activities, Partners\n- Cost Structure",
                        [
                            ("Trong Business Model Canvas, khối nào nằm ở vị trí trung tâm kết nối giữa hạ tầng vận hành và phân khúc khách hàng?", ["Tuyên bố giá trị (Value Propositions)", "Cơ cấu chi phí", "Đối tác chính", "Logo công ty"], 0, "Tuyên bố giá trị giải thích lý do cốt lõi khiến khách hàng chọn bạn thay vì đối thủ."),
                            ("Lỗi phổ biến nhất khi xác định khối 'Phân khúc khách hàng' (Customer Segments) cho một sản phẩm mới là gì?", ["Xác định quá chung chung kiểu 'tất cả mọi người' thay vì chọn rõ nhóm mục tiêu cụ thể có nỗi đau cấp bách nhất", "Chọn nhóm có nhu cầu rõ ràng", "Tách riêng khách hàng B2C và B2B", "Phỏng vấn khách hàng thực tế"], 0, "Khởi đầu với phân khúc sắc nét giúp tối ưu sản phẩm và thông điệp marketing hiệu quả hơn nhiều."),
                            ("Khối nào thuộc phần 'hạ tầng vận hành' (bên trái) của Business Model Canvas?", ["Nguồn lực chính (Key Resources), Hoạt động chính (Key Activities), Đối tác chính (Key Partners)", "Kênh phân phối và Quan hệ khách hàng", "Chỉ có Dòng doanh thu", "Không có khối nào"], 0, "Bên trái trả lời câu hỏi 'làm sao để tạo ra giá trị hiệu quả', bên phải trả lời 'tạo cho ai và thu tiền thế nào'."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 2: Value Proposition Canvas & Jobs-to-be-Done (JTBD)",
                        "Hiểu công việc thực sự khách hàng đang 'thuê' sản phẩm của bạn làm hộ.",
                        [
                            "Áp dụng **Jobs-to-be-Done**: phân biệt việc chức năng (Functional), cảm xúc (Emotional) và xã hội (Social)",
                            "Khớp chính xác **Pain Relievers** (giảm đau) và **Gain Creators** (tạo lợi ích) với nỗi đau lớn nhất của khách hàng",
                        ],
                        """GS. Clayton Christensen nổi tiếng với câu nói: *"Khách hàng không muốn mua mũi khoan 6mm; họ muốn có một cái lỗ 6mm trên tường để treo bức tranh gia đình."*

### Value Proposition Canvas gồm 2 nửa khớp nhau
1. **Hồ sơ Khách hàng:** *Customer Jobs* (việc họ cần xong — VD: vượt qua phỏng vấn thực tập Backend trong 2 tháng), *Pains* (ngộp tài liệu rời rạc, không ai chấm bài/hỏi đáp), *Gains* (có dự án portfolio thật + tự tin trả lời phỏng vấn).
2. **Bản đồ Giá trị:** *Products/Services* (lộ trình gợi ý AI + khóa học bài bản + Quiz), *Pain Relievers* (Gia sư AI giải đáp 24/7, học theo từng bài ngắn), *Gain Creators* (chứng chỉ + dự án thực hành).""",
                        "Đừng nhồi 15 tính năng 'hay hay' không giải quyết nỗi đau nào thực sự khiến khách hàng sẵn sàng rút ví — hãy tập trung đánh trúng **Top 2–3 nỗi đau nhức nhối nhất**!",
                        "Product-Market Fit bắt đầu từ Problem-Solution Fit: khớp đúng Pain Reliever của sản phẩm với nỗi đau lớn nhất trong công việc (JTBD) của khách hàng.",
                        "# Bài 2: Value Proposition & JTBD\n## Khách hàng\n- Jobs (Chức năng/Cảm xúc/Xã hội)\n- Pains & Gains\n## Sản phẩm\n- Pain Relievers\n- Gain Creators",
                        [
                            ("Tư duy 'Jobs-to-be-Done' (JTBD) nhấn mạnh điều gì khi phát triển sản phẩm?", ["Khách hàng 'thuê' sản phẩm để hoàn thành một mục tiêu/công việc cụ thể trong cuộc sống chứ không mua sản phẩm chỉ vì thông số kỹ thuật của nó", "Sản phẩm phải có thật nhiều nút bấm", "Chỉ tập trung vào giá rẻ nhất", "Không cần tìm hiểu nhu cầu khách hàng"], 0, "Hiểu đúng 'công việc cần hoàn thành' mở ra những giải pháp vượt trội và nhìn thấy cả đối thủ thay thế gián tiếp."),
                            ("Trong Value Proposition Canvas, thành phần nào của sản phẩm trực tiếp giải quyết những trở ngại, rủi ro và sự khó chịu của khách hàng?", ["Pain Relievers (Thuốc giảm đau)", "Cost Structure", "Key Partners", "Server Logs"], 0, "Pain Relievers xoa dịu nỗi đau hiện hữu, còn Gain Creators tạo thêm lợi ích kỳ vọng."),
                            ("Đối với sinh viên năm 3 CNTT tìm khóa học Backend, đâu là một 'Pain' (nỗi đau) điển hình?", ["Tài liệu trên mạng quá phân mảnh, xem video xong không biết mình hiểu thật chưa và không có ai giải thích khi gặp lỗi", "Có quá nhiều thời gian rảnh không biết làm gì", "Tốc độ mạng quá nhanh", "Màn hình quá sắc nét"], 0, "Xác định đúng nỗi đau này giải thích vì sao khóa học cấu trúc chuẩn + Quiz từng bài + Gia sư AI tạo ra giá trị cao."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 3: Mô hình 5 Áp lực Cạnh tranh (Porter's Five Forces) & Phân tích Đối thủ",
                        "Đánh giá sức hấp dẫn dài hạn của một ngành và vị thế bảo vệ biên lợi nhuận.",
                        [
                            "Phân tích 5 lực tác động: Cạnh tranh nội bộ, Đối thủ mới, Sản phẩm thay thế, Quyền lực Người mua và Nhà cung cấp",
                            "Lập Ma trận So sánh Đối thủ (Direct vs Indirect Competitors) để tìm khoảng trống chiến lược",
                        ],
                        """Mô hình **5 Áp lực của Michael Porter** giúp đánh giá tại sao có ngành biên lợi nhuận 30% còn ngành khác chỉ 2%:
1. **Cạnh tranh trong ngành:** nhiều đối thủ tương đương → dễ rơi vào chiến tranh giảm giá.
2. **Đe dọa từ đối thủ mới (Barriers to Entry):** rào cản gia nhập thấp (dễ mở website bán video) đòi hỏi tạo lợi thế bằng công nghệ AI cá nhân hóa, dữ liệu và cộng đồng.
3. **Sản phẩm thay thế (Substitutes):** YouTube miễn phí, sách giáo khoa, tự hỏi ChatGPT trực tiếp.
4. **Quyền lực thương lượng của Người mua:** chi phí chuyển đổi thấp → cần tăng giá trị gắn bó (tiến độ học, chứng chỉ, lộ trình liên thông).
5. **Quyền lực của Nhà cung cấp:** giảng viên giỏi độc quyền, nhà cung cấp hạ tầng Cloud/AI API.""",
                        "Đừng chỉ liệt kê 3 đối thủ trực tiếp giống hệt mình — đối thủ lớn nhất của nhiều sản phẩm số là **'không làm gì cả'** hoặc **công cụ miễn phí thay thế** (Excel, YouTube, ghi chú giấy)!",
                        "Porter's Five Forces giúp bạn thấy trước áp lực bóp nghẹt biên lợi nhuận để xây rào cản cạnh tranh sớm.",
                        "# Bài 3: Porter's 5 Forces\n## 5 Áp lực\n- Cạnh tranh nội bộ\n- Đối thủ mới (Rào cản)\n- Sản phẩm thay thế\n- Quyền lực Người mua & NCC",
                        [
                            ("Đối với một nền tảng khóa học trực tuyến trả phí, các kênh YouTube miễn phí và sách tự học thuộc áp lực nào trong mô hình 5 Áp lực của Porter?", ["Đe dọa từ sản phẩm thay thế (Threat of Substitutes)", "Quyền lực của nhà cung cấp phần cứng", "Rào cản thuế quan", "Không thuộc lực nào"], 0, "Sản phẩm thay thế giải quyết cùng nhu cầu học tập bằng một hình thức hoặc chi phí khác."),
                            ("Khi chi phí chuyển đổi (Switching Cost) của khách hàng gần như bằng 0 và có rất nhiều đối thủ giống nhau, áp lực nào tăng rất cao?", ["Quyền lực thương lượng của người mua và mức độ cạnh tranh nội bộ ngành", "Quyền lực của nhà cung cấp giảm xuống 0", "Biên lợi nhuận tự động tăng lên 90%", "Không có đối thủ nào"], 0, "Khách hàng dễ dàng rời bỏ sang đối thủ giá rẻ hơn nếu sản phẩm không tạo được sự khác biệt và gắn kết rõ rệt."),
                            ("Mục đích cốt lõi của mô hình 5 Áp lực Porter là gì?", ["Đánh giá cấu trúc cạnh tranh và mức độ hấp dẫn/khả năng sinh lời dài hạn của một ngành kinh doanh", "Tính thuế thu nhập cá nhân", "Thiết kế cơ sở dữ liệu SQL", "Kiểm thử hiệu năng CPU"], 0, "Hiểu 5 áp lực giúp doanh nghiệp chọn vị thế chiến lược giảm thiểu tác động từ các lực bất lợi."),
                        ],
                    ),
                    _lesson(
                        "Bài 4: Từ SWOT đến Ma trận Hành động TOWS & Chiến lược Đại dương Xanh",
                        "Biến bảng liệt kê SWOT tĩnh thành các phương án chiến lược cụ thể và sáng tạo thị trường mới.",
                        [
                            "Kết hợp các cặp trong **Ma trận TOWS (SO, ST, WO, WT)** để ra quyết định hành động thực sự",
                            "Áp dụng khung **ERRC (Eliminate – Reduce – Raise – Create)** của Chiến lược Đại dương Xanh",
                        ],
                        """Rất nhiều báo cáo làm xong bảng SWOT (Điểm mạnh/Yếu – Cơ hội/Thách thức) rồi... bỏ đó! **Ma trận TOWS** biến phân tích thành hành động:
- **SO (Tấn công):** Dùng Điểm mạnh tận dụng Cơ hội (VD: dùng nền tảng AI gợi ý + BI để đón sóng cá nhân hóa giáo dục).
- **WO (Cải thiện):** Tận dụng Cơ hội để khắc phục Điểm yếu (VD: mở giáo trình văn bản chuẩn + Quiz từng bài để khắc phục thiếu ngân sách quay studio).
- **ST (Phòng thủ):** Dùng Điểm mạnh giảm thiểu Thách thức.
- **WT (Sinh tồn):** Thu gọn rủi ro nơi vừa yếu vừa gặp đe dọa.

### Khung ERRC (Blue Ocean Strategy)
Thay vì đánh nhau đẫm máu trên cùng tiêu chí cũ (Đại dương Đỏ), đặt 4 câu hỏi: **Loại bỏ (Eliminate)** điều ngành làm theo thói quen nhưng khách không cần; **Giảm (Reduce)** thứ thừa; **Tăng (Raise)** yếu tố tạo giá trị vượt trội; **Tạo mới (Create)** giá trị chưa từng có.""",
                        "Giữ ranh giới chặt trong SWOT: **Strengths/Weaknesses là yếu tố NỘI BỘ** (bạn kiểm soát được), còn **Opportunities/Threats là yếu tố BÊN NGOÀI** (thị trường, pháp lý, công nghệ).",
                        "SWOT chỉ là đầu vào; ghép cặp TOWS và khung 4 hành động ERRC mới tạo ra nước đi chiến lược khác biệt.",
                        "# Bài 4: TOWS & Blue Ocean\n## Ma trận TOWS\n- SO (Tấn công) / WO (Khắc phục)\n- ST (Phòng thủ) / WT (Giảm rủi ro)\n## Blue Ocean (ERRC)\n- Eliminate / Reduce\n- Raise / Create",
                        [
                            ("Điểm khác biệt quan trọng nhất giữa phân tích SWOT cơ bản và Ma trận TOWS là gì?", ["TOWS ghép nối chủ động các yếu tố nội bộ (S/W) với ngoại cảnh (O/T) thành 4 nhóm chiến lược hành động cụ thể (SO, WO, ST, WT)", "TOWS bỏ qua hoàn toàn điểm yếu", "TOWS chỉ dùng cho kế toán thuế", "Hai công cụ không liên quan nhau"], 0, "TOWS giúp chuyển hóa danh sách nhận định tĩnh thành kế hoạch hành động rõ ràng."),
                            ("Trong khung 4 hành động ERRC của Chiến lược Đại dương Xanh, bốn chữ cái viết tắt của điều gì?", ["Eliminate (Loại bỏ), Reduce (Giảm), Raise (Tăng), Create (Tạo mới)", "Email, Reach, Revenue, Click", "Error, Retry, Recovery, Cache", "Export, Read, Run, Commit"], 0, "ERRC giúp đồng thời tạo khác biệt vượt trội và tối ưu cấu trúc chi phí để mở không gian thị trường mới."),
                            ("Yếu tố nào dưới đây thuộc nhóm 'Opportunities' (Cơ hội — yếu tố bên ngoài) chứ KHÔNG phải 'Strengths' (Điểm mạnh nội bộ)?", ["Nhu cầu tự học kỹ năng AI và dữ liệu của sinh viên tăng mạnh 40% trong năm nay", "Đội ngũ kỹ sư nội bộ giàu kinh nghiệm", "Hệ thống Gia sư AI đã xây dựng sẵn của công ty", "Văn hóa làm việc nhanh của nhóm"], 0, "Cơ hội và Thách thức đến từ môi trường bên ngoài doanh nghiệp; Điểm mạnh và Điểm yếu nằm bên trong doanh nghiệp."),
                        ],
                    ),
                    _lesson(
                        "Bài 5: Chiến lược Định giá Sản phẩm (Pricing) & Tâm lý Học Giá",
                        "Chọn mô hình định giá nắm bắt đúng giá trị tạo ra thay vì định giá cảm tính hay phá giá.",
                        [
                            "So sánh 3 cách định giá: **Cost-Plus**, **Competitor-Based** và **Value-Based Pricing**",
                            "Hiểu các mô hình định giá SaaS/EdTech: Freemium, Tiered Pricing (Gói phân tầng), Subscription vs Mua lẻ",
                        ],
                        """Định giá là đòn bẩy lợi nhuận mạnh nhất — tăng giá trung bình 1% (khi giữ nguyên sản lượng) thường làm tăng lợi nhuận ròng tới **8–11%**!

### 3 Phương pháp định giá
1. **Cost-Plus (Chi phí + biên lãi):** dễ tính nhưng với phần mềm/khóa học số (chi phí biên gần bằng 0) sẽ bỏ lỡ giá trị rất lớn.
2. **Competitor-Based (Theo đối thủ):** an toàn ngắn hạn nhưng dễ kéo nhau vào cuộc đua xuống đáy.
3. **Value-Based Pricing (Theo giá trị cảm nhận của khách hàng):** định giá dựa trên kết quả sản phẩm mang lại (VD: giúp sinh viên đạt IELTS 7.5 hoặc nhận việc lương cao hơn).

### Thiết kế Bảng giá 3 Gói (Good – Better – Best)
Tận dụng **Hiệu ứng Neo giá (Price Anchoring)**: gói Cao cấp làm mốc so sánh giúp gói Tiêu chuẩn ở giữa trở nên cực kỳ hợp lý và chiếm tỷ trọng chọn mua cao nhất.""",
                        "Giảm giá liên tục quanh năm (mọi ngày đều 'Flash Sale -80% cuối cùng') sẽ phá hủy niềm tin về giá gốc và huấn luyện khách hàng không bao giờ mua giá niêm yết.",
                        "Ưu tiên định giá theo giá trị (Value-Based), kết hợp khóa miễn phí phễu (Freemium) để khách trải nghiệm chất lượng trước khi mua gói cao hơn.",
                        "# Bài 5: Pricing Strategy\n## 3 Cách tiếp cận\n- Cost-Plus\n- Competitor-Based\n- Value-Based (Tối ưu nhất)\n## Mô hình\n- Freemium & Mua lẻ\n- Tiered (Good-Better-Best)",
                        [
                            ("Tại sao phương pháp định giá Cost-Plus (cộng phần trăm vào chi phí sản xuất mỗi bản sao) thường kém hiệu quả cho phần mềm SaaS và khóa học trực tuyến?", ["Vì chi phí biên để phục vụ thêm 1 người dùng số gần như rất nhỏ, nên định giá theo chi phí sẽ bỏ lỡ phần lớn giá trị thực tế tạo ra cho khách hàng", "Vì phần mềm không có chi phí cố định", "Vì khách hàng không biết số tiền", "Do quy định kế toán cấm bán phần mềm"], 0, "Sản phẩm số có chi phí R&D cố định ban đầu và chi phí phân phối biên thấp; Value-Based Pricing phản ánh đúng giá trị hơn."),
                            ("Vai trò chiến lược của các khóa học miễn phí (Freemium, 0đ) trong danh mục 40 khóa học là gì?", ["Giảm rào cản trải nghiệm ban đầu để học viên tự kiểm chứng chất lượng bài giảng, từ đó tăng niềm tin mua các khóa chuyên sâu trả phí", "Để lỗ càng nhiều càng tốt", "Thay thế toàn bộ doanh thu", "Ẩn các khóa trả phí"], 0, "Freemium là công cụ mở phễu và chứng minh chất lượng cực mạnh cho sản phẩm số."),
                            ("Hiệu ứng Neo giá (Price Anchoring) trong bảng giá 3 gói (Cơ bản – Phổ biến – Cao cấp) hoạt động như thế nào?", ["Mức giá cao của gói Cao cấp tạo mốc tham chiếu giúp gói Phổ biến ở giữa trở nên hấp dẫn và hợp lý hơn hẳn về mặt giá trị", "Luôn chọn gói đắt nhất 100%", "Giấu toàn bộ giá tiền", "Bắt khách hàng tự gõ giá"], 0, "Thiết kế phân tầng rõ ràng giúp phục vụ nhiều mức sẵn sàng chi trả (WTP) khác nhau trên thị trường."),
                        ],
                    ),
                ],
            },
            {
                "title": "Chương 2: Tài chính Vận hành, Thực thi OKR & Quản trị Rủi ro (Bài 6–10)",
                "description": "Đảm bảo chiến lược đi vào thực thi kỷ luật, có lãi trên từng đơn vị và quản lý rủi ro tốt.",
                "lessons": [
                    _lesson(
                        "Bài 6: Unit Economics, Điểm Hòa vốn (Break-Even) & Đòn bẩy Vận hành",
                        "Kiểm tra xem mô hình kinh doanh có thực sự có lãi khi mở rộng quy mô hay không.",
                        [
                            "Phân biệt **Chi phí Cố định (Fixed Cost)**, **Chi phí Biến đổi (Variable Cost)** và **Số dư Đảm phí (Contribution Margin)**",
                            "Tính nhanh **Điểm Hòa vốn (Break-Even Point)** trước khi tung sản phẩm hoặc chiến dịch mới",
                        ],
                        """### Công thức Điểm Hòa vốn cực kỳ thực dụng
- **Số dư đảm phí đơn vị ($CM$):** $\\text{Giá bán} - \\text{Chi phí biến đổi/đơn}$ (phí cổng thanh toán, chia sẻ giảng viên, chi phí API AI mỗi học viên).
- **Sản lượng hòa vốn:** $\\text{BEP} = \\frac{\\text{Tổng Chi phí Cố định (Server, Nhân sự, Văn phòng)}}{\\text{Số dư đảm phí đơn vị}}$

### Ví dụ nhanh
Nếu chi phí cố định 1 tháng là **60.000.000đ**, giá bán trung bình 1 khóa là **300.000đ**, chi phí biến đổi/đơn là **60.000đ** → $CM = 240.000\\text{đ}$ → cần bán **250 đơn/tháng** để hòa vốn. Từ đơn thứ 251 trở đi, mỗi đơn mang lại 240.000đ lợi nhuận trực tiếp (**Đòn bẩy vận hành** cao của sản phẩm số)!""",
                        "Nếu Số dư đảm phí đơn vị bị âm (chi phí khuyến mãi + phí quảng cáo + chi phí AI cao hơn giá bán), mở rộng quy mô chỉ làm doanh nghiệp phá sản nhanh hơn!",
                        "Hiểu Unit Economics và Điểm Hòa vốn giúp nhà quản trị biết chính xác ngưỡng doanh số an toàn và sức mạnh đòn bẩy của sản phẩm số.",
                        "# Bài 6: Unit Economics\n## Chi phí\n- Fixed Cost vs Variable Cost\n- Contribution Margin (CM)\n## Hòa vốn\n- BEP = Fixed Cost / CM\n- Operating Leverage",
                        [
                            ("Một nền tảng có chi phí cố định 50.000.000đ/tháng, giá bán khóa học 250.000đ và chi phí biến đổi 50.000đ/đơn. Cần bán tối thiểu bao nhiêu đơn mỗi tháng để hòa vốn?", ["100 đơn", "200 đơn", "250 đơn", "500 đơn"], 2, "Số dư đảm phí CM = 250.000 − 50.000 = 200.000đ/đơn. BEP = 50.000.000 / 200.000 = 250 đơn."),
                            ("Chi phí nào sau đây là Chi phí Biến đổi (Variable Cost) tăng tỷ lệ thuận theo số lượng giao dịch/học viên?", ["Phí giao dịch cổng thanh toán (VNPay/MoMo) và chi phí gọi AI API theo lượt sử dụng của học viên", "Tiền thuê văn phòng cố định hàng tháng", "Lương cố định giám đốc", "Chi phí đăng ký tên miền hàng năm"], 0, "Chi phí biến đổi thay đổi trực tiếp theo sản lượng giao dịch hoặc mức tiêu thụ của từng người dùng."),
                            ("Vì sao doanh nghiệp phần mềm và EdTech thường có 'Đòn bẩy vận hành' (Operating Leverage) rất cao?", ["Phần lớn chi phí là cố định ban đầu, nên sau khi vượt qua điểm hòa vốn, phần lớn doanh thu tăng thêm chuyển thẳng thành lợi nhuận", "Vì không bao giờ cần máy chủ", "Vì chi phí biến đổi chiếm 99% doanh thu", "Do không cần khách hàng"], 0, "Cấu trúc chi phí cố định cao + chi phí biên thấp tạo biên lợi nhuận mở rộng rất nhanh khi đạt quy mô."),
                        ],
                    ),
                    _lesson(
                        "Bài 7: Quản trị Mục tiêu OKR (Objectives & Key Results) Thực chiến",
                        "Liên kết chiến lược cấp công ty tới công việc hàng tuần của từng nhóm mà không rơi vào 'danh sách việc làm'.",
                        [
                            "Viết **Objective** truyền cảm hứng (định tính) và 3–4 **Key Results** đo được bằng kết quả đầu ra (**Outcome**, không phải Output)",
                            "Thiết lập nhịp kiểm tra hàng tuần (Weekly Check-in) và chấm điểm cuối quý (0.0 – 1.0)",
                        ],
                        """### Sai lầm kinh điển: Nhầm Output (Đầu việc) với Outcome (Kết quả)
- **Kém (Danh sách việc làm):** *KR1: Viết 10 bài blog. KR2: Chạy 5 chiến dịch quảng cáo.* (Làm xong hết nhưng có thể... 0 đơn hàng!)
- **Chuẩn OKR (Kết quả đo được):**
  - **Objective:** *Biến Learning Hub thành nền tảng tự học CNTT & AI được sinh viên yêu thích nhất.*
  - **KR1:** Tăng tỷ lệ hoàn thành khóa học trong 30 ngày từ 42% lên **60%**.
  - **KR2:** Tăng điểm đánh giá khóa học trung bình lên **≥ 4.6/5.0** trên tối thiểu 200 lượt đánh giá.
  - **KR3:** Đạt doanh thu ròng quý **250 triệu đồng** với tỷ lệ hoàn tiền < 5%.

Nhịp vận hành: **Check-in 15 phút mỗi tuần** cập nhật tiến độ + mức độ tự tin (Xanh/Vàng/Đỏ) để tháo gỡ trở ngại ngay, không đợi hết quý mới tổng kết!""",
                        "Không gắn trực tiếp điểm OKR tham vọng (Stretch OKR) vào công thức trừ lương thưởng — làm vậy nhân viên sẽ chỉ đặt mục tiêu siêu dễ để đạt 100% (sandbagging) thay vì bứt phá.",
                        "OKR hiệu quả giữ tập trung (tối đa 3 O × 3–4 KR đo Outcome) và sống động nhờ nhịp check-in hàng tuần.",
                        "# Bài 7: OKR Thực chiến\n## Cấu trúc\n- Objective (Định tính, truyền cảm hứng)\n- Key Results (Định lượng Outcome)\n## Vận hành\n- Weekly Check-in (Xanh/Vàng/Đỏ)\n- Tách Stretch OKR khỏi phạt lương",
                        [
                            ("Key Result (KR) nào sau đây được viết chuẩn theo hướng Kết quả (Outcome) thay vì Đầu việc (Output)?", ["Gửi 20 email marketing trong tháng", "Tăng tỷ lệ chuyển đổi xem sang mua 7 ngày từ 15% lên 24%", "Tổ chức 4 buổi họp nhóm", "Viết 5 tài liệu nội bộ"], 1, "Key Result phải đo sự thay đổi thực sự về hành vi khách hàng hoặc kết quả kinh doanh."),
                            ("Vì sao các chuyên gia OKR khuyên KHÔNG nên gắn trực tiếp điểm số của Stretch OKR (mục tiêu tham vọng) vào việc thưởng/phạt lương?", ["Để khuyến khích đội ngũ dám đặt mục tiêu đột phá thay vì đặt mục tiêu quá thấp cho an toàn (sandbagging)", "Vì OKR không dùng con số", "Vì nhân viên không cần lương", "Để không ai đo tiến độ"], 0, "Trong văn hóa OKR tham vọng, đạt 0.7/1.0 cho một mục tiêu lớn đã được xem là thành công đáng khích lệ."),
                            ("Số lượng Objective mỗi quý cho một nhóm nên giữ ở mức nào để đảm bảo sự tập trung cao nhất?", ["Khoảng 2 đến 3 Objectives trọng tâm (mỗi O có 3–4 Key Results)", "15 đến 20 Objectives cùng lúc", "50 Objectives", "0 Objectives"], 0, "Nếu mọi thứ đều là ưu tiên số 1 thì thực chất chẳng có gì là ưu tiên cả."),
                        ],
                    ),
                    _lesson(
                        "Bài 8: Ra quyết định bằng Dữ liệu BI & Khung Cây Chỉ số (KPI Tree)",
                        "Phân rã mục tiêu doanh thu thành các đòn bẩy vận hành cụ thể mà từng nhóm tác động được.",
                        [
                            "Xây dựng **Driver / KPI Tree**: $\\text{Thu ròng} = \\text{Lượt xem} \\times \\text{CVR 7 ngày} \\times \\text{Giá TB} \\times (1 - \\text{Tỷ lệ hoàn tiền})$",
                            "Kết hợp dữ liệu định lượng BI với bối cảnh định tính để tránh quyết định máy móc sai lệch",
                        ],
                        """Khi doanh thu tháng giảm 15%, nhìn con số tổng không biết phải sửa từ đâu. **KPI Tree** phân rã ngay lập tức:
```
Thu ròng (Net Receipts)
 ├── Lượt xem khóa học (Traffic)
 ├── × Tỷ lệ chuyển đổi 7 ngày (Conversion Rate)
 ├── × Giá trị đơn hàng trung bình (AOV)
 └── × (1 − Tỷ lệ hoàn tiền)
```
Chỉ trong 2 phút kiểm tra từng nhánh trên Dashboard BI D2/D3, bạn biết ngay nguyên nhân là do **Traffic giảm** (Marketing), **CVR giảm** (Trang khóa học/Thanh toán) hay **Hoàn tiền tăng** (Chất lượng khóa học)!""",
                        "Cẩn thận với **Định luật Goodhart**: *'Khi một chỉ số đo lường trở thành mục tiêu bị ép cứng, nó không còn là chỉ số đo lường tốt nữa'* (VD: ép chỉ tiêu số lượng khóa học tạo ra dễ dẫn đến hàng chục khóa rỗng kém chất lượng!). Hãy luôn đặt thêm **Chỉ số bảo vệ (Guardrail Metrics)** đi kèm.",
                        "KPI Tree liên kết trực tiếp công việc hàng ngày của từng phòng ban với kết quả tài chính chung, còn Guardrail Metrics bảo vệ chất lượng bền vững.",
                        "# Bài 8: KPI Tree & BI Decisions\n## Phân rã\n- Net = Views × CVR × AOV × (1-Refund)\n- Chẩn đoán nhanh điểm sụt\n## Bảo vệ\n- Tránh Định luật Goodhart\n- Luôn có Guardrail Metrics",
                        [
                            ("Lợi ích lớn nhất của việc xây dựng Cây chỉ số (KPI / Driver Tree) là gì?", ["Phân rã một mục tiêu tổng (như Thu ròng) thành các chỉ số thành phần có thể hành động, giúp chẩn đoán chính xác nhánh nào đang gây biến động", "Làm phức tạp thêm báo cáo", "Thay thế hoàn toàn kế toán", "Bỏ qua tỷ lệ hoàn tiền"], 0, "KPI Tree giúp xác định đòn bẩy có tác động lớn nhất và phân rõ trách nhiệm từng bộ phận."),
                            ("Định luật Goodhart cảnh báo rủi ro nào trong quản trị bằng KPI?", ["Khi bị ép đạt một chỉ số đơn lẻ bằng mọi giá, người thực hiện có thể tối ưu hình thức gây hại đến chất lượng thực (VD: tạo nhiều khóa rỗng để đủ KPI số lượng)", "Mọi KPI luôn tăng trưởng mãi mãi", "Không bao giờ nên đo lường dữ liệu", "Chi phí luôn bằng 0"], 0, "Giải pháp là ghép cặp chỉ số mục tiêu với Guardrail Metrics (như đánh giá sao, tỷ lệ hoàn tiền, tỷ lệ hoàn thành)."),
                            ("Trong bài toán tối ưu tỷ lệ chuyển đổi mua khóa học, chỉ số nào dưới đây là một 'Guardrail Metric' (chỉ số bảo vệ) hợp lý?", ["Tỷ lệ hoàn tiền (Refund Rate) và điểm đánh giá trung bình của học viên", "Số lần bấm chuột ngẫu nhiên", "Độ dài tên miền", "Số lượng màu nền"], 0, "Nếu chuyển đổi tăng nhờ quảng cáo thổi phồng nhưng tỷ lệ hoàn tiền vọt lên 25%, Guardrail Metric sẽ báo động ngay."),
                        ],
                    ),
                    _lesson(
                        "Bài 9: Mô hình Kinh doanh B2C, B2B & Chiến lược Mở rộng Quy mô (Scaling)",
                        "Hiểu sự khác biệt khi bán cho cá nhân vs bán cho doanh nghiệp/trường đại học.",
                        [
                            "So sánh chu kỳ bán hàng, giá trị hợp đồng và yêu cầu sản phẩm giữa **B2C** và **B2B**",
                            "Nhận diện thời điểm đúng để mở rộng quy mô (**Premature Scaling** là nguyên nhân hàng đầu khiến startup thất bại)",
                        ],
                        """### So sánh B2C vs B2B trong EdTech
| Tiêu chí | B2C (Sinh viên cá nhân) | B2B (Doanh nghiệp / Trường ĐH) |
|---|---|---|
| **Quyết định mua** | Nhanh (vài phút – vài ngày) | Dài (vài tuần – vài tháng, nhiều bên duyệt) |
| **Giá trị hợp đồng** | Nhỏ (150k – 500k/khóa) | Lớn (hàng chục – hàng trăm triệu/năm) |
| **Yêu cầu cốt lõi** | Trải nghiệm mượt, giá hợp lý, học nhanh hiểu ngay | Quản lý phân quyền nhóm, báo cáo BI tiến độ nhân sự, hóa đơn VAT, bảo mật |

### Tránh bẫy Premature Scaling (Mở rộng quá sớm)
Đốt tiền tuyển 30 nhân sự và chạy quảng cáo toàn quốc trước khi chứng minh Retention tốt và Unit Economics dương là lỗi chết người số 1 của các dự án khởi nghiệp.""",
                        "Nhiều sản phẩm B2B thành công ngày nay đi theo mô hình **PLG (Product-Led Growth)**: người dùng cá nhân tự dùng thử miễn phí thấy cực tốt → đề xuất trưởng phòng mua gói Team/Enterprise cho cả công ty!",
                        "Chọn đúng kênh Go-to-Market theo mô hình B2C/B2B và chỉ nhấn ga mở rộng sau khi đã kiểm chứng Retention và Unit Economics.",
                        "# Bài 9: B2C, B2B & Scaling\n## So sánh\n- B2C (Nhanh, số đông)\n- B2B (Hợp đồng lớn, cần BI & quản trị)\n## Mở rộng\n- Tránh Premature Scaling\n- Product-Led Growth (PLG)",
                        [
                            ("Nguyên nhân hàng đầu khiến nhiều startup công nghệ thất bại dù gọi được vốn đầu tư là gì?", ["Premature Scaling (mở rộng chi tiêu nhân sự & marketing quá sớm trước khi đạt Product-Market Fit và Unit Economics lành mạnh)", "Hỏi ý kiến khách hàng quá kỹ", "Giữ chi phí vận hành tinh gọn", "Đo lường Retention chặt chẽ"], 0, "Phóng đại một mô hình chưa khớp thị trường chỉ khuếch đại tốc độ đốt tiền."),
                            ("Khách hàng B2B (doanh nghiệp mua gói đào tạo cho 200 nhân viên) thường đòi hỏi tính năng nào hơn hẳn người học B2C cá nhân?", ["Bảng điều khiển quản lý tiến độ nhân sự (BI Analytics), xuất hóa đơn/chứng từ, phân quyền quản trị và cam kết bảo mật", "Chỉ cần nút đổi hình nền", "Không cần báo cáo tiến độ", "Thanh toán ẩn danh không hóa đơn"], 0, "Người trả tiền (HR/Giám đốc) trong B2B khác với người học trực tiếp, nên họ cần công cụ đo lường ROI đào tạo."),
                            ("Product-Led Growth (PLG) là chiến lược tăng trưởng dựa trên cơ chế nào?", ["Để chính trải nghiệm sản phẩm (dùng thử miễn phí/Freemium) thuyết phục người dùng tự chuyển đổi sang trả phí và lan tỏa trong tổ chức", "Cấm người dùng xem sản phẩm trước khi ký hợp đồng 1 năm", "Chỉ bán qua gọi điện thoại ngẫu nhiên", "Tắt hoàn toàn trang đăng ký tự phục vụ"], 0, "PLG giúp hạ thấp đáng kể chi phí bán hàng (CAC) cho cả B2C lẫn B2B."),
                        ],
                    ),
                    _lesson(
                        "Bài 10: Quản trị Rủi ro Kinh doanh, Phân tích Kịch bản & Kế hoạch Dự phòng",
                        "Chủ động nhận diện các mối đe dọa lớn trước khi khủng hoảng xảy ra.",
                        [
                            "Xây dựng **Ma trận Rủi ro (Xác suất × Tác động)** cho 4 nhóm: Thị trường, Tài chính, Công nghệ/Bảo mật và Pháp lý",
                            "Áp dụng kỹ thuật **Pre-Mortem** và lập 3 kịch bản tài chính (Cơ sở – Lạc quan – Thận trọng)",
                        ],
                        """### Kỹ thuật Pre-Mortem (Khám nghiệm trước khi khởi chạy)
Trước khi triển khai một dự án lớn, hãy tập hợp cả nhóm và giả định: *"Giả sử 1 năm sau dự án này thất bại hoàn toàn. Mỗi người hãy viết ra 3 lý do khả dĩ nhất dẫn tới thất bại đó!"*
Kỹ thuật đơn giản này phá vỡ tâm lý lạc quan tập thể (Groupthink) và lôi ra ánh sáng những rủi ro chết người khi vẫn còn kịp phòng ngừa!

### 4 Chiến lược ứng phó rủi ro
1. **Tránh (Avoid):** không dùng nguồn tài nguyên vi phạm bản quyền.
2. **Giảm thiểu (Mitigate):** đa dạng hóa nhiều nhà cung cấp AI/thanh toán, sao lưu DB PITR hàng ngày.
3. **Chuyển giao (Transfer):** dùng cổng thanh toán đạt chuẩn PCI-DSS thay vì tự lưu số thẻ tín dụng.
4. **Chấp nhận (Accept):** rủi ro xác suất cực thấp và thiệt hại nhỏ hơn chi phí phòng chống.""",
                        "Luôn duy trì **quỹ dự phòng dòng tiền (Cash Runway)** tối thiểu 6 tháng chi phí cố định và kiểm thử kịch bản xấu (doanh thu giảm 40% trong 3 tháng) để doanh nghiệp không bị đứt gãy bất ngờ.",
                        "Quản trị rủi ro chủ động (Ma trận Rủi ro + Pre-Mortem + Kịch bản tài chính) giúp doanh nghiệp vững vàng trước biến động và tự tin nắm bắt cơ hội.",
                        "# Bài 10: Risk Management\n## Nhận diện\n- Ma trận Xác suất × Tác động\n- Kỹ thuật Pre-Mortem\n## 4 Ứng phó\n- Avoid / Mitigate\n- Transfer / Accept",
                        [
                            ("Kỹ thuật 'Pre-Mortem' trong quản trị dự án và chiến lược là gì?", ["Giả định dự án đã thất bại trong tương lai để cả đội cùng truy ngược tìm ra các rủi ro tiềm ẩn và lập phương án phòng ngừa ngay từ đầu", "Chờ dự án phá sản xong mới họp kiểm điểm", "Cấm thành viên nêu ý kiến phản biện", "Chỉ lập kịch bản lạc quan nhất"], 0, "Pre-Mortem tạo không gian an toàn tâm lý để mọi người nói thẳng các nguy cơ trước khi quá muộn."),
                            ("Việc tích hợp cổng thanh toán đạt chuẩn PCI-DSS (như VNPay, Stripe) thay vì tự lưu trữ số thẻ tín dụng trên máy chủ riêng thuộc chiến lược ứng phó rủi ro nào?", ["Chuyển giao & Giảm thiểu rủi ro (Transfer / Mitigate)", "Bỏ mặc rủi ro", "Tạo thêm rủi ro bảo mật", "Không liên quan đến rủi ro"], 0, "Ủy thác xử lý dữ liệu thẻ cho đơn vị chuyên trách giúp giảm mạnh trách nhiệm pháp lý và nguy cơ rò rỉ."),
                            ("Trong Ma trận Rủi ro (Xác suất × Tác động), nhóm rủi ro nào cần được ưu tiên xử lý và giám sát chặt chẽ nhất?", ["Nhóm có Xác suất xảy ra cao VÀ Mức độ tác động thiệt hại lớn", "Nhóm có xác suất gần 0 và thiệt hại không đáng kể", "Chỉ các rủi ro về màu sắc văn phòng", "Xử lý ngẫu nhiên"], 0, "Phân loại theo Xác suất × Tác động giúp dồn nguồn lực hữu hạn vào các nguy cơ sống còn trước."),
                        ],
                    ),
                ],
            },
        ],
        "assignment": {
            "title": "Bài tập tổng hợp: Hồ sơ Chiến lược 1 Trang cho Sản phẩm Số của Bạn",
            "description": "Hoàn thiện Business Model Canvas, Ma trận TOWS, tính Điểm Hòa vốn và bộ OKR quý tới.",
            "instructions": (
                "1. Điền đầy đủ 9 khối Business Model Canvas và Value Proposition Canvas cho 1 ý tưởng sản phẩm số (hoặc nền tảng Learning Hub).\n"
                "2. Lập 4 phương án chiến lược từ Ma trận TOWS (SO, WO, ST, WT) và tính Điểm Hòa vốn (BEP) với giả định chi phí cụ thể.\n"
                "3. Đề xuất 2 Objectives × 3 Key Results (chuẩn Outcome) kèm 2 Guardrail Metrics và 3 rủi ro hàng đầu từ bài tập Pre-Mortem."
            ),
        },
    },
    # ─── 39. STOCK INVESTING, RISK MANAGEMENT & PORTFOLIO ─────────────────
    {
        "title": "Phân tích Đầu tư Chứng khoán, Quản trị Rủi ro & Xây dựng Danh mục",
        "category_name": "Tài chính",
        "price_vnd": 199000,
        "level": "BEGINNER",
        "language": "vi",
        "thumbnail_video": None,
        "description": (
            "Cẩm nang đầu tư nền tảng, thực tế và kỷ luật bằng văn bản dành cho nhà đầu tư cá nhân muốn tích sản dài hạn "
            "thay vì đánh bạc theo tin đồn. Gồm 10 bài học chi tiết kèm 10 bài Quiz kiểm chứng: Lãi kép, Phân tích cơ bản, "
            "P/E & P/B, Lợi thế cạnh tranh (Moat), An toàn nợ, Phân bổ tài sản, DCA, Tâm lý hành vi và Quản trị rủi ro."
        ),
        "requirements": "Không yêu cầu kiến thức tài chính sâu. Nội dung mang tính giáo dục nền tảng, không phải khuyến nghị mua bán mã cụ thể.",
        "learning_outcomes": [
            "Đọc hiểu sức khỏe doanh nghiệp niêm yết qua tăng trưởng doanh thu, biên lợi nhuận, ROE và đòn bẩy nợ",
            "Sử dụng đúng các hệ số định giá P/E, P/B, EV/EBITDA và nhận diện lợi thế cạnh tranh bền vững (Economic Moat)",
            "Xây dựng danh mục đa dạng hóa, áp dụng đầu tư định kỳ (DCA), kiểm soát cảm xúc FOMO và quản trị rủi ro kỷ luật",
        ],
        "tags": ["Đầu tư chứng khoán", "Quản trị rủi ro", "Danh mục đầu tư", "DCA", "Phân tích cơ bản"],
        "sections": [
            {
                "title": "Chương 1: Nền tảng Đầu tư & Phân tích Cơ bản Doanh nghiệp (Bài 1–5)",
                "description": "Hiểu giá trị thật đằng sau mỗi cổ phiếu và cách định giá hợp lý.",
                "lessons": [
                    _lesson(
                        "Bài 1: Bản chất Cổ phiếu, Lãi kép (Quy tắc 72) & Quan hệ Rủi ro – Lợi suất",
                        "Đặt nền móng tư duy sở hữu doanh nghiệp dài hạn thay vì coi cổ phiếu là tấm vé số nhảy giá.",
                        [
                            "Hiểu cổ phiếu là **quyền sở hữu một phần doanh nghiệp thật** và nguồn gốc lợi suất dài hạn",
                            "Áp dụng **Quy tắc 72** để ước lượng thời gian nhân đôi tài sản nhờ lãi kép và hiểu tác động bào mòn của lạm phát",
                        ],
                        """### Quy tắc 72 kỳ diệu
Số năm để tài sản tăng gấp đôi xấp xỉ bằng $\\frac{72}{\\text{Lãi suất/năm (\\%)}}$:
- Gửi tiết kiệm 6%/năm → mất ~**12 năm** để nhân đôi (nhưng lạm phát 3–4%/năm bào mòn đáng kể sức mua thực!).
- Đầu tư tăng trưởng bền vững 12%/năm → chỉ mất ~**6 năm** để nhân đôi; sau 24 năm tài sản tăng tới **$2^4 = 16$ lần**!

### Nguyên lý Rủi ro – Lợi suất
Không tồn tại kênh đầu tư nào "lợi nhuận cam kết 30%/tháng, rủi ro bằng 0%" — đó 100% là dấu hiệu lừa đảo (Ponzi). Lợi suất kỳ vọng cao hơn luôn đi kèm biên độ biến động lớn hơn trong ngắn hạn.""",
                        "Đừng bắt đầu đầu tư cổ phiếu bằng tiền vay nóng hoặc tiền cần dùng trong 6 tháng tới (tiền học phí, tiền thuê nhà) — biến động ngắn hạn sẽ ép bạn bán cắt lỗ đúng đáy!",
                        "Bắt đầu sớm + duy trì kỷ luật + hiểu rõ bản chất doanh nghiệp giúp lãi kép làm việc mạnh mẽ cho bạn trong nhiều thập kỷ.",
                        "# Bài 1: Nền tảng Đầu tư\n## Lãi kép\n- Quy tắc 72 (72 / r%)\n- Thời gian là đòn bẩy lớn nhất\n## Kỷ luật\n- Cổ phiếu = Phần doanh nghiệp\n- Cảnh giác cam kết lãi phi lý",
                        [
                            ("Theo Quy tắc 72, nếu danh mục đầu tư đạt tỷ suất sinh lời trung bình 9%/năm, cần xấp xỉ bao nhiêu năm để số vốn tăng gấp đôi?", ["4 năm", "8 năm", "18 năm", "36 năm"], 1, "72 / 9 = 8 năm."),
                            ("Trong dài hạn, yếu tố cốt lõi nào quyết định giá trị thực sự của một cổ phiếu?", ["Khả năng tạo ra lợi nhuận và dòng tiền tăng trưởng bền vững của doanh nghiệp đó", "Tin đồn trên hội nhóm chat mỗi buổi sáng", "Độ ngắn của mã chứng khoán 3 chữ cái", "Màu sắc của ứng dụng giao dịch"], 0, "Trong ngắn hạn thị trường chịu tác động bởi cảm xúc, nhưng trong dài hạn giá cổ phiếu luôn phản ánh giá trị nội tại doanh nghiệp."),
                            ("Nguồn tiền nào TUYỆT ĐỐI KHÔNG nên dùng để đầu tư cổ phiếu biến động ngắn hạn?", ["Tiền nhàn rỗi chưa cần dùng trong 3–5 năm tới", "Quỹ khẩn cấp sinh hoạt hoặc tiền vay lãi suất cao cần trả sau 2 tháng", "Khoản tiết kiệm dài hạn hàng tháng", "Quỹ hưu trí dài hạn"], 1, "Dùng tiền ngắn hạn hoặc vay nóng khiến bạn mất quyền kiên nhẫn và buộc phải bán tháo khi thị trường điều chỉnh."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 2: Phân tích Cơ bản — Tăng trưởng Doanh thu, Biên Lợi nhuận & ROE/ROIC",
                        "Nhanh chóng lọc ra các doanh nghiệp kinh doanh hiệu quả thực sự từ bảng kết quả kinh doanh.",
                        [
                            "Đọc 3 tầng biên lợi nhuận: **Biên gộp (Gross Margin)**, **Biên hoạt động (Operating Margin)** và **Biên ròng (Net Margin)**",
                            "Hiểu **ROE** (Lợi nhuận trên Vốn chủ sở hữu) và phân biệt ROE cao nhờ kinh doanh giỏi vs nhờ vay nợ quá mức",
                        ],
                        """### 4 Chỉ số sàng lọc doanh nghiệp chất lượng
1. **Tăng trưởng Doanh thu & Lợi nhuận ổn định** qua ít nhất 3–5 năm (không trồi sụt thất thường chỉ nhờ 1 năm bán đất đột biến).
2. **Biên lợi nhuận gộp cao & ổn định:** chứng tỏ sản phẩm có quyền định giá tốt, không bị ép giá nguyên liệu dễ dàng.
3. **ROE ≥ 15% duy trì nhiều năm:** doanh nghiệp sử dụng vốn cổ đông hiệu quả để tái đầu tư sinh lời kép.
4. **Phân tích DuPont cho ROE:** $\\text{ROE} = \\text{Biên ròng} \\times \\text{Vòng quay tài sản} \\times \\text{Đòn bẩy tài chính}$ → luôn kiểm tra xem ROE cao đến từ **biên lợi nhuận tốt** hay do **vay nợ cực cao**!""",
                        "Cảnh giác với doanh nghiệp báo lãi ròng tăng vọt 1 năm nhờ 'thu nhập khác' (bán tài sản, đánh giá lại khoản đầu tư) trong khi doanh thu cốt lõi lại đi ngang hoặc giảm.",
                        "Doanh nghiệp chất lượng sở hữu tăng trưởng doanh thu thật, biên lợi nhuận gộp bền vững, dòng tiền kinh doanh dương và ROE cao với nợ hợp lý.",
                        "# Bài 2: Fundamental Analysis\n## Hiệu quả kinh doanh\n- Biên gộp / Biên ròng\n- ROE ≥ 15% & ROIC\n## Phân tích DuPont\n- Biên ròng × Vòng quay × Đòn bẩy",
                        [
                            ("Tại sao nhà đầu tư cần phân tích DuPont khi thấy một công ty có chỉ số ROE rất cao (ví dụ 30%)?", ["Để kiểm tra xem ROE cao đến từ hiệu quả kinh doanh (biên lợi nhuận/vòng quay) hay do công ty đang vay nợ quá mức (đòn bẩy rủi ro)", "Để tính thuế VAT", "Để ẩn doanh thu", "Vì ROE cao luôn là xấu"], 0, "Công ty vay nợ quá nhiều có thể tạo ROE cao lúc thuận lợi nhưng rất dễ gặp rủi ro mất thanh khoản khi lãi suất tăng."),
                            ("Biên lợi nhuận gộp (Gross Margin) ổn định ở mức cao qua nhiều năm thường phản ánh điều gì?", ["Sản phẩm/dịch vụ của doanh nghiệp có giá trị khác biệt và sức mạnh định giá tốt trước đối thủ", "Công ty đang bán lỗ dưới giá vốn", "Công ty không bán được hàng", "Chi phí quảng cáo bằng 0"], 0, "Doanh nghiệp có thương hiệu mạnh hoặc sản phẩm độc đáo thường giữ được biên gộp cao và ít bị bào mòn."),
                            ("Dấu hiệu nào sau đây cần kiểm tra kỹ khi thấy Lợi nhuận sau thuế tăng đột biến 80% trong 1 năm?", ["Doanh thu cốt lõi không tăng mà lợi nhuận chủ yếu đến từ khoản thu nhập tài chính hoặc bán tài sản một lần (không lặp lại)", "Doanh thu và dòng tiền hoạt động kinh doanh cùng tăng trưởng tương ứng", "Số lượng khách hàng tăng đều 3 năm liên tiếp", "Biên gộp cải thiện bền vững"], 0, "Lợi nhuận bất thường một lần không phản ánh năng lực kiếm tiền lặp lại trong tương lai."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 3: Các Hệ số Định giá Cốt lõi — P/E, P/B, PEG & EV/EBITDA",
                        "Phân biệt doanh nghiệp tốt với cổ phiếu có giá mua hợp lý — không mua quá đắt!",
                        [
                            "Tính và diễn giải **P/E**, **P/B**, **PEG** và **EV/EBITDA** theo đặc thù từng ngành",
                            "Nhận diện **Bẫy Giá trị (Value Trap)**: cổ phiếu P/E rất thấp nhưng doanh nghiệp đang suy thoái",
                        ],
                        """Một công ty tuyệt vời nhưng mua ở mức giá quá đắt vẫn có thể là một khoản đầu tư tồi trong nhiều năm!
- **P/E (Price / Earnings):** bạn đang trả bao nhiêu đồng cho 1 đồng lợi nhuận năm nay. So sánh P/E với **trung bình 5 năm của chính công ty** và **các đối thủ cùng ngành**!
- **PEG = (P/E) / Tốc độ tăng trưởng EPS (%):** điều chỉnh P/E theo tăng trưởng (PEG quanh ~1 thường hấp dẫn hơn P/E thấp nhưng tăng trưởng 0%).
- **P/B (Price / Book Value):** đặc biệt hữu ích cho ngành **Ngân hàng, Chứng khoán, Bất động sản** (tài sản tài chính phản ánh gần giá trị thị trường).
- **EV/EBITDA:** tính cả nợ vay (Enterprise Value), giúp so sánh công bằng hai công ty có mức vay nợ khác nhau.""",
                        "Cảnh giác **Bẫy Giá trị (Value Trap)**: cổ phiếu ngành chu kỳ (thép, vận tải biển) thường có P/E cực thấp (3–4x) ngay tại **ĐỈNH lợi nhuận chu kỳ**, trước khi lợi nhuận lao dốc ở năm kế tiếp!",
                        "Luôn chọn đúng hệ số định giá theo ngành (P/E, PEG cho tăng trưởng; P/B cho ngân hàng; EV/EBITDA cho công nghiệp) và không bao giờ chỉ nhìn mỗi P/E rẻ.",
                        "# Bài 3: Valuation Ratios\n## Hệ số chính\n- P/E & PEG (Tăng trưởng)\n- P/B (Ngân hàng/Tài chính)\n- EV/EBITDA (Tính cả nợ)\n## Cẩn trọng\n- Bẫy Value Trap ngành chu kỳ",
                        [
                            ("Hệ số định giá nào thường được sử dụng phổ biến nhất khi định giá cổ phiếu ngành Ngân hàng?", ["P/B (Giá trên Giá trị sổ sách) kết hợp với ROE", "Chỉ dùng doanh thu bán lẻ", "Số lượng chi nhánh vật lý", "Giá vốn hàng bán"], 0, "Tài sản chính của ngân hàng là tiền và khoản cho vay định giá gần thị trường nên P/B kết hợp ROE rất chuẩn xác."),
                            ("Hiện tượng 'Value Trap' (Bẫy giá trị) ở cổ phiếu ngành chu kỳ thường xảy ra khi nào?", ["Cổ phiếu có P/E nhìn rất rẻ tại đúng đỉnh lợi nhuận chu kỳ ngay trước khi lợi nhuận sụt giảm mạnh", "Công ty tăng trưởng đều 20% suốt 10 năm", "Công ty không có nợ vay", "Cổ phiếu có P/E bằng 50"], 0, "Khi mẫu số E (Earnings) sụt giảm ở năm sau, P/E từ 4x có thể bật vọt lên 25x dù giá cổ phiếu giảm."),
                            ("Ưu điểm của hệ số EV/EBITDA so với P/E khi so sánh hai doanh nghiệp sản xuất cùng ngành là gì?", ["Enterprise Value (EV) tính cả nợ vay ròng nên so sánh công bằng hơn giữa doanh nghiệp vay nợ ít và vay nợ nhiều", "Bỏ qua hoàn toàn quy mô công ty", "Chỉ cần biết số lượng nhân viên", "Không cần báo cáo tài chính"], 0, "EV/EBITDA trung lập hơn về cấu trúc vốn và chính sách khấu hao giữa các doanh nghiệp."),
                        ],
                    ),
                    _lesson(
                        "Bài 4: Lợi thế Cạnh tranh Bền vững (Economic Moat) & Chất lượng Ban Lãnh đạo",
                        "Nhận diện những 'con hào kinh tế' giúp doanh nghiệp bảo vệ thị phần và lợi nhuận suốt thập kỷ.",
                        [
                            "Nhận biết 5 loại **Economic Moat** theo chuẩn Morningstar & Warren Buffett",
                            "Đánh giá tính chính trực và năng lực phân bổ vốn của Ban Lãnh đạo qua lịch sử hành động",
                        ],
                        """### 5 Nguồn gốc của Lợi thế Cạnh tranh (Economic Moat)
1. **Hiệu ứng Mạng lưới (Network Effect):** càng nhiều người dùng, sản phẩm càng giá trị (Visa, LinkedIn, sàn thương mại).
2. **Chi phí Chuyển đổi Cao (Switching Costs):** khách hàng khó hoặc tốn kém khi đổi sang đối thủ (hệ sinh thái phần mềm doanh nghiệp, ERP, ngân hàng lõi).
3. **Tài sản Vô hình (Intangible Assets):** thương hiệu uy tín lâu đời, bằng sáng chế độc quyền, giấy phép đặc thù.
4. **Lợi thế Chi phí (Cost Advantage):** quy mô sản xuất/phân phối lớn giúp giá thành thấp hơn đối thủ mà vẫn có lãi.
5. **Quy mô Hiệu quả (Efficient Scale):** thị trường ngách tự nhiên chỉ đủ cho 1–2 doanh nghiệp dẫn đầu (cảng biển, sân bay, điện nước).

### Kiểm tra Ban Lãnh đạo
Xem lại các bài phát biểu 3–5 năm trước: họ có **nói đi đôi với làm**, minh bạch khi gặp khó khăn, không phát hành cổ phiếu pha loãng vô tội vạ gây thiệt hại cổ đông nhỏ lẻ không?""",
                        "Một doanh nghiệp có biên lợi nhuận cao nhưng **không có Moat** sẽ nhanh chóng bị hàng loạt đối thủ tràn vào sao chép và bào mòn lợi nhuận trong 2–3 năm.",
                        "Tìm doanh nghiệp có Moat rõ ràng + Ban lãnh đạo chính trực, gắn lợi ích với cổ đông dài hạn là lá chắn an toàn nhất cho danh mục.",
                        "# Bài 4: Economic Moat\n## 5 Con hào kinh tế\n- Network Effect\n- Switching Costs\n- Intangible Assets\n- Cost Advantage & Efficient Scale",
                        [
                            ("Hệ thống phần mềm quản trị doanh nghiệp (ERP) mà công ty khách hàng mất 1 năm cài đặt và đào tạo nhân viên nên rất ngại thay đổi sang hãng khác là ví dụ của loại Moat nào?", ["Chi phí chuyển đổi cao (High Switching Costs)", "Hiệu ứng thời tiết", "Khuyến mãi ngắn hạn", "Không có Moat"], 0, "Switching Costs cao tạo ra nguồn doanh thu gia hạn đều đặn và tỷ lệ rời bỏ cực thấp."),
                            ("Khi đánh giá Ban Lãnh đạo doanh nghiệp niêm yết, dấu hiệu nào là TÍCH CỰC?", ["Lịch sử giữ đúng cam kết kế hoạch kinh doanh, minh bạch cả khi gặp khó khăn và phân bổ vốn mang lại ROIC cao", "Liên tục phát hành giấy pha loãng cổ phiếu cho sân sau không rõ mục đích", "Chỉ đưa ra lời hứa phóng đại mỗi năm rồi không thực hiện", "Che giấu báo cáo tài chính"], 0, "Lịch sử hành động 3–5 năm phản ánh chân thực nhất sự chính trực và năng lực quản trị."),
                            ("Tại sao 'Hiệu ứng Mạng lưới' (Network Effect) được coi là một trong những con hào kinh tế mạnh nhất?", ["Mỗi người dùng mới tham gia trực tiếp làm tăng giá trị của nền tảng cho tất cả người dùng khác, tạo vòng xoáy tự củng cố khó phá vỡ", "Giúp giảm số lượng người dùng", "Không cần công nghệ", "Chỉ tồn tại trong 1 tuần"], 0, "Đối thủ mới rất khó kéo người dùng rời khỏi mạng lưới đã đạt quy mô tới hạn."),
                        ],
                    ),
                    _lesson(
                        "Bài 5: Sức khỏe Tài chính, Đòn bẩy Nợ & Nhận diện Cờ đỏ (Red Flags)",
                        "Tránh mất tiền bằng cách lọc bỏ sớm các doanh nghiệp có cấu trúc tài chính mong manh.",
                        [
                            "Kiểm tra 4 chỉ số an toàn: **Nợ vay / VCSH (D/E)**, **Hệ số thanh toán hiện hành**, **Khả năng trả lãi vay (Interest Coverage)** và **Chất lượng dòng tiền (CFO/Lợi nhuận ròng)**",
                            "Nhận diện 5 Cờ đỏ (Red Flags) tài chính phổ biến trước khi doanh nghiệp gặp khủng hoảng",
                        ],
                        """Warren Buffett có 2 quy tắc: *Quy tắc 1: Không để mất tiền. Quy tắc 2: Đừng quên Quy tắc 1!*

### 5 Cờ đỏ (Red Flags) buộc phải cảnh giác cao độ
1. **Lợi nhuận ròng tăng liên tục nhưng Dòng tiền kinh doanh (CFO) âm kéo dài nhiều năm.**
2. **Khoản phải thu & Hàng tồn kho tăng nhanh hơn nhiều so với Doanh thu** (dấu hiệu nhồi hàng kênh phân phối hoặc khó thu hồi công nợ).
3. **Nợ vay ngắn hạn lớn hơn nhiều Tiền mặt + Đầu tư ngắn hạn** trong khi Khả năng trả lãi (`EBIT / Chi phí lãi vay`) xuống dưới **2–3 lần**.
4. **Thay đổi công ty kiểm toán liên tục** hoặc báo cáo kiểm toán có ý kiến "ngoại trừ / nhấn mạnh vấn đề".
5. **Giao dịch bên liên quan (Related-party transactions)** phức tạp, chiếm tỷ trọng lớn thiếu minh bạch.""",
                        "Chỉ cần loại bỏ được các doanh nghiệp mang cờ đỏ tài chính và quản trị kém, kết quả đầu tư dài hạn của bạn đã vượt trội phần lớn nhà đầu tư thiếu kỷ luật.",
                        "Luôn kiểm tra Nợ vay, Khả năng trả lãi và Dòng tiền thực CFO trước khi quyết định đầu tư — phòng thủ tốt là nửa thành công.",
                        "# Bài 5: Financial Safety & Red Flags\n## Chỉ số an toàn\n- Debt / Equity\n- Interest Coverage (EBIT/Lãi)\n- CFO / Net Income\n## 5 Cờ đỏ\n- CFO âm dài hạn\n- Phải thu phình to\n- Kiểm toán ngoại trừ",
                        [
                            ("Cờ đỏ (Red Flag) tài chính nào sau đây đáng lo ngại nhất khi xem báo cáo 3 năm liên tiếp?", ["Lợi nhuận ròng báo lãi cao nhưng Dòng tiền từ hoạt động kinh doanh (CFO) liên tục âm và Khoản phải thu phình to bất thường", "Tiền mặt tăng đều cùng dòng tiền kinh doanh dương", "Nợ vay giảm dần qua từng năm", "Biên lợi nhuận ổn định"], 0, "Lãi trên giấy nhưng không thu được tiền thật thường báo hiệu chất lượng lợi nhuận kém hoặc rủi ro mất thanh khoản."),
                            ("Hệ số Khả năng thanh toán lãi vay (Interest Coverage = EBIT / Chi phí lãi vay) đo lường điều gì?", ["Lợi nhuận hoạt động của doanh nghiệp đủ trang trải chi phí lãi vay bao nhiêu lần — phản ánh biên độ an toàn trước rủi ro nợ", "Số năm thành lập công ty", "Giá cổ phiếu trên thị trường", "Tỷ lệ cổ tức tiền mặt"], 0, "Hệ số này quá thấp (< 2x) cho thấy doanh nghiệp rất dễ kiệt sức nếu doanh thu giảm hoặc lãi suất tăng."),
                            ("Vì sao việc doanh nghiệp liên tục thay đổi đơn vị kiểm toán hoặc nhận ý kiến kiểm toán 'ngoại trừ' là tín hiệu cảnh báo?", ["Thường phản ánh tranh cãi về tính minh bạch sổ sách hoặc sự không chắc chắn trọng yếu trong số liệu tài chính", "Chứng tỏ doanh nghiệp đang tăng trưởng 200%", "Giúp giảm thuế hợp pháp", "Là quy định bắt buộc hàng tháng"], 0, "Sự minh bạch kế toán là điều kiện tiên quyết để mọi phân tích định giá phía sau có ý nghĩa."),
                        ],
                    ),
                ],
            },
            {
                "title": "Chương 2: Xây dựng Danh mục, Tâm lý & Quản trị Rủi ro (Bài 6–10)",
                "description": "Kết hợp tài sản thông minh, giữ tâm lý vững vàng và kỷ luật bảo vệ vốn.",
                "lessons": [
                    _lesson(
                        "Bài 6: Phân bổ Tài sản (Asset Allocation), Đa dạng hóa & Quỹ Chỉ số (ETF)",
                        "Thiết kế danh mục cân bằng giúp ngủ ngon mỗi tối bất chấp biến động ngắn hạn.",
                        [
                            "Hiểu vì sao **Phân bổ tài sản** (Tiền gửi/Trái phiếu/Cổ phiếu/ETF) quyết định phần lớn biến động danh mục",
                            "Hiểu sức mạnh của **Quỹ chỉ số ETF chi phí thấp** (như VN30, S&P 500) cho nhà đầu tư bận rộn",
                        ],
                        """### Đa dạng hóa thông minh (Không quá ít, không quá loãng)
- **Chỉ mua 1 mã cổ phiếu duy nhất:** một sự cố bất ngờ của riêng công ty đó có thể thổi bay 60% tài sản (**Rủi ro phi hệ thống**).
- **Mua tràn lan 40 mã không kịp theo dõi:** mất kiểm soát, kết quả chỉ ngang thị trường nhưng tốn phí và công sức.
- **Công thức thực tế:**
  - **Lõi an toàn (Core — 60–70%):** Quỹ chỉ số **ETF** (đa dạng sẵn 30–500 doanh nghiệp đầu ngành, phí quản lý siêu thấp, tự loại bỏ công ty yếu kém).
  - **Vệ tinh (Satellite — 30–40%):** 4–8 cổ phiếu chất lượng bạn thực sự hiểu rõ và theo dõi được hàng quý, rải trên ít nhất 3–4 ngành không tương quan chặt.""",
                        "Mua 5 mã cổ phiếu nhưng cả 5 mã đều là **Bất động sản** thì KHÔNG phải là đa dạng hóa — khi ngành bất động sản đóng băng, cả 5 mã cùng rơi mạnh giống nhau!",
                        "Phân bổ tài sản phù hợp độ tuổi & khẩu vị rủi ro + chiến lược Core (ETF) & Satellite giúp giảm mạnh rủi ro đơn lẻ mà vẫn tăng trưởng tốt.",
                        "# Bài 6: Portfolio & ETF\n## Phân bổ\n- Quỹ khẩn cấp trước\n- Core (ETF chi phí thấp)\n- Satellite (4–8 mã hiểu sâu)\n## Đa dạng hóa thật\n- Khác ngành, tương quan thấp",
                        [
                            ("Đa dạng hóa danh mục trên nhiều ngành khác nhau giúp giảm thiểu chủ yếu loại rủi ro nào?", ["Rủi ro phi hệ thống (rủi ro riêng lẻ của từng công ty hoặc từng ngành cụ thể)", "Xóa bỏ 100% rủi ro suy thoái kinh tế toàn cầu", "Loại bỏ hoàn toàn lạm phát", "Đảm bảo không bao giờ giảm 1%"], 0, "Đa dạng hóa không xóa bỏ rủi ro chung của cả thị trường nhưng bảo vệ bạn khỏi thảm họa từ 1 công ty đơn lẻ."),
                            ("Vì sao chiến lược 'Core – Satellite' thường đặt Quỹ chỉ số ETF chi phí thấp làm phần Lõi (Core)?", ["Tự động đa dạng hóa rộng, phí quản lý thấp, ít tốn thời gian theo dõi và tránh rủi ro chọn nhầm mã yếu", "Vì ETF luôn tăng 100% mỗi tháng", "Vì ETF không cần tài khoản chứng khoán", "Vì ETF chỉ chứa 1 cổ phiếu"], 0, "Trong dài hạn, đa số nhà đầu tư cá nhân và thậm chí nhiều quỹ chủ động khó vượt qua quỹ chỉ số chi phí thấp."),
                            ("Danh mục gồm 5 mã cổ phiếu nhưng tất cả đều thuộc ngành Ngân hàng có được xem là đa dạng hóa tốt chưa?", ["Chưa, vì cả 5 mã cùng chịu chung rủi ro vĩ mô về lãi suất và nợ xấu của ngành Ngân hàng (tương quan rất cao)", "Đã đa dạng hóa tuyệt đối", "Tốt hơn đầu tư 5 ngành khác nhau", "Không có rủi ro nào"], 0, "Đa dạng hóa hiệu quả đòi hỏi kết hợp các tài sản/ngành có hệ số tương quan thấp với nhau."),
                        ],
                    ),
                    _lesson(
                        "Bài 7: Chiến lược Đầu tư Định kỳ (DCA) & Tái cân bằng Danh mục (Rebalancing)",
                        "Biến tính kỷ luật tự động thành vũ khí đánh bại nỗi sợ đoán đỉnh – bắt đáy.",
                        [
                            "Hiểu cơ chế **DCA (Dollar-Cost Averaging)**: đều đặn đầu tư số tiền cố định mỗi tháng bất kể thị trường xanh hay đỏ",
                            "Áp dụng **Tái cân bằng (Rebalancing)** 6–12 tháng/lần để tự động 'chốt lời phần tăng nóng, mua thêm phần đang rẻ'",
                        ],
                        """### Sức mạnh của DCA
Thay vì căng thẳng đoán ngày mai thị trường tăng hay giảm (điều ngay cả chuyên gia cũng đoán sai liên tục), bạn trích cố định một khoản (VD: 3.000.000đ mỗi ngày nhận lương) mua đều đặn quỹ ETF hoặc cổ phiếu đầu ngành:
- Khi giá cao → cùng số tiền đó mua được **ít cổ phiếu hơn**.
- Khi thị trường giảm giá → cùng số tiền đó mua được **nhiều cổ phiếu hơn** → giá vốn trung bình tự động được kéo xuống thấp!

### Tái cân bằng (Rebalancing)
Giả sử tỷ trọng mục tiêu là **70% Cổ phiếu / 30% Trái phiếu–Tiền gửi**. Sau một năm cổ phiếu tăng mạnh đẩy tỷ trọng lên 82%/18%, bạn bán bớt 12% cổ phiếu chuyển sang phần an toàn (hoặc dồn tiền nạp mới vào phần 18%) để đưa về đúng 70/30 — giữ nguyên mức rủi ro ban đầu!""",
                        "DCA chỉ phát huy sức mạnh trên **tài sản có xu hướng tăng trưởng dài hạn** (như Quỹ chỉ số ETF toàn thị trường hoặc doanh nghiệp đầu ngành khỏe mạnh) — TUYỆT ĐỐI không DCA trung bình giá xuống vào một công ty đang bên bờ phá sản!",
                        "DCA loại bỏ gánh nặng tâm lý chọn thời điểm; Rebalancing định kỳ giữ danh mục luôn đúng khẩu vị rủi ro một cách có kỷ luật.",
                        "# Bài 7: DCA & Rebalancing\n## DCA\n- Nạp đều hàng tháng\n- Chỉ áp dụng cho ETF / Doanh nghiệp tốt\n## Rebalancing\n- Định kỳ 6–12 tháng\n- Đưa về tỷ trọng mục tiêu",
                        [
                            ("Ưu điểm tâm lý và tài chính lớn nhất của chiến lược Đầu tư định kỳ (DCA) là gì?", ["Loại bỏ áp lực đoán đỉnh – bắt đáy, tự động mua được nhiều đơn vị hơn khi giá rẻ và ít hơn khi giá đắt, xây dựng thói quen tích sản kỷ luật", "Đảm bảo thắng 100% trong vòng 1 tuần", "Bắt buộc phải vay margin tối đa", "Không cần chọn chất lượng tài sản"], 0, "DCA giúp nhà đầu tư duy trì đều đặn qua cả thị trường tăng và giảm mà không bị cảm xúc chi phối."),
                            ("Khi nào việc tiếp tục DCA (mua trung bình giá xuống) lại cực kỳ NGUY HIỂM?", ["Khi mua vào một cổ phiếu đơn lẻ có nền tảng kinh doanh đang suy sụp nghiêm trọng hoặc gian lận kế toán", "Khi đầu tư định kỳ vào quỹ chỉ số ETF rộng của nền kinh tế tăng trưởng", "Khi thị trường điều chỉnh chung do yếu tố ngắn hạn", "Khi thu nhập ổn định"], 0, "Một cổ phiếu đơn lẻ yếu kém có thể giảm 90% và không bao giờ quay lại đỉnh cũ — chất lượng tài sản luôn đi trước."),
                            ("Tái cân bằng danh mục (Rebalancing) định kỳ đạt được hiệu quả gì?", ["Giữ mức độ rủi ro đúng mục tiêu ban đầu bằng cách tự động hạ bớt tỷ trọng tài sản đã tăng quá nóng và bổ sung tài sản đang thấp hơn tỷ trọng chuẩn", "Bán sạch toàn bộ danh mục mỗi tuần", "Dồn 100% tiền vào 1 mã duy nhất", "Tăng chi phí thuế tối đa"], 0, "Rebalancing tạo cơ chế kỷ luật 'bán cao một phần, mua thấp một phần' không dựa vào cảm tính."),
                        ],
                    ),
                    _lesson(
                        "Bài 8: Tài chính Hành vi — Vượt qua FOMO, Hiệu ứng Ác cảm Mất mát & Tâm lý Bầy đàn",
                        "Kẻ thù lớn nhất của nhà đầu tư thường không phải thị trường mà chính là phản ứng tâm lý của bản thân.",
                        [
                            "Nhận diện 4 thiên kiến tâm lý đắt giá nhất: **FOMO**, **Loss Aversion**, **Disposition Effect** và **Confirmation Bias**",
                            "Xây dựng **Nhật ký Đầu tư (Investment Journal)** ghi rõ luận điểm trước khi bấm nút mua",
                        ],
                        """### 4 Thiên kiến khiến nhà đầu tư cá nhân hay 'Mua đỉnh – Bán đáy'
1. **FOMO (Sợ bỏ lỡ):** thấy mã nào tăng trần 5 phiên liên tiếp và ai cũng khoe lãi nên lao vào mua bất chấp định giá.
2. **Loss Aversion (Ác cảm mất mát):** nỗi đau mất 10 triệu lớn gấp ~2 lần niềm vui lãi 10 triệu → dẫn tới **Disposition Effect**: vội bán sớm cổ phiếu tốt vừa lãi 10% nhưng lại gồng chặt cổ phiếu xấu đang lỗ 50% vì sợ "bán là mất thật"!
3. **Anchoring (Neo giá mua):** cứ chờ cổ phiếu xấu "hồi về đúng giá vốn" rồi mới bán thay vì hỏi *"Nếu hôm nay cầm tiền mặt, tôi có mua mã này không?"*
4. **Herd Mentality (Tâm lý bầy đàn):** hành động theo đám đông trên mạng xã hội thay vì dữ liệu tự kiểm chứng.

### Giải pháp: Nhật ký Đầu tư (Checklist trước khi mua)
Viết ra đúng 3 dòng trước khi đặt lệnh: *(1) Vì sao tôi mua? (2) Điều kiện nào xảy ra chứng minh tôi đã sai? (3) Tỷ trọng tối đa bao nhiêu?*""",
                        "Giảm tần suất nhìn bảng điện tử mỗi 5 phút! Càng theo dõi biến động từng phút, bạn càng dễ phản ứng theo cảm xúc và giao dịch quá mức (overtrading) làm tăng phí và giảm hiệu suất.",
                        "Nhận diện thiên kiến tâm lý + viết Nhật ký đầu tư trước khi mua là 'áo giáp' bảo vệ bạn khỏi những quyết định bốc đồng.",
                        "# Bài 8: Behavioral Finance\n## 4 Cạm bẫy\n- FOMO & Tâm lý bầy đàn\n- Loss Aversion\n- Disposition Effect & Anchoring\n## Hóa giải\n- Nhật ký đầu tư (Thesis)\n- Hạn chế xem bảng điện liên tục",
                        [
                            ("Hiệu ứng 'Disposition Effect' trong tài chính hành vi mô tả thói quen sai lầm nào của nhà đầu tư?", ["Vội vàng bán sớm các cổ phiếu tốt vừa có lãi nhỏ nhưng lại giữ lì các cổ phiếu xấu đang thua lỗ nặng vì không chịu thừa nhận sai lầm", "Luôn giữ cổ phiếu tốt dài hạn", "Chỉ đầu tư quỹ ETF", "Ghi chép nhật ký đầu tư đầy đủ"], 0, "Hiệu ứng này khiến danh mục dần chỉ còn toàn cổ phiếu yếu trong khi các cổ phiếu thắng lớn bị cắt sớm."),
                            ("Câu hỏi tỉnh táo nhất giúp phá vỡ tâm lý 'Neo giá mua' (chờ hồi về giá vốn) đối với một cổ phiếu đang thua lỗ là gì?", ["'Nếu hôm nay tôi đang cầm số tiền mặt tương ứng, tôi có sẵn sàng mua cổ phiếu này ở hiện tại không?'", "'Bao giờ giá sẽ tự quay lại đúng con số tôi từng mua?'", "'Mọi người trên nhóm chat đang nói gì?'", "'Tôi có thể vay thêm để gỡ nhanh không?'"], 0, "Thị trường không biết giá vốn của bạn là bao nhiêu; mọi quyết định nắm giữ phải dựa trên triển vọng tương lai từ hôm nay."),
                            ("Tại sao viết 'Nhật ký Đầu tư' (ghi rõ lý do mua và điều kiện sai) trước khi vào lệnh lại cực kỳ hiệu quả?", ["Giúp đối chiếu khách quan khi thị trường biến động mạnh, tránh tự bịa lý do biện minh theo cảm xúc sau khi đã lỡ mua", "Để tăng tốc độ mạng", "Bắt buộc theo luật ngân hàng", "Để mua càng nhiều mã càng tốt"], 0, "Luận điểm viết sẵn lúc bình tĩnh là mỏ neo lý trí khi thị trường hưng phấn hay hoảng loạn."),
                        ],
                    ),
                    _lesson(
                        "Bài 9: Quản trị Rủi ro Kỷ luật — Quy mô Vị thế (Position Sizing), Margin & Bảo vệ Vốn",
                        "Hiểu toán học bất đối xứng của thua lỗ và cách đặt giới hạn rủi ro để không bao giờ bị loại khỏi cuộc chơi.",
                        [
                            "Hiểu toán học bất đối xứng: lỗ **50%** cần lãi **+100%** mới hòa vốn; lỗ **80%** cần lãi **+400%**!",
                            "Áp dụng quy tắc **Position Sizing** (không dồn quá 15–20% vốn vào 1 cổ phiếu đơn lẻ) và hiểu rủi ro đòn bẩy **Margin**",
                        ],
                        """### Toán học tàn nhẫn của Thua lỗ
| Mức giảm danh mục | Mức tăng cần để HÒA VỐN |
|---|---|
| -10% | +11,1% |
| -25% | +33,3% |
| **-50%** | **+100%** |
| **-80%** | **+400%** |

### 3 Nguyên tắc Sống còn Bảo vệ Vốn
1. **Giới hạn quy mô vị thế (Position Sizing):** không bao giờ "tất tay" (All-in) vào 1 cổ phiếu đơn lẻ. Với nhà đầu tư cá nhân, giới hạn tối đa **10–15% danh mục/mã đơn lẻ** đảm bảo một sai lầm không bao giờ phá hủy cả tương lai tài chính.
2. **Tránh đòn bẩy Margin khi chưa dày kinh nghiệm:** Margin nhân đôi lợi nhuận nhưng cũng nhân đôi thua lỗ và có thể kích hoạt **Call Margin (bán giải chấp cưỡng bức)** ngay tại đáy!
3. **Rà soát luận điểm định kỳ:** cắt bỏ khoản đầu tư ngay khi *luận điểm cơ bản bị phá vỡ* (lợi nhuận cốt lõi sụp đổ, gian lận, nợ mất kiểm soát).""",
                        "Đừng bao giờ trung bình giá bằng tiền vay Margin để 'gỡ gạc' — đó là con đường nhanh nhất dẫn tới cháy tài khoản.",
                        "Giữ quy mô vị thế hợp lý + nói Không với Margin liều lĩnh + bảo vệ vốn trước mọi sai lầm lớn giúp bạn tồn tại đủ lâu để lãi kép phát huy.",
                        "# Bài 9: Risk Management\n## Bất đối xứng thua lỗ\n- -50% cần +100%\n- -80% cần +400%\n## 3 Nguyên tắc\n- Position Sizing (≤10-15%/mã)\n- Tránh lạm dụng Margin\n- Thoát khi luận điểm gãy",
                        [
                            ("Nếu một khoản đầu tư giảm giá 50% (từ 100 triệu xuống còn 50 triệu), nó cần tăng lại bao nhiêu phần trăm để quay về đúng mức hòa vốn ban đầu?", ["+50%", "+75%", "+100%", "+200%"], 2, "Từ 50 triệu muốn lên lại 100 triệu phải tăng thêm 50 triệu, tức tăng +100%."),
                            ("Rủi ro lớn nhất của việc sử dụng đòn bẩy vay ký quỹ (Margin) cao khi thị trường giảm mạnh là gì?", ["Bị Call Margin / bán giải chấp cưỡng bức ngay tại vùng giá đáy, biến khoản lỗ tạm thời thành mất vốn vĩnh viễn", "Được miễn toàn bộ lãi vay", "Cổ phiếu tự động tăng giá", "Không có rủi ro nào"], 0, "Margin tước đi lợi thế lớn nhất của nhà đầu tư dài hạn là khả năng kiên nhẫn chờ thị trường hồi phục."),
                            ("Mục đích của quy tắc 'Position Sizing' (giới hạn tỷ trọng tối đa mỗi cổ phiếu đơn lẻ) là gì?", ["Đảm bảo ngay cả khi một doanh nghiệp gặp sự cố bất ngờ không lường trước, tổng danh mục vẫn an toàn và không bị thiệt hại chí mạng", "Để tập trung 100% tiền vào 1 mã duy nhất", "Để tăng phí giao dịch", "Để không cần phân tích doanh nghiệp"], 0, "Kiểm soát quy mô vị thế là tuyến phòng thủ đầu tiên và hiệu quả nhất trong quản trị rủi ro."),
                        ],
                    ),
                    _lesson(
                        "Bài 10: Lập Kế hoạch Tài chính Cá nhân & Lộ trình Tự do Tài chính Bền vững",
                        "Gắn chiến lược đầu tư vào các mục tiêu thực tế của cuộc đời theo từng mốc thời gian.",
                        [
                            "Xây dựng **Tháp Tài chính 4 tầng**: Bảo vệ (Quỹ khẩn cấp & Bảo hiểm) → Tích lũy ngắn hạn → Đầu tư tăng trưởng dài hạn → Tự do tài chính",
                            "Hiểu nguyên tắc kiểm tra tiến độ tài sản ròng (Net Worth) hàng quý và Quy tắc 4% cho mục tiêu dài hạn",
                        ],
                        """### Tháp Tài chính 4 Tầng vững chắc (Xây từ đáy lên!)
1. **Tầng 1 — Nền móng An toàn:** thanh toán nợ lãi suất cao (thẻ tín dụng), xây **Quỹ khẩn cấp 3–6 tháng chi tiêu** (tiền gửi thanh khoản cao) và có bảo hiểm y tế cơ bản.
2. **Tầng 2 — Mục tiêu Ngắn hạn (1–3 năm):** mua laptop, học lên cao, du lịch → giữ ở kênh ổn định, rủi ro thấp.
3. **Tầng 3 — Tăng trưởng Dài hạn (5+ năm):** trích cố định **15–30% thu nhập** mỗi tháng theo cơ chế *"Trả cho mình trước"* (Pay Yourself First) đầu tư đều đặn vào ETF & cổ phiếu chất lượng.
4. **Tầng 4 — Độc lập Tài chính:** theo dõi **Tài sản ròng (Net Worth = Tổng Tài sản − Tổng Nợ)** mỗi quý; khi thu nhập thụ động/mức rút an toàn (~4%/năm theo nghiên cứu Trinity) đủ trang trải chi phí sống cơ bản, bạn đạt tự do lựa chọn công việc!""",
                        "Khoản đầu tư có tỷ suất sinh lời cao nhất ở độ tuổi 20–30 không chỉ là cổ phiếu mà còn là **đầu tư vào kỹ năng chuyên môn của chính bạn** để nâng cao thu nhập chủ động và lượng tiền tiết kiệm đầu tư mỗi tháng!",
                        "Xây nền an toàn trước + nâng thu nhập từ kỹ năng + tự động hóa đầu tư dài hạn hàng tháng là công thức đơn giản nhưng bền vững nhất.",
                        "# Bài 10: Financial Plan\n## Tháp 4 Tầng\n- 1. Quỹ khẩn cấp & Xóa nợ xấu\n- 2. Mục tiêu 1–3 năm\n- 3. Đầu tư dài hạn (DCA)\n- 4. Độc lập tài chính\n## Hành động\n- Pay Yourself First\n- Theo dõi Net Worth hàng quý",
                        [
                            ("Theo mô hình Tháp Tài chính 4 tầng, bước nền móng nào cần hoàn thành TRƯỚC KHI phân bổ phần lớn tiền vào đầu tư cổ phiếu dài hạn?", ["Xóa nợ lãi suất cao và xây dựng Quỹ khẩn cấp đủ 3–6 tháng chi tiêu cơ bản", "Vay thẻ tín dụng để mua cổ phiếu", "Mua 20 mã cổ phiếu đầu cơ", "Không cần quỹ khẩn cấp"], 0, "Quỹ khẩn cấp giúp bạn không bao giờ bị ép bán tháo danh mục đầu tư khi gặp biến cố sức khỏe hay công việc."),
                            ("Nguyên tắc 'Trả cho mình trước' (Pay Yourself First) nghĩa là gì?", ["Tự động trích ngay một tỷ lệ cố định (VD: 20%) vào quỹ tiết kiệm/đầu tư ngay khi vừa nhận lương, sau đó mới chi tiêu trong phần còn lại", "Tiêu hết lương rồi dư bao nhiêu mới tiết kiệm", "Vay nợ để mua sắm trước", "Không bao giờ ghi chép chi tiêu"], 0, "Tự động hóa ngay đầu tháng khắc phục hiệu quả tâm lý 'chi tiêu phình ra theo thu nhập'."),
                            ("Công thức tính Tài sản ròng (Net Worth) cá nhân là gì?", ["Tổng giá trị tài sản hiện có TRỪ đi Tổng các khoản nợ phải trả", "Tổng thu nhập 1 tháng", "Chỉ tính số tiền mặt trong ví", "Tổng số tiền đã chi tiêu trong năm"], 0, "Theo dõi Net Worth hàng quý là thước đo trung thực nhất tiến độ sức khỏe tài chính cá nhân."),
                        ],
                    ),
                ],
            },
        ],
        "assignment": {
            "title": "Bài tập tổng hợp: Thiết kế Bản Kế hoạch Danh mục Đầu tư Cá nhân 5 Năm",
            "description": "Xây dựng chiến lược phân bổ tài sản, bộ tiêu chí lọc doanh nghiệp và quy tắc quản trị rủi ro cá nhân.",
            "instructions": (
                "1. Lập Tháp Tài chính cá nhân (mục tiêu quỹ khẩn cấp, tỷ lệ trích thu nhập hàng tháng và tỷ trọng phân bổ Core ETF vs Satellite).\n"
                "2. Xây dựng bộ Checklist 6 tiêu chí lọc cổ phiếu chất lượng (tăng trưởng, biên lợi nhuận, ROE, nợ, CFO và Moat) kèm 3 cờ đỏ loại bỏ ngay.\n"
                "3. Viết bản 'Quy ước Quản trị Rủi ro cá nhân' gồm quy mô vị thế tối đa, lịch tái cân bằng và 3 quy tắc chống FOMO."
            ),
        },
    },
    # ─── 40. APPLIED BUSINESS & TECHNICAL ENGLISH ─────────────────────────
    {
        "title": "Ngữ pháp Tiếng Anh Ứng dụng, Viết Email Công sở & Tài liệu Kỹ thuật",
        "category_name": "Ngôn ngữ",
        "price_vnd": 149000,
        "level": "BEGINNER",
        "language": "vi",
        "thumbnail_video": None,
        "description": (
            "Giáo trình thực hành tiếng Anh viết chuyên nghiệp trong môi trường học thuật và công ty công nghệ toàn cầu. "
            "Qua 10 bài học đọc hiểu mạch lạc kèm 10 bài Quiz riêng có giải thích chi tiết từng câu, bạn làm chủ 6 thì cốt lõi, "
            "câu bị động, mệnh đề quan hệ, collocations công sở, viết Email, Báo cáo tiến độ, Tài liệu kỹ thuật (README/PR) và CV quốc tế."
        ),
        "requirements": "Trình độ tiếng Anh cơ bản (A2 trở lên). Phù hợp sinh viên CNTT, Kinh tế và người đi làm.",
        "learning_outcomes": [
            "Sử dụng chính xác 6 thì tiếng Anh thông dụng nhất, câu bị động, mệnh đề quan hệ rút gọn và giới từ công sở",
            "Viết Email yêu cầu/phản hồi, báo cáo tiến độ (Standup/Status Report), README và mô tả Pull Request rõ ràng, lịch sự",
            "Tránh dứt điểm 10 lỗi dịch word-by-word Việt–Anh phổ biến và xây dựng CV chuẩn quốc tế bằng động từ hành động",
        ],
        "tags": ["Business English", "Technical Writing", "Email", "Grammar", "CV Writing"],
        "sections": [
            {
                "title": "Chương 1: Ngữ pháp Ứng dụng Cốt lõi trong Công việc (Bài 1–5)",
                "description": "Tinh gọn các điểm ngữ pháp xuất hiện 90% trong giao tiếp và văn bản công sở.",
                "lessons": [
                    _lesson(
                        "Bài 1: 6 Thì Tiếng Anh Cốt lõi Chiếm 90% Giao tiếp & Báo cáo Công sở",
                        "Dùng chuẩn xác Hiện tại đơn, Hiện tại tiếp diễn, Quá khứ đơn, Hiện tại hoàn thành, Tương lai đơn và `be going to`.",
                        [
                            "Phân biệt sắc bén **Past Simple** (việc đã xong ở mốc quá khứ xác định) với **Present Perfect** (việc đã xong nhưng còn tác động đến hiện tại)",
                            "Chọn đúng thì khi viết cập nhật tiến độ (Daily Standup, Weekly Report)",
                        ],
                        """Không cần thuộc lòng phức tạp cả 12 thì ngay lập tức — chỉ cần dùng **chính xác 100%** 6 thì sau:
- **Present Simple:** sự thật, quy trình, chức năng hệ thống (*"The API returns JSON."*)
- **Present Continuous:** việc đang làm hiện tại hoặc kế hoạch cố định gần (*"I am currently debugging the checkout flow."*)
- **Past Simple:** hành động kết thúc ở thời điểm cụ thể (*"We deployed v2.1 yesterday."*)
- **Present Perfect (`have/has + V3`):** vừa hoàn thành / kết quả ảnh hưởng hiện tại, KHÔNG đi kèm mốc quá khứ cụ thể (*"I have fixed the login bug — please test it now."*)
- **Will vs Be going to:** `will` cho cam kết/phản ứng ngay (*"I'll send the file shortly"*); `be going to` cho kế hoạch đã chuẩn bị sẵn.""",
                        "Lỗi kinh điển của người Việt là ghép Present Perfect với mốc quá khứ cụ thể: **SAI:** *'I have finished it yesterday.'* → **ĐÚNG:** *'I finished it yesterday.'*",
                        "Nắm chắc ranh giới giữa Past Simple (có mốc thời gian cũ) và Present Perfect (nhấn kết quả hiện tại) giúp văn bản công sở chuẩn ngay lập tức.",
                        "# Bài 1: 6 Core Tenses\n## Hay nhầm nhất\n- Past Simple (yesterday, last week)\n- Present Perfect (just, already, since)\n## Báo cáo\n- Present Simple (Quy trình)\n- Continuous (Đang làm)",
                        [
                            ("Câu nào sau đây sử dụng thì tiếng Anh CHÍNH XÁC về mặt ngữ pháp?", ["I have deployed the new version yesterday.", "I deployed the new version yesterday.", "I am deploy the new version yesterday.", "I deploying the new version yesterday."], 1, "Có mốc thời gian xác định đã chấm dứt trong quá khứ (`yesterday`) bắt buộc dùng Past Simple."),
                            ("Khi muốn thông báo cho đồng nghiệp rằng bạn vừa sửa xong lỗi và hiện tại họ có thể kiểm tra ngay, câu nào tự nhiên và chuẩn nhất?", ["I have fixed the bug. Could you please review it?", "I fix the bug last week.", "I was fix the bug now.", "I fixed the bug tomorrow."], 0, "Present Perfect (`have fixed`) nhấn mạnh hành động vừa hoàn tất và kết quả đang có hiệu lực ở hiện tại."),
                            ("Khi mô tả chức năng ổn định của một tính năng trong tài liệu kỹ thuật, nên ưu tiên dùng thì nào?", ["Present Simple (VD: 'This endpoint validates the JWT token and returns user info.')", "Past Continuous", "Future Perfect Continuous", "Past Perfect"], 0, "Hiện tại đơn diễn đạt quy luật, cơ chế vận hành mặc định một cách ngắn gọn và chuẩn xác."),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 2: Câu Chủ động vs Câu Bị động — Viết Rõ Trách nhiệm & Lịch sự Chuyên nghiệp",
                        "Biết khi nào cần dùng câu chủ động mạnh mẽ và khi nào dùng câu bị động để giảm căng thẳng.",
                        [
                            "Ưu tiên **Active Voice (Chủ động)** trong tài liệu kỹ thuật và hành động để câu ngắn, rõ ai làm gì",
                            "Dùng **Passive Voice (Bị động)** khéo léo trong báo cáo sự cố, quy trình hệ thống và góp ý tế nhị",
                        ],
                        """### So sánh Chủ động vs Bị động
- **Active Voice (Khuyến khích 80% trường hợp):** *"The backend service validates the request."* (Ngắn, trực tiếp, rõ chủ thể).
- **Passive Voice (Dùng đúng ngữ cảnh):**
  1. Khi **hành động/kết quả quan trọng hơn người làm**: *"All student IDs are pseudonymized before loading into the warehouse."*
  2. Khi **báo lỗi/góp ý lịch sự, tránh đổ lỗi cá nhân**: thay vì *"You broke the production build!"*, hãy viết *"An error was introduced in the latest build — let's roll back and investigate."*""",
                        "Đừng lạm dụng câu bị động trong danh sách phân công công việc (*'The bug will be fixed by Friday'* — cuối cùng không rõ AI là người chịu trách nhiệm sửa!).",
                        "Chủ động để rõ trách nhiệm và súc tích; Bị động để nhấn mạnh quy trình hoặc giao tiếp sự cố lịch sự, không công kích cá nhân.",
                        "# Bài 2: Active vs Passive\n## Active (Mặc định)\n- Rõ chủ thể, ngắn gọn\n- Phân công & Tài liệu\n## Passive (Chiến lược)\n- Nhấn quy trình/kết quả\n- Báo sự cố lịch sự",
                        [
                            ("Trong tình huống cần phân công rõ người chịu trách nhiệm hoàn thành một đầu việc trước thứ Sáu, câu nào hiệu quả hơn?", ["The API documentation will be updated by Friday.", "Minh will update the API documentation by Friday.", "It is updated by Friday.", "Friday is when documentation is updated."], 1, "Câu chủ động chỉ đích danh chủ thể (`Minh`), tránh tình trạng mọi người đùn đẩy nhau."),
                            ("Khi báo cáo một sai sót trong buổi họp với khách hàng mà muốn giữ giọng điệu khách quan, tránh đổ lỗi cá nhân, dạng câu nào phù hợp?", ["Passive Voice tập trung vào sự việc (VD: 'A configuration issue was identified and resolved within 10 minutes.')", "Chỉ đích danh trách móc nhân viên trước mặt khách hàng", "Không báo cáo gì", "Viết toàn chữ in hoa"], 0, "Câu bị động giúp hướng cuộc thảo luận về nguyên nhân kỹ thuật và giải pháp khắc phục."),
                            ("Cấu trúc chuẩn của câu bị động ở thì Hiện tại hoàn thành là gì?", ["`have/has + been + V3 (past participle)`", "`have/has + V-ing`", "`is + V1`", "`was + to V`"], 0, "Ví dụ: 'The database schema has been updated successfully.'"),
                        ],
                        is_preview=True,
                    ),
                    _lesson(
                        "Bài 3: Mệnh đề Quan hệ, Rút gọn Mệnh đề & Liên từ Chuyển ý Mạch lạc",
                        "Nối ý trơn tru để viết văn bản học thuật và báo cáo chuyên nghiệp không bị cụt lủn.",
                        [
                            "Dùng chuẩn `who / which / that / whose` và rút gọn mệnh đề quan hệ bằng `V-ing / V3` giúp câu gọn sắc",
                            "Sử dụng chính xác các từ nối logic (`However`, `Therefore`, `Although`, `Despite`, `In addition`)",
                        ],
                        """### Rút gọn Mệnh đề Quan hệ (Reduced Relative Clauses)
- Dài dòng: *"Students who complete the quiz receive a certificate."*
- Gọn sắc (chủ động → `V-ing`): *"Students **completing** the quiz receive a certificate."*
- Dài dòng: *"The data which is stored in PostgreSQL is synced hourly."*
- Gọn sắc (bị động → `V3`): *"The data **stored** in PostgreSQL is synced hourly."*

### Tránh lỗi kinh điển với `Although` vs `Despite` & `However`
- **`Although` + Mệnh đề (S + V):** *"Although the query was slow, we optimized it."* (**KHÔNG** thêm `but` phía sau!)
- **`Despite / In spite of` + Cụm danh từ / V-ing:** *"Despite the slow query, we met the SLA."*
- **`However`:** đứng giữa 2 câu độc lập cần dấu chấm hoặc chấm phẩy (`...; however, ...`), không dùng mỗi dấu phẩy (Comma Splice)!""",
                        "Lỗi siêu phổ biến của người học tiếng Việt: viết cả `Although ... but ...` hoặc `Because ... so ...` trong cùng một câu — trong tiếng Anh chỉ dùng **MỘT** trong hai từ nối!",
                        "Rút gọn mệnh đề quan hệ bằng `V-ing/V3` và dùng đúng cặp từ nối logic giúp câu văn tiếng Anh chuyên nghiệp lên một bậc rõ rệt.",
                        "# Bài 3: Clauses & Connectors\n## Rút gọn MĐQH\n- Chủ động → V-ing\n- Bị động → V3\n## Từ nối chuẩn\n- Although + S+V (không dùng but)\n- Despite + Noun/V-ing",
                        [
                            ("Câu nào sau đây ĐÚNG ngữ pháp tiếng Anh?", ["Although it rained heavily, but the event continued.", "Although it rained heavily, the event continued.", "Despite it rained heavily, the event continued.", "Although the heavy rain, the event continued."], 1, "`Although` đi với mệnh đề (S + V) và tuyệt đối không đi kèm `but` trong cùng câu."),
                            ("Cách rút gọn chính xác câu 'The courses that are published by lecturers appear in the catalog' là gì?", ["The courses publishing by lecturers appear in the catalog.", "The courses published by lecturers appear in the catalog.", "The courses publish by lecturers appear in the catalog.", "The courses to publishing by lecturers appear in the catalog."], 1, "Mệnh đề quan hệ ở thể bị động (`that are published`) rút gọn còn quá khứ phân từ `published`."),
                            ("Từ nào điền chính xác vào chỗ trống: '_______ the tight deadline, the team delivered all features on time.'?", ["Although", "Because", "Despite", "However"], 2, "`the tight deadline` là một cụm danh từ (không có động từ chính), nên phải dùng giới từ `Despite`."),
                        ],
                    ),
                    _lesson(
                        "Bài 4: Giới từ Thời gian/Nơi chốn & Cụm từ Cố định (Collocations) Công sở",
                        "Nói và viết tự nhiên như người bản xứ bằng cách dùng đúng cặp động từ – danh từ cố định.",
                        [
                            "Nắm quy tắc giới từ `in / on / at / by / until` cho lịch họp và hạn chót (deadline)",
                            "Sử dụng 15 Collocations công sở thiết yếu (VD: *meet a deadline, make a decision, take responsibility, raise an issue*)",
                        ],
                        """### Phân biệt `by` vs `until` (Cực quan trọng với Deadline!)
- **`by Friday`:** hoàn thành **trước hoặc muộn nhất là** thứ Sáu (1 hành động hoàn tất). *"Please submit the report **by** 5 PM Friday."*
- **`until Friday`:** hành động **kéo dài liên tục** cho đến thứ Sáu. *"The system will remain in maintenance **until** 6 AM."*

### Collocations chuẩn công sở (Đừng dịch từng chữ!)
- **Make** a decision / progress / an effort *(không dùng `do a decision`)*
- **Meet** a deadline / expectations *(không dùng `catch a deadline`)*
- **Conduct / Run** a test / an analysis / a meeting
- **Address / Resolve** an issue / a bottleneck
- **Attached** is the report / Please find the report **attached**.""",
                        "Học từ vựng theo **cụm (Collocation)** thay vì học từ đơn lẻ giúp bạn tránh 70% cách diễn đạt ngượng nghịu khi viết email cho đối tác nước ngoài.",
                        "Phân biệt `by` (hạn chót) với `until` (kéo dài đến) và dùng chuẩn Collocations công sở giúp câu chữ tự nhiên, chuyên nghiệp.",
                        "# Bài 4: Prepositions & Collocations\n## Deadline\n- by (hạn chót hoàn thành)\n- until (kéo dài liên tục)\n## Collocations\n- meet a deadline\n- make a decision / progress\n- resolve an issue",
                        [
                            ("Câu nào diễn đạt ĐÚNG ý 'Vui lòng nộp báo cáo muộn nhất là trước 5 giờ chiều thứ Sáu'?", ["Please submit the report until 5 PM Friday.", "Please submit the report by 5 PM Friday.", "Please submit the report in 5 PM Friday.", "Please submit the report during 5 PM Friday."], 1, "`by + mốc thời gian` biểu thị hạn chót (deadline) của một hành động."),
                            ("Cụm từ cố định (Collocation) nào tự nhiên và chuẩn xác nhất trong tiếng Anh công sở?", ["do a decision", "make a decision", "build a decision", "say a decision"], 1, "Trong tiếng Anh luôn đi cặp `make a decision`, `make progress`, `meet a deadline`."),
                            ("Giới từ nào điền đúng vào câu: 'The weekly sync is scheduled ___ Monday ___ 9:30 AM ___ Zoom.'?", ["in / on / at", "on / at / on", "at / in / in", "by / until / in"], 1, "Thứ/ngày dùng `on` (`on Monday`), giờ chính xác dùng `at` (`at 9:30 AM`), nền tảng trực tuyến dùng `on` (`on Zoom`)."),
                        ],
                    ),
                    _lesson(
                        "Bài 5: Tránh 10 Lỗi Diễn đạt Việt–Anh Phổ biến nhất (Chinglish/Vietlish)",
                        "Chữa triệt để các lỗi lặp đi lặp lại khiến văn bản tiếng Anh của người Việt thiếu tự nhiên.",
                        [
                            "Nhận diện và sửa ngay các lỗi: thiếu mạo từ (`a/an/the`), danh từ không đếm được (`information, feedback, advice`), câu thiếu chủ ngữ và dùng sai `very`",
                            "Chuyển văn phong dài dòng sang sắc gọn, chuẩn quốc tế",
                        ],
                        """### 6 Lỗi Việt–Anh gặp nhiều nhất & Cách sửa chuẩn
1. **Thêm 's' vào danh từ không đếm được:** **SAI:** *informations, feedbacks, advices, equipments* → **ĐÚNG:** *information, feedback, advice, equipment* (muốn đếm dùng *a piece of feedback*).
2. **Dịch 'Theo tôi...':** tránh dùng *'According to me'* → dùng **`In my opinion`** hoặc **`From my perspective`** (`According to` chỉ dùng khi trích dẫn nguồn/người khác!).
3. **Dịch 'Mở/Tắt máy':** không dùng *'open the computer'* → dùng **`turn on / switch on`** (`open` dùng cho file/app).
4. **Dịch 'Tôi đồng ý':** **SAI:** *'I am agree'* → **ĐÚNG:** **`I agree`** (`agree` là động từ, không phải tính từ!).
5. **Dịch 'Có nhiều người...':** **SAI:** *'Have many students...'* → **ĐÚNG:** **`There are many students...`**
6. **Quên chia động từ số ít với chủ ngữ số ít:** *"Each student **receives** a report"* (không phải `receive`).""",
                        "Trước khi gửi email quan trọng, dành 30 giây soát nhanh 3 mục: *danh từ không đếm được (`feedback/information`), sự hòa hợp chủ–vị và từ `I agree` (không có `am`)!*",
                        "Chữa dứt điểm 10 lỗi Việt–Anh kinh điển giúp chất lượng bài viết tăng vượt bậc ngay cả khi bạn không cần dùng từ vựng quá phức tạp.",
                        "# Bài 5: Common Viet-Eng Pitfalls\n## Danh từ không đếm được\n- feedback / advice / information\n## Cấu trúc chuẩn\n- I agree (không `am agree`)\n- There are (không `Have`)\n- In my opinion (không `According to me`)",
                        [
                            ("Câu nào dưới đây KHÔNG mắc lỗi danh từ không đếm được?", ["Thank you for your helpful feedbacks and advices.", "Thank you for your helpful feedback and advice.", "We collected many new informations today.", "Please share two advices with me."], 1, "`feedback`, `advice`, `information` đều là danh từ không đếm được trong tiếng Anh nên không thêm `-s`."),
                            ("Cách sửa chuẩn xác nhất cho câu sai 'According to me, I am agree with this plan' là gì?", ["In my opinion, I agree with this plan.", "According to myself, I am agreeing this plan.", "For me, I am agree this plan.", "By me, I agree to be this plan."], 0, "Dùng `In my opinion` cho quan điểm cá nhân và `I agree` (động từ thường, không đi kèm `am`)."),
                            ("Câu nào dịch đúng nghĩa 'Có 30 khóa học mới trên hệ thống'?", ["Have 30 new courses on the platform.", "There are 30 new courses on the platform.", "It has 30 new courses on the platform.", "Are having 30 new courses on the platform."], 1, "Cấu trúc tồn tại trong tiếng Anh luôn dùng `There is / There are`."),
                        ],
                    ),
                ],
            },
            {
                "title": "Chương 2: Viết Email, Báo cáo, Tài liệu Kỹ thuật & CV Quốc tế (Bài 6–10)",
                "description": "Áp dụng ngay vào các sản phẩm viết thực tế hàng ngày trong công việc.",
                "lessons": [
                    _lesson(
                        "Bài 6: Cấu trúc Viết Email Công sở — Tiêu đề Sắc, BLUF & Lời đề nghị Lịch sự",
                        "Viết email khiến sếp, giảng viên và khách hàng đọc hiểu trong 10 giây và phản hồi nhanh.",
                        [
                            "Áp dụng nguyên tắc **BLUF (Bottom Line Up Front)**: đưa mục đích chính lên ngay 2 câu đầu",
                            "Viết dòng Subject cụ thể, dùng gạch đầu dòng dễ quét và kết thúc bằng **Call to Action (CTA)** kèm hạn rõ ràng",
                        ],
                        """### Cấu trúc Email chuyên nghiệp 5 phần
1. **Subject Line cụ thể:** `[Action Required] Review API Spec for Payment v2 — Due Fri 5 PM` (tránh tiêu đề mơ hồ như *"Hello"* hay *"Question"*).
2. **Lời chào phù hợp:** `Dear Prof. Nguyen,` (trang trọng) hoặc `Hi Sarah,` (đồng nghiệp).
3. **BLUF (Ý chính lên đầu):** *"I am writing to request your approval on the updated BI dashboard metrics before Friday's demo."*
4. **Chi tiết gọn theo gạch đầu dòng:** tối đa 3–4 ý, bôi đậm mốc thời gian và hành động cần thiết.
5. **CTA & Kết thúc lịch sự:** *"Could you please share your feedback by 3 PM Thursday? Best regards, Minh."*""",
                        "Thay vì mệnh lệnh cộc lốc (*'Send me the report today!'*), nâng cấp lịch sự bằng **`Could you please...` / `Would you mind...`** nhưng vẫn giữ rõ thời hạn mong muốn.",
                        "Subject cụ thể + BLUF ngay đầu + gạch đầu dòng + CTA có deadline là công thức viết email công sở luôn được đánh giá cao.",
                        "# Bài 6: Professional Emails\n## Công thức\n- Subject rõ + [Tag]\n- BLUF (Ý chính lên đầu)\n- Bullet Points dễ quét\n- CTA rõ người & hạn",
                        [
                            ("Nguyên tắc 'BLUF' (Bottom Line Up Front) khi viết email công sở khuyến nghị điều gì?", ["Nêu thẳng mục đích hoặc yêu cầu quan trọng nhất ngay ở những câu mở đầu để người nhận nắm bắt tức thì", "Giấu yêu cầu chính ở câu cuối cùng của đoạn thứ 5", "Không ghi tiêu đề email", "Chỉ viết bằng ký tự biểu tượng cảm xúc"], 0, "Người đi làm bận rộn thường đọc lướt email; đưa ý chính lên đầu giúp tiết kiệm thời gian và tăng tỷ lệ phản hồi."),
                            ("Dòng tiêu đề (Subject Line) nào sau đây chuyên nghiệp và dễ ưu tiên xử lý nhất?", ["Hi", "Urgent question!!!", "[Action Required] Approval for Q4 Budget Proposal — Due Oct 15", "Email from me"], 2, "Tiêu đề nêu rõ loại hành động, chủ đề cụ thể và hạn chót giúp người nhận sắp xếp ưu tiên ngay."),
                            ("Cách diễn đạt nào lịch sự nhưng vẫn rõ ràng khi nhờ đồng nghiệp xem hộ tài liệu?", ["Read this now and fix it.", "Could you please review the attached spec and share any comments by 4 PM tomorrow?", "You must reply me immediately.", "I want you see file."], 1, "`Could you please...` kết hợp thời hạn cụ thể tạo thái độ tôn trọng, chuyên nghiệp và rõ kỳ vọng."),
                        ],
                    ),
                    _lesson(
                        "Bài 7: Viết Báo cáo Tiến độ (Status Report), Daily Standup & Tóm tắt Cuộc họp",
                        "Cập nhật công việc minh bạch, súc tích giúp cả đội và quản lý nắm nhịp ngay lập tức.",
                        [
                            "Áp dụng cấu trúc **Yesterday – Today – Blockers** cho Daily Standup và **RAG Status (Green/Amber/Red)** cho báo cáo tuần",
                            "Viết **Meeting Minutes (Biên bản họp)** tập trung vào Quyết định (Decisions) và Đầu việc (Action Items — Ai làm gì, bao giờ xong)",
                        ],
                        """### Mẫu Weekly Status Update gọn sắc
- **Overall Status:** `On Track (Green)` / `At Risk (Amber)` / `Blocked (Red)`
- **Completed this week:** *Shipped 10 text-only courses with per-lesson quizzes; resolved CD Eco dyno retry issue.*
- **Next week priorities:** *Optimize BI dashboard filters; run usability test with 5 students.*
- **Risks / Blockers:** *Waiting for Superset production credentials (Owner: DevOps, ETA: Tue).*

### Nguyên tắc viết Meeting Recap (Gửi trong vòng 2 giờ sau họp)
Không ghi chép lại nguyên văn từng câu nói! Chỉ cần 3 khối: **(1) Key Decisions Made**, **(2) Action Items (`[Owner] – [Task] – [Due Date]`)**, **(3) Open Questions**.""",
                        "Đừng chờ đến ngày hạn chót mới báo 'Em bị kẹt từ 3 ngày trước' — nêu sớm **Blocker** kèm đề xuất phương án xử lý là dấu hiệu của nhân sự chuyên nghiệp (Proactive Communication).",
                        "Báo cáo tiến độ và biên bản họp xuất sắc luôn hướng tới **Quyết định, Rủi ro sớm và Hành động gắn tên + hạn chót**.",
                        "# Bài 7: Status & Meeting Notes\n## Status Report\n- Green / Amber / Red\n- Done / Next / Blockers\n## Meeting Recap\n- Decisions\n- Action Items (Owner + Due)",
                        [
                            ("Trong một bản tóm tắt sau cuộc họp (Meeting Recap), phần nào quan trọng nhất để đảm bảo công việc thực sự được triển khai?", ["Danh sách Quyết định đã thống nhất và Bảng Action Items ghi rõ Người phụ trách (Owner) + Hạn chót (Due Date)", "Ghi chép lại nguyên văn mọi câu chuyện phiếm đầu giờ", "Danh sách đồ uống trong phòng họp", "Chỉ ghi giờ bắt đầu cuộc họp"], 0, "Đầu việc không gắn tên người chịu trách nhiệm và thời hạn thường rất dễ bị trôi quên."),
                            ("Trong báo cáo tiến độ sử dụng đèn tín hiệu RAG, trạng thái 'Amber / Yellow (At Risk)' báo hiệu điều gì?", ["Công việc có rủi ro trễ tiến độ hoặc có trở ngại cần lưu ý/hỗ trợ sớm, nhưng vẫn có thể kiểm soát nếu xử lý kịp", "Dự án đã hủy bỏ hoàn toàn", "Mọi thứ hoàn thành sớm 1 tháng", "Chưa bắt đầu dự án"], 0, "Báo trạng thái Amber sớm giúp quản lý hỗ trợ tháo gỡ trước khi chuyển thành Red (trễ hạn)."),
                            ("Khi gặp trở ngại kỹ thuật (Blocker), cách giao tiếp chuyên nghiệp nhất trong Daily Standup là gì?", ["Nêu rõ vấn đề đang vướng, những gì đã thử và đề xuất phương án hoặc người cần hỗ trợ ngay", "Im lặng giấu đi cho tới ngày giao hàng", "Chỉ nói 'Mọi thứ đều ổn' dù đang kẹt", "Đổ lỗi cho máy tính"], 0, "Giao tiếp chủ động (proactive) kèm giải pháp đề xuất giúp cả đội giải quyết nút thắt cực nhanh."),
                        ],
                    ),
                    _lesson(
                        "Bài 8: Viết Tài liệu Kỹ thuật (Technical Writing) — README, ADR & Mô tả Pull Request",
                        "Viết tài liệu kỹ thuật rõ ràng đến mức một thành viên mới có thể tự chạy dự án trong 10 phút.",
                        [
                            "Cấu trúc `README.md` chuẩn gồm Overview, Prerequisites, Quick Start (copy-paste chạy được), Architecture & Troubleshooting",
                            "Viết **ADR (Architecture Decision Record)** ngắn gọn: Context → Decision → Consequences",
                        ],
                        """### Nguyên tắc 4C của Technical Writing
**Clear** (không mơ hồ), **Concise** (bỏ từ sáo rỗng), **Consistent** (dùng 1 thuật ngữ duy nhất cho 1 khái niệm), **Complete** (đủ bước cài đặt, biến môi trường mẫu `.env.example` và lệnh kiểm thử).

### Mẫu mô tả Pull Request chuẩn quốc tế
- **Summary (What & Why):** *"Combine Heroku migration and course seeding into one step with retry to prevent Eco 1-dyno collisions."*
- **Key Changes:** 2–3 gạch đầu dòng ngắn gọn.
- **Verification:** nêu rõ lệnh đã chạy (`ruff check .`, `pytest -q`, `tsc --noEmit`) và kết quả thực tế.

### Mẫu ADR (Architecture Decision Record)
Lưu lại *tại sao* nhóm chọn PostgreSQL/Qdrant/SSE thay vì lựa chọn khác (Context → Decision → Trade-offs) để 1 năm sau thành viên mới hiểu rõ bối cảnh.""",
                        "Luôn dùng **động từ mệnh lệnh trực tiếp** cho bước hướng dẫn (*'Run `docker compose up -d`'* thay vì *'You might probably want to consider running...'*) và tách rõ khối lệnh để người đọc copy-paste ngay.",
                        "Tài liệu kỹ thuật tốt (README chạy được ngay + PR rõ lý do + ADR lưu vết quyết định) giúp nhân bội năng suất toàn đội kỹ thuật.",
                        "# Bài 8: Technical Writing\n## 4C\n- Clear / Concise\n- Consistent / Complete\n## Tài liệu lõi\n- README Quick Start\n- PR Summary + Verification\n- ADR (Context/Decision/Trade-off)",
                        [
                            ("Tài liệu ADR (Architecture Decision Record) được viết ra với mục đích chính nào?", ["Ghi lại bối cảnh, quyết định kiến trúc quan trọng đã chọn và các đánh đổi (trade-offs) để đội ngũ tương lai hiểu rõ 'tại sao'", "Lưu trữ danh sách mật khẩu production", "Thay thế hoàn toàn mã nguồn", "Ghi nhật ký chấm công hàng ngày"], 0, "Mã nguồn chỉ cho biết hệ thống *đang làm gì*, còn ADR lưu giữ ký ức *tại sao* ta thiết kế như vậy."),
                            ("Khi viết các bước cài đặt trong file `README.md`, văn phong nào rõ ràng và chuẩn Technical Writing nhất?", ["Dùng câu mệnh lệnh ngắn gọn, trực tiếp kèm khối lệnh copy-paste được (VD: '1. Copy `.env.example` to `.env`. 2. Run `docker compose up -d`.')", "Viết một đoạn văn 20 dòng không xuống hàng kể cảm nhận cá nhân", "Ẩn hết các biến môi trường bắt buộc", "Dùng câu bị động vòng vo"], 0, "Hướng dẫn kỹ thuật ưu tiên tính thực thi ngay, trực diện và không mơ hồ."),
                            ("Ba phần cốt lõi nên có trong một mô tả Pull Request chuyên nghiệp là gì?", ["Tóm tắt mục tiêu (What & Why), các thay đổi chính và bằng chứng đã kiểm thử (How Verified)", "Chỉ ghi 1 từ 'fix'", "Dán toàn bộ file node_modules", "Không viết gì cả"], 0, "Mô tả PR đầy đủ giúp đồng đội review nhanh, chính xác và tạo lịch sử thay đổi chất lượng cho dự án."),
                        ],
                    ),
                    _lesson(
                        "Bài 9: Viết CV & Cover Letter Chuẩn Quốc tế theo Công thức XYZ của Google",
                        "Biến bản liệt kê trách nhiệm nhàm chán thành hồ sơ nổi bật bằng thành tích đo lường được.",
                        [
                            "Áp dụng công thức **Google XYZ**: *Accomplished [X] as measured by [Y], by doing [Z]*",
                            "Dùng **Strong Action Verbs** (*Engineered, Optimized, Led, Reduced, Automated*) và tối ưu vượt qua hệ thống lọc **ATS**",
                        ],
                        """### Chuyển đổi Dòng CV từ 'Nhiệm vụ' sang 'Thành tích XYZ'
- **Yếu (Liệt kê việc làm):** *"Responsible for building backend API and database for a learning website."*
- **Mạnh (Công thức XYZ):** *"Engineered a FastAPI & PostgreSQL learning platform serving 40 structured courses, reducing ETL query round-trips by 85% via grouped SQL aggregation."*

### Checklist CV Chuẩn ATS (1 trang cho Sinh viên/Junior)
1. **Bố cục 1 cột sạch sẽ**, không chèn biểu đồ thanh % kỹ năng tự chấm (ATS khó đọc và nhà tuyển dụng không tin *"Python 90%"*).
2. Mở đầu mỗi gạch đầu dòng bằng **động từ hành động quá khứ** (việc cũ) hoặc **hiện tại** (việc đang làm).
3. Đính kèm **link sống** tới GitHub, Live Demo (`learninghubs.tech`) và LinkedIn; xuất định dạng **PDF chọn được chữ**.""",
                        "Đừng dùng cùng 1 bản CV rập khuôn nộp cho 50 vị trí khác nhau — hãy chỉnh lại phần Summary và thứ tự nổi bật của 2 dự án phù hợp nhất với từ khóa trong Job Description (JD)!",
                        "Công thức XYZ có con số định lượng + động từ hành động mạnh + bố cục sạch chuẩn ATS giúp CV của bạn vượt qua vòng lọc 6 giây của nhà tuyển dụng.",
                        "# Bài 9: International CV\n## Công thức XYZ\n- Accomplished [X]\n- Measured by [Y]\n- By doing [Z]\n## Chuẩn ATS\n- 1 trang, 1 cột sạch\n- Strong Action Verbs + Live Links",
                        [
                            ("Công thức viết thành tích CV nổi tiếng của Google (XYZ Formula) có cấu trúc như thế nào?", ["Accomplished [X] as measured by [Y], by doing [Z] (Đạt kết quả X, đo bằng con số Y, nhờ thực hiện hành động Z)", "Liệt kê toàn bộ sở thích cá nhân", "Chép nguyên mô tả công việc từ JD", "Chỉ ghi tên công cụ mà không nêu kết quả"], 0, "Công thức XYZ chứng minh trực tiếp tác động thực tế của bạn thay vì chỉ kể bạn từng làm gì."),
                            ("Câu mô tả kinh nghiệm nào dưới đây viết ấn tượng và chuẩn quốc tế nhất?", ["Helped with website speed.", "Improved page load time by 42% (from 3.1s to 1.8s) by implementing Redis caching and keyset pagination.", "Was responsible for coding in Python.", "Worked hard on the team project."], 1, "Câu thứ hai mở đầu bằng động từ mạnh (`Improved`), có số liệu đo lường cụ thể (42%) và kỹ thuật rõ ràng."),
                            ("Vì sao nên tránh dùng các biểu đồ thanh tiến độ tự chấm điểm (VD: 'SQL: 85%', 'React: 75%') trong CV nộp công ty quốc tế?", ["Không có chuẩn đo khách quan để nhà tuyển dụng đánh giá, tốn diện tích và dễ gây lỗi đọc tự động trên hệ thống lọc hồ sơ ATS", "Vì nhà tuyển dụng thích màu sắc rực rỡ", "Vì ATS chỉ đọc được hình vẽ", "Do file PDF không hỗ trợ số"], 0, "Thay vào đó, hãy nhóm kỹ năng rõ ràng theo danh mục (Languages, Frameworks, Databases, Cloud/DevOps)."),
                        ],
                    ),
                    _lesson(
                        "Bài 10: Nghệ thuật Biên tập (Plain English) — Viết Ngắn gọn, Sắc bén & Tự tin",
                        "Cắt bỏ 30% từ thừa để mọi văn bản tiếng Anh của bạn trở nên trong sáng, thuyết phục và dễ đọc.",
                        [
                            "Loại bỏ cụm từ rườm rà (Wordiness) và từ làm yếu câu (*just, actually, basically, kind of*)",
                            "Áp dụng quy trình tự biên tập 3 lượt: **Rõ ý → Cắt gọn → Đọc to kiểm tra nhịp điệu**",
                        ],
                        """### Chuyển từ Rườm rà sang Plain English Sắc gọn
| Diễn đạt rườm rà | Plain English sắc gọn |
|---|---|
| *in order to* | **`to`** |
| *due to the fact that* | **`because`** |
| *at this point in time* | **`now` / `currently`** |
| *make an improvement to* | **`improve`** |
| *I just wanted to maybe check if...* | **`Could you please confirm if...`** |

### Nguyên tắc Biên tập 3 bước trước khi bấm Gửi
1. **Cắt bỏ từ rào đón làm mất tự tin** (*just, sorry to bother you, I might be wrong but...* khi không cần xin lỗi).
2. **Mỗi câu ≤ 20–25 từ**; chia đoạn dài thành các đoạn 2–3 câu có khoảng trắng thoáng mắt.
3. **Đọc lướt ngược hoặc đọc thành tiếng** để phát hiện ngay câu lặp từ, thiếu động từ hoặc lệch thì.""",
                        "Viết câu đơn giản, rõ ràng không phải là dấu hiệu của trình độ tiếng Anh thấp — ngược lại, những nhà lãnh đạo và kỹ sư giỏi nhất toàn cầu luôn theo đuổi **Plain English** để người đọc ở mọi quốc gia đều hiểu chính xác 100%!",
                        "Cắt từ thừa + thay cụm danh từ cồng kềnh bằng động từ mạnh + giữ câu ngắn gọn biến văn bản tiếng Anh của bạn thành công cụ giao tiếp đầy uy lực.",
                        "# Bài 10: Plain English Editing\n## Cắt từ thừa\n- in order to → to\n- due to the fact that → because\n- Bỏ từ làm yếu (just, basically)\n## 3 Bước soát\n- Rõ ý → Ngắn ≤25 từ → Đọc lại",
                        [
                            ("Cách viết nào thể hiện tốt nhất phong cách 'Plain English' (rõ ràng, súc tích, chuyên nghiệp)?", ["Due to the fact that there is a delay, we are going to make an adjustment to the schedule at this point in time.", "Because of the delay, we are updating the schedule now.", "It is to be noted that a schedule adjustment is currently being made by us due to the fact of a delay.", "Basically I just wanted to kind of say maybe the schedule changed."], 1, "Câu thứ hai truyền tải trọn vẹn cùng một thông tin nhưng ngắn hơn một nửa và dễ hiểu tức thì."),
                            ("Cụm từ dài dòng 'in order to' trong phần lớn văn bản công sở và kỹ thuật có thể rút gọn thành từ nào?", ["`to`", "`because of the reason that`", "`for the purpose of doing`", "`with regards to`"], 0, "VD: 'Run `pytest` to verify the fix.' ngắn gọn và mạnh mẽ hơn nhiều."),
                            ("Tại sao nên hạn chế lạm dụng các từ rào đón như `just`, `actually`, `kind of`, `sorry to bother` trong email công việc bình thường?", ["Chúng làm giảm sự tự tin, kéo dài câu không cần thiết và làm mờ đi yêu cầu chính", "Chúng làm sai ngữ pháp hoàn toàn", "Chúng bị chặn bởi bộ lọc HTTPS", "Chúng chỉ dùng cho toán học"], 0, "Giữ thái độ lịch sự bằng `please / thank you` thay vì tự hạ thấp yêu cầu hợp lý của mình bằng `just / sorry`."),
                        ],
                    ),
                ],
            },
        ],
        "assignment": {
            "title": "Bài tập tổng hợp: Viết Bộ 3 Văn bản Công sở Quốc tế (Email, PR & 3 Dòng CV XYZ)",
            "description": "Thực hành viết tiếng Anh chuẩn Plain English cho 3 tình huống thực tế của sinh viên/kỹ sư.",
            "instructions": (
                "1. Viết 1 Email tiếng Anh (chuẩn Subject + BLUF + bullet points + CTA có deadline) gửi giảng viên/quản lý cập nhật tiến độ đồ án và đề nghị duyệt thay đổi.\n"
                "2. Viết 1 mô tả Pull Request (Summary, Key Changes, Verification) cho một tính năng bạn đã làm.\n"
                "3. Viết 3 gạch đầu dòng CV theo công thức Google XYZ (có động từ hành động mạnh và con số định lượng) cho dự án Learning Hub."
            ),
        },
    },
]
