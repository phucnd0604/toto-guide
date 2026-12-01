# Nhật ký & bài học giai đoạn E — dựng lại Lộ trình theo zeldacentral

> Tách khỏi [PROGRESS.md](../PROGRESS.md) ở retro sau T4 (2026-11-28): PROGRESS.md giữ bảng trạng thái và
> việc đang tồn đọng; còn lịch sử, các bẫy của nguồn và bài học từng vé nằm ở đây.

## Bài học từng vé

- Bảy cổng (thêm 2 cổng ngày 2026-11-28 sau retro T1): `tool/build-pages.py --check` →
  `tool/check-links.py` → `tool/verify-pages.py` → `tool/check-image-match.py` →
  `tool/check-vietnamese.py` → `tool/check-mobile.py` → `tool/check-coverage.py`. Cả bảy PASS với
  6 chương nội dung (860 ảnh, ~40 MB).
- `tool/check-mobile.py` + `tool/mobile-probe.mjs`: render bằng Chrome headless (CDP, không thêm
  dependency), FAIL khi `scrollWidth > clientWidth` ở 375px/768px. Cổng này ra đời vì T1 đã PASS đủ
  5 cổng cũ mà trang vẫn tràn ngang trên điện thoại.
- `tool/check-coverage.py`: bắt lỗi "dịch thiếu đoạn" mà 5 cổng hình dạng không thấy.
- CI `.github/workflows/gates.yml` chạy lại 7 cổng sau mỗi push (cache `.tmp-src/` để không tải lại nguồn).
- `tool/verify-pages.py` đã sửa ở T1: đếm mục theo đúng cách cổng ảnh tách mục (số `<h2>` cộng vùng
  trước mục đầu tiên). Bản cũ đếm `<h2>` thô nên mọi chương có ảnh nằm trước H2 đầu (bảng tóm tắt)
  đều báo lệch nguồn 1 mục và FAIL vĩnh viễn.
- Chương mẫu T1 chốt khuôn: bảng tóm tắt có icon boss (ảnh trước H2 đầu) → Mục lục → Tuyến đường nhanh →
  các mục đi đường đúng thứ tự nguồn → Mẹo hoàn thành → Đồ thu thập; mỗi mục H2 một gallery ảnh
  `<details open>`, caption = mô tả dịch từ alt gốc + `(ảnh k/N)`; icon trong bảng dùng `.inline-icon`.
- T2 giữ đúng khuôn T1, thêm ba điều đã gặp thật, các chương sau áp dụng luôn:
  (1) bảng facts của nguồn **có thể không có ảnh nào** trước H2 đầu (Điểm Quan Sát) → trang chỉ có
  số mục = số `<h2>`, không có vùng "(trước mục đầu)"; (2) nguồn có mục **không có "Completion tips"**
  (Phế Tích Thị Trấn Lâu Đài) → bám nguồn, không tự thêm mục, vì cổng 3/4 so số mục 1:1;
  (3) một ảnh nguồn có thể xuất hiện 2 lần (icon Dark Tunic) → cổng ảnh cấm dùng trùng nên chỉ dùng
  ở vị trí đầu tiên, các chỗ sau bỏ icon.
- T2 cũng sửa `tool/check-vietnamese.py` theo đúng quy ước trong `tool/README.md`: thêm âm tiết Việt
  không dấu `an`, `than` vào `VI_ASCII` và 4 tên nhiệm vụ phụ vào `PHRASES` — thêm vào danh sách
  miễn trừ thay vì bẻ câu cho vừa cổng.
- Retro sau T2 (2026-11-28) — chỉ đổi công cụ, không đổi nội dung:
  `tool/source_sections.py` là định nghĩa "mục" **duy nhất** (ba cổng import, trước đó mỗi cổng tự viết một bản);
  `verify-pages` dùng đúng luật heading của `check-vietnamese` (hết cảnh hai cổng đá nhau vụ tên riêng) và kiểm câu dẫn
  Mục lục có đếm đúng số mục; `check-vietnamese` nhận `--content`/slug/file để quét chữ **trước** khi build;
  `check-image-match --from` dùng nguồn đã có trên đĩa thay vì tải lại; thêm `tool/inspect-source.py` (soi chương nguồn)
  và `tool/shot.py` (chụp ảnh review 375/1280px qua CDP, thay cho `chrome --screenshot` hay hỏng).
  Đã kiểm lại: cả bảy cổng PASS, `pages/` không đổi byte nào.
- T3 giữ đúng khuôn T1/T2 cho hai chương (Vực Sâu Trung Tâm Hyrule 16 mục / 104 ảnh; Phần Còn Lại Của
  Lâu Đài Hyrule 16 mục = 15 `<h2>` + vùng trước H2 đầu / 85 ảnh), bảy cổng PASS. Bốn điều gặp thật,
  các đợt sau áp dụng luôn:
  (1) nguồn có **icon xen giữa ảnh chụp** trong cùng một mục (chương Lâu Đài: 19 ảnh, 6 icon h3) →
  giữ nguyên thứ tự ảnh bằng cách chia **một gallery cho mỗi mục `<h3>`**, icon đặt inline ở đầu đoạn;
  (2) một ảnh nguồn lặp ở **hai mục khác nhau** (`royal-shield.webp` ở mục 4 và mục 9) → chỉ dùng ở
  vị trí đầu, folder vì thế có 85 file cho 86 lượt ảnh nguồn;
  (3) nguồn có **`<h3>` rỗng**, không một câu nội dung, không ảnh ("Spot Corvash Canyon Mine") → bỏ
  heading rỗng, cổng không đếm `h3` nên vẫn khớp 1:1;
  (4) heading chứa entity HTML (`&#8217;`) bị generator escape hai lần ở sidebar/TOC → viết **ký tự
  `’` thật** trong heading, đừng dùng entity.
- T4 giữ đúng khuôn T1–T3 cho Vực Sâu Nam Đồng Bằng (17 mục, 77 ảnh), nhưng chương Nam Đồng Bằng
  phải đổi **khuôn trang**: nguồn chia một trang thành **2 phần lớn** (`<h2>`) với tuyến đường nhanh và
  mục đồ thu thập ở cấp `<h3>`, nên cả trang chỉ có 3 `<h2>` (Mục lục + 2 phần) và 36 `<h3>`.
  Bốn điều gặp thật, các đợt sau áp dụng luôn:
  (1) **cổng 3 phải tổng quát hoá**: `check_toc_summary` trước đây trừ cứng 2 mục khung ("Mục lục" +
  "Tuyến đường nhanh") nên chương nhiều phần luôn FAIL dù viết đúng nguồn → nay chỉ trừ những mục khung
  **có mặt**, và câu dẫn nhận "không có mục tổng kết" thay cho "0 mục tổng kết" (7 trang cũ không đổi byte nào);
  (2) mục lục của chương nhiều phần là **danh sách hai cấp** — tự viết `id` cho `<h3>` trong file body
  (generator chỉ thêm `id` cho `<h2>`), nên mục lục rail vẫn gọn 3 dòng còn mục lục trong bài nhảy được
  tới từng mục con;
  (3) **ảnh của bảng facts nằm trong mục `<h2>` đầu tiên của nguồn**, không phải vùng trước mục đầu: chương
  Nam Đồng Bằng chỉ có một ảnh như vậy (`rubber-armor.webp`), đặt ở đầu đoạn dẫn của "Phần 1" để không sinh
  thêm mục thứ tư; icon hồ sơ đứng **trước** `<h3>` của nó trong nguồn nên đặt ở đầu đoạn đầu tiên của mục đó;
  (4) nguồn không có bảng facts và không tổng kết số rương → chủ dự án chốt **dựng bảng tóm tắt từ số liệu
  đếm được trong chính nguồn** và ghi rõ rương "đếm theo mô tả nguồn" (60 rương; 74 hạt Korok ở chương Vực Sâu).
- T4 cũng sửa `tool/check-image-match.py`: GitHub Actions bị chặn ở đường tải trang chương và chỉ nhận về
  ~12 KB trang chặn, nên cổng ảnh báo 269 lỗi "không có trong nguồn" thay vì nói đúng là nguồn không tải được.
  Nay `refresh_cache` thử lần lượt **trang chương → WP REST API** (`/wp-json/wp/v2/pages?slug=…&_fields=content`,
  bọc `content.rendered` trong `<article>`, đã đối chiếu: cùng số mục và cùng thứ tự ảnh với trang thật)
  **→ proxy Google Translate**, và mọi đường đều phải qua `looks_like_chapter()` trước khi ghi cache.
  Cache hỏng nằm sẵn trên đĩa cũng bị coi là thiếu và tải lại.
- T4 sửa thêm `tool/check-vietnamese.py`: 7 cụm vào `PHRASES` (tên nhiệm vụ phụ của hai chương Nam Đồng Bằng)
  và âm tiết Việt không dấu `in` vào `VI_ASCII`; `tool/README.md` ghi lại luật đếm mục của cổng 3.
- T3 sửa thêm `tool/inspect-source.py`: thêm `--files` in **tên file ảnh đầy đủ** theo từng mục
  (bản cũ cắt 14 ký tự nên không tải ảnh được) và sửa lỗi `NameError: seen` khi folder ảnh đã tồn tại;
  `tool/check-vietnamese.py` thêm 6 cụm vào `PHRASES` (5 tên trang bị bộ Vực Sâu + `the rito rope bridge`).
- Ghi chú dữ liệu: chương Vực Sâu không vào Đền Thờ Nhỏ nào (chỉ thắp Rễ Sáng) nên card trên hub ghi
  "0 đền · 1 hang · 3 Korok · 12 rương" — đúng nguồn, giữ nguyên số 0 thay vì ẩn trường.
- T5 giữ đúng khuôn T1–T4 cho ba chương của nhóm Tabantha: Biên Giới Tabantha (9 mục / 69 ảnh), Đền Thờ
  Bị Lãng Quên (11 mục / 106 ảnh), Hẻm Núi Tanagar & Sườn Hyrule (12 mục / 99 ảnh) — cả ba **không có
  ảnh trước `<h2>` đầu** nên số mục bằng đúng số `<h2>`; bảy cổng PASS. Bốn điều gặp thật:
  (1) trang nguồn có thể kết thúc bằng **khối quảng bá site-chrome** ("Track them": `<h2>` + `<h3>` +
  `<h4>` + bảng 5 link guide của zeldacentral, không nằm trong mục lục của chính nguồn) →
  `IGNORED_SOURCE_HEADINGS` trong `tool/source_sections.py` bỏ khối đó ở **cả hai phía** (nguồn và trang
  đã sinh) nên số mục vẫn khớp 1:1 mà không phải dịch quảng cáo; luật ghi vào `tool/README.md`;
  (2) heading chứa `&amp;` làm `slug_id()` sinh `id` có chữ "amp" → mục lục trỏ sai chỗ mà **không cổng
  nào bắt** (bài học T3 về entity mở rộng sang `&`): viết **ký tự `&` thật** trong heading;
  (3) `check-vietnamese` so `PHRASES` bằng dấu nháy thẳng nên **không khớp tên có `’` thật`
  ("The Dragon’s Tears" bị coi là chưa dịch) → thêm `norm_quotes()` chuẩn hoá `‘ ’` trước khi so, và khai
  thêm tên vật phẩm/ký ức của ba chương vào `PHRASES`;
  (4) chương Tanagar có **6 `<h3>`** nhưng mục lục vẫn **một cấp theo `<h2>`** (tiền lệ 8 chương cũ);
  `<h3>` giữ đúng thứ tự trong bài, không cần `id` tay vì mục lục không nhảy tới chúng. Icon đứng trước
  `<h3>` trong nguồn (Hải Cẩu Cát, Boss Bokoblin, U Ám, Modar, Korok, Giọt Lệ Rồng) đặt inline ở đầu
  đoạn của chính mục đó để không lệch thứ tự ảnh.
- T5 để lại đúng **6 WARN** của `check-vietnamese` ở **4 trang cũ** (cụm tên riêng có sẵn), ba trang mới
  đều `warn=0`; checker trước khi sửa báo 11 WARN trên cùng các trang đó nên đây không phải hồi quy.
- T5 sửa `docs/agents/ticket-prompt-template.md`: prompt cũ chỉ nói "nạp using-superpowers + skill chính"
  nên agent bỏ `translation`, `verification-before-completion`, `requesting-code-review`,
  `finishing-a-development-branch` → template nay có **bảng skill theo bước** và "Định nghĩa xong" gắn với
  từng skill; `AGENTS.md` thêm một dòng cho khớp.
- T6 giữ đúng khuôn T1–T5 cho ba chương còn lại của nhóm Tabantha: Cao Nguyên Thundra & Cầu Tabantha
  (11 mục / 107 ảnh), Vực Sâu Lindor’s Brow (3 mục lớn + 22 `h3` + 19 `h4` / 103 ảnh), Sườn Hyrule &
  Biên Giới Tabantha (19 mục + 60 `h3` / 163 ảnh) — 373 ảnh / 17,4 MB, bảy cổng PASS, CI xanh
  (PR #42, merge rebase `940697a`), deploy HTTP 200. Bốn điều gặp thật:
  (1) chương Sườn Hyrule có **ảnh trước `<h2>` đầu** (icon Tunic of Awakening trong khối tóm tắt của
  nguồn) → trang phải đặt đúng icon đó trong bảng tóm tắt, nếu không số mục còn 19 trong khi nguồn 20 và
  cổng 3/4 báo lệch; ảnh này cũng lặp trong nguồn nên chỉ dùng ở vị trí đầu;
  (2) icon lặp rất nhiều trong nguồn (`zw-korok.png` ×14, `feathered-spear`/`bubbul-gem`/
  `zw-bubbulfrog` ×2) mà cổng ảnh **cấm dùng trùng** → giữ icon ở lần xuất hiện đầu, các chỗ sau bỏ icon
  chứ không thay bằng ảnh khác; thứ tự ảnh trong mục vẫn phải khớp nguồn nên icon đặt **đầu đoạn** của
  mục nó đứng trước, kể cả khi nguồn để icon ở cuối mục trước;
  (3) chương Vực Sâu là chương nhiều phần: câu dẫn mục lục dùng dạng "hai mục đi đường … **không có** mục
  tổng kết" (Mẹo/Đồ thu thập nằm ở `h3` trong từng phần, nên không tính là mục tổng kết của trang);
  (4) `check-vietnamese` cần thêm 17 cụm vào `PHRASES` cho tên trang bị/nhiệm vụ của ba chương
  (`tunic of time`, `mask of awakening`, `open the door`, `falcon bow`…) — viết lại câu cũng sinh cụm
  mới, nên chạy `--content` sau mỗi lượt sửa chữ thay vì đợi tới cuối.
- T6 để lại bài học công cụ: `read` một file body 73 KB **bị cắt đuôi mà không báo** rồi `write` đè đã
  làm mất nửa chương; khi phải sửa cả một file lớn thì đọc/ghi bằng script (hoặc sửa theo đoạn bằng
  `edit`) và kiểm lại kích thước file sau khi ghi. Rà soát chéo trước PR bắt thêm 3 lỗi Important về
  thuật ngữ (`Chuối Mighty`, `Hover Stone` lệch glossary, "Áo Thức Tỉnh" ↔ "Armor of Awakening",
  "Mũ Zonaite" ↔ "Zonaite Helm") — đều đã sửa trước khi mở PR.

- T7 giữ đúng khuôn T1–T6 cho ba chương Hebra (1/2): Làng Rito (15 mục / 105 ảnh), Núi Hebra
  (3 mục lớn + 23 `h3` + 97 `h4` / 194 ảnh), Mỏ Hẻm Núi Corvash (16 mục / 52 ảnh) — 351 ảnh / 13,8 MB,
  bảy cổng PASS, CI xanh (PR #44, merge rebase `c45cdea` → `2ae1cba`), deploy HTTP 200 cho 3 trang + ảnh mẫu.
  Bốn điều gặp thật:
  (1) **ranh giới Đền Gió là quyết định của chủ dự án, không phải của agent.** Thân vé ghi "chương giữ
  đoạn đi đường và trận boss", nhưng trang Đền Gió (T25, #28) lại lấy nguồn riêng từ `/temples/wind-temple/`
  nên hai cách cắt đều hợp lý. Đã hỏi bằng `grilling` + `domain-modeling` trước khi viết chữ nào; chủ dự án
  chốt **phương án A — chương giữ TRỌN mục Wind Temple như nguồn**, và quyết định đó được ghi vào bản đồ
  chứ không chỉ nằm trong phiên;
  (2) chương Núi Hebra **không có bảng facts trước `<h2>` đầu** nên số mục trang = số `<h2>` = 3, không
  sinh vùng "(trước mục đầu)"; ngược lại icon Frostbite Headdress của bảng tóm tắt Phần 1 nằm trong mục
  nguồn đầu tiên nên phải đặt trong bảng của chính Phần 1, không phải bảng đầu trang;
  (3) nguồn **chỉ nêu tổng số của Phần 2** (32 câu đố / 34 hạt Korok, 41 rương) — đặt số đó vào tiêu đề
  là biến số của một nửa thành số của cả chương. Cách xử lý: bỏ khỏi tiêu đề, ghi rõ phạm vi ngay trên
  nhãn dòng bảng ("… (phần này)"), và cộng thêm số rương Phần 1 **đếm theo mô tả nguồn** (27, tiền lệ T4)
  thành `meta.chests` = 68. Rà soát chéo bắt đúng lỗi này trước khi merge;
  (4) `check-vietnamese` cần thêm cụm `PHRASES` cho tên nhiệm vụ/địa danh/trang bị/quái của vùng Hebra
  (`selmie's spot`, `frost gleeok`, `vah medoh divine helm`…) và một âm tiết `VI_ASCII` (`lan`). Sau rà
  soát còn **xoá 7 cụm chết/trùng** vì mỗi cụm là một miễn trừ vĩnh viễn của cổng — danh sách `PHRASES`
  là hồ sơ chính sách của cổng, không phải chỗ nhét cho hết lỗi.
- T7 để lại hai bài học công cụ: (a) `run_code` mặc định hết hạn sau 120 s, `fetch-images.py` cho chương
  194 ảnh vượt hạn đó và bị cắt giữa đường — phải nâng `timeoutMs` rồi chạy lại (script bỏ qua file đã tải);
  (b) sau khi sinh lại trang, `git status` báo **4 trang Tabantha "M"** nhưng `git diff` rỗng — đó là CRLF
  của `core.autocrlf`, chỉ trang Sườn Hyrule thật sự đổi (thêm liên kết "Sau → Làng Rito" vì chương order 15
  giờ đã tồn tại). Đừng commit mù theo `git status`; xem `git diff --stat` trước.

- T8 giữ đúng khuôn T1–T7 cho ba chương Hebra (2/2): Vực Sâu Đèo Rospro (11 mục / 64 ảnh),
  Lãnh Nguyên Tabantha (22 mục = 21 `<h2>` + icon trước `<h2>` đầu / 131 ảnh) và Vực Sâu Rừng Đá Pikida
  (12 mục / 62 ảnh) — 257 ảnh / 12,5 MB, bảy cổng PASS, CI xanh (PR #46, merge rebase `f2dcd54`),
  deploy HTTP 200 cho 3 trang + ảnh mẫu. **Nhóm Hebra đủ 6/6 chương (15–20)**. Bốn điều gặp thật:
  (1) nguồn Hebra **tự mâu thuẫn về tên**: tiêu đề trang viết "Raspro Pass Depths" nhưng chính bảng facts
  ghi chú *in game là "Rospro Pass"* và 4 chỗ trong bài dùng Rospro → chốt **Rospro** theo glossary
  (`docs/translation-standard.md` có "Tháp Quan Sát Rospro Pass") và 3 trang đã merge; sửa luôn nhãn
  "Trước / sau" của trang Corvash để hai chương không gọi một chương bằng hai tên;
  (2) Tabantha là chương **có ảnh trước `<h2>` đầu** (icon Frostbite Trousers nằm trong bảng facts) →
  bảng tóm tắt của trang phải mang đúng icon đó, nếu không số mục tụt 22 → 21 và cổng 3/4 FAIL;
  (3) ảnh lặp trong nguồn (`korok-seed` ×9, `zw-blue-white-frox` ×4, `bubbul-gem` ×3…) chỉ dùng ở lần
  xuất hiện đầu → vài mục ít ảnh hơn nguồn nhưng cổng ảnh so theo mục nên vẫn đạt;
  (4) **ba agent viết độc lập tự chế thuật ngữ** ("Forge Construct", "Đầu Phun Lửa", "Ice Fruit") dù site đã
  có dạng đa số — rà soát chéo bắt 2 lỗi Important. Luật rút ra: trước khi chốt thuật ngữ, **đếm toàn site**
  (`Quả Lửa` 26 vs `Trái Lửa` 1; `Bộ Phun Lửa` 30 vs 0) rồi theo dạng đa số, đừng chỉ so với nguồn.
- T8 để lại một bài học cổng: `check-image-match` toàn site báo FAIL ở 6 trang **cũ** chỉ vì máy thiếu
  cache `.tmp-src` ("chưa có cache nguồn"), không phải lỗi ảnh. Cách xử lý đúng: chạy
  `python tool/check-image-match.py --refresh <slug>` cho từng trang thiếu rồi chạy lại toàn bộ — khi đó
  cổng 4 và cổng 7 mới thật sự kiểm 20 trang (`chưa có cache=0`).

## Việc đã làm ngoài nội dung vùng (bộ 9 vùng fextralife)

### Việc đã làm ngoài nội dung vùng
- Rà soát lại **ảnh theo đúng subsection nguồn** cho vùng 1–3: trước đây ảnh bị chia theo thứ tự file
  nên lệch bước (Prologue/Central còn lẫn ảnh vùng khác; Hebra lệch từ mục 7). Đã tải đủ ảnh còn thiếu
  (Prologue 77, Central 34, Hebra 80), bỏ ảnh trùng/logo ngoài nguồn, chuẩn hoá tên file.
- Tách folder ảnh theo trang: `images/gsi` → `images/prologue`.
- Bài học lấy nội dung/ảnh (nhiều trang Subcontent, giữ tên file gốc, bản full qua trang `File:`,
  ảnh đặt ngay sau đoạn minh họa, caption theo tên bước): đã chuyển vào đặc tả [#33](https://github.com/phucnd0604/toto-guide/issues/33).
- `docs/agents/`: cấu hình issue tracker (GitHub Issues), nhãn triage, domain docs.
- **Cổng cứng ảnh ↔ nội dung**: thêm `scripts/check-image-match.py` + luật trong `AGENTS.md`. Đếm ảnh
  (`img=uni`, `ms=0`) không bắt được ảnh sai chỗ, nên cổng này đối chiếu trực tiếp trang nguồn.
- Giai đoạn B hoàn tất: vùng 6 Master Sword, 7 Gerudo, 8 Fifth Sage, 9 Demon King đã có walkthrough đầy đủ
  (Gerudo lấy 37 ảnh từ walkthrough nguồn,
  bỏ các subsection thuộc vùng khác như Hyrule Field / Faron / side quest đại tiên).
- Tách các heading bị gộp nhiều subsection nguồn (làm ảnh nằm sai chủ đề): Prologue — Ukouh, In-Isa,
  Gutanbac (Pondside/Mining/Pit/Bottomless Cave tách riêng), Return to Temple of Time; Hebra —
  Get Tulin's Bow / Reach The Top of Hebra Peak, Post Kahatanaum Shrine / Clear Wind Temple.

## Nhật ký giai đoạn A–D (bộ 9 vùng fextralife)

## Nhật ký giai đoạn

- **A – chốt ảnh ↔ nội dung (2026-11-23)**: thêm `scripts/check-image-match.py` + cổng trong `AGENTS.md`;
  tách heading bị gộp ở Prologue (Ukouh, In-Isa, Gutanbac + 4 hang, Return to Temple of Time) và Hebra
  (Post Kahatanaum, Reach The Top of Hebra Peak); mở sẵn toàn bộ gallery (`<details open>`).
  Commit: `85f5616`, `3da9436`, `c2e1105`, `8109e09`.
- **B – 4 vùng còn thiếu (2026-11-23)**: Master Sword 14 bước, Gerudo 23 bước + 37 ảnh, Fifth Sage 35 bước,
  Demon King 14 bước; thêm chế độ `NO_IMAGE` cho vùng không có nguồn ảnh; hub báo 9/9 vùng đầy đủ.
  Commit: `78aae7b`, `47d68e5`, `af3718a`, `4f9fe28`, `b431e6f`.
- **C – dọn ngôn ngữ (2026-11-23)**: shrines 282→0, mechanics 9→0, tips 5→0, abilities 2→0, index 1→0,
  faq 1→0; thêm 72 tên thử thách/nhiệm vụ vào allowlist của checker. Commit: `c2ec4e0`, `dfb9630`,
  `ce370ab`, `511ab03`, `cc94717`, `cf2c396`, `4424e38`.

- **D – sạch hoá (2026-11-23)**: bỏ 33 link `index.html` (dùng `/` và `../`) → hết redirect 308 mỗi lần về trang chủ;
  WARN 814→0: checker thêm bộ lọc âm tiết Việt không dấu (`VI_ASCII`) + danh sách từ tiếng Anh (`EN_EXTRA`),
  bỏ qua cụm tên riêng, rồi dịch nốt 39 chỗ tiếng Anh lọt (damage/durability/armor/quest/boss…).
