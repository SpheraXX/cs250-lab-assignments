# Feature spec: Local Hugging Face re-ranker (bản nháp để review)

> **Ghi chú sau khi làm:** ngưỡng mặc định cuối cùng là **0.01**, không phải 0.35 như trong bản nháp này. Lý do: điểm của model rất "cực" (slide không liên quan khoảng 0.00001, câu đúng nhưng diễn đạt khác chỉ khoảng 0.03–0.3). Kết quả đo nằm ở README mục 5.

*Nguyễn Đức Huy · Lab08 (hướng "đóng góp feature cho project nhóm") · 04/12/2026*
*Dựa trên `main` của `callmelucian/cs252-final-project` tại commit `4d356d7`.*

---

## 1. Vấn đề

Khi người dùng tìm kiếm ("where does the lecturer explain backpropagation?"), hệ thống chạy hai giai đoạn:

1. **Retrieve + rank:** BM25 (từ khóa) + vector (embedding) → gộp bằng Reciprocal Rank Fusion → danh sách ứng viên (slide + timestamp), mỗi ứng viên có `confidence`.
2. **Verify** (nếu bật "AI verification" trong Settings): đưa tối đa 10 ứng viên đầu cho một *verifier* chấm lại. Code ở `orchestrator.py`, hàm `_verify_candidates`:
   - Ứng viên bị verifier **từ chối** (`is_verified = False`) thì bị loại khỏi kết quả.
   - Ứng viên được chấp nhận có điểm cuối `final_conf = (confidence + adjusted_confidence) / 2`. Điểm dưới `min_confidence` cũng bị loại.
   - Nếu cả lô 10 ứng viên bị từ chối, hệ thống thử thêm 10 ứng viên tiếp theo (tối đa 2 vòng). Hết vòng mà không còn ai thì trả "not found".

Hiện có **3 lựa chọn verifier** (`providers.py`, Settings → AI model):

| Lựa chọn | Cách chấm | Hạn chế |
|---|---|---|
| Gemini | Nhìn ảnh keyframe + OCR + ASR | Cần `GEMINI_API_KEY`; quota miễn phí hay hết |
| Claude Haiku | Như trên | Cần `ANTHROPIC_API_KEY`, trả phí |
| None | `PerceptualVisualVerifier`: đếm từ trùng giữa câu hỏi và chữ slide/lời giảng, cộng điểm cố định | Không hiểu nghĩa. "gradient descent" và "how the model learns its weights" không trùng từ nào nên bị chấm thấp; ngược lại slide nhắc lại vài từ khóa thì được chấm cao dù không trả lời câu hỏi |

**Khoảng trống:** người không có key (đa số người dùng thử, máy chấm điểm, demo trên lớp) chỉ có verifier đếm từ.

## 2. Đề xuất

Thêm lựa chọn thứ tư **"Local (Hugging Face)"** (`id = "hf_local"`), dùng một **cross-encoder** tải từ Hugging Face Hub và chạy ngay trên máy:

- Model mặc định: `cross-encoder/ms-marco-MiniLM-L6-v2`. Model này được huấn luyện để chấm *câu hỏi ↔ đoạn văn có trả lời câu hỏi không* (dữ liệu MS MARCO). Kích thước khoảng 90 MB, chạy CPU được.
- **Miễn phí, không cần token, không cần mạng sau lần tải đầu.** Thư viện `sentence-transformers` đã có sẵn trong `requirements-ml.txt`, nên không thêm dependency.
- Khác với embedding hiện có (bi-encoder: mã hóa câu hỏi và slide **riêng** rồi so vector), cross-encoder đọc **câu hỏi và nội dung slide cùng lúc** nên phân biệt nghĩa tốt hơn. Đổi lại, nó chậm hơn, nên chỉ dùng ở bước verify cho khoảng 10 ứng viên, không dùng để quét toàn bộ.

**Không làm:** không gọi Hugging Face Inference API trả phí, không nhìn ảnh (model chỉ đọc chữ), không đổi bước retrieve/rank.

## 3. Hành vi chi tiết

### 3.1 Đầu vào cho mỗi ứng viên

`VerificationItem` có sẵn `ocr_context` (chữ trên slide) và `asr_context` (lời giảng). Text đưa vào model:

```text
passage = OCR + " " + ASR      (cắt còn tối đa ~1,500 ký tự; ưu tiên giữ OCR trước)
pair    = (raw_prompt, passage)
```

Model giới hạn 512 token, nên phải cắt. Giữ OCR trước vì tiêu đề và từ khóa slide ngắn mà mang nhiều thông tin.

Nếu cả OCR lẫn ASR đều rỗng (slide chỉ có hình) thì **không chấm bằng model**. Ứng viên đó được chuyển cho `PerceptualVisualVerifier` hiện có, để không bị loại oan chỉ vì không có chữ.

### 3.2 Chấm điểm

```text
logit       = cross_encoder.predict([pair, ...])      # chấm cả lô 1 lần
probability = sigmoid(logit)                           # 0..1
is_verified = probability >= THRESHOLD                 # mặc định 0.35 (sẽ chỉnh ở bước đo)
adjusted_confidence = round(clip(probability, 0.05, 0.98), 4)
reason = "Local text relevance 0.83 (cross-encoder/ms-marco-MiniLM-L6-v2): slide text and speech match the question."
         # nếu bị từ chối: "... 0.12: the slide text and speech do not answer the question."
```

- Chấm **một lô** cho cả 10 ứng viên trong một lần gọi model (nhanh hơn chấm từng cái).
- `reason` ≤ 500 ký tự, đúng ràng buộc của `VLMVerificationRecord`.
- `THRESHOLD` là tham số quan trọng nhất: cao quá thì nhiều câu hỏi hợp lệ thành "not found"; thấp quá thì không lọc được kết quả sai. Giá trị cuối cùng chọn ở mục 6.

### 3.3 Khi có lỗi

Làm theo đúng cách `ClaudeVerifier` đang làm (`verify_with_warning`):

| Tình huống | Xử lý |
|---|---|
| Chưa cài `sentence-transformers` | Lựa chọn hiện **mờ** trong Settings, kèm lý do `"sentence-transformers is not installed"` |
| Lần đầu dùng, máy không có mạng nên không tải được model | Dùng `PerceptualVisualVerifier`, kết quả tìm kiếm kèm cảnh báo: *"Local Hugging Face model could not load; used the basic text check instead."* |
| Model lỗi khi chấm | Như trên, chỉ áp dụng cho lần tìm đó |

Không bao giờ tự chuyển sang Gemini hay Claude, để tránh gọi API trả phí mà người dùng không chọn.

### 3.4 Tải model

- **Tải lười:** chỉ tải lần đầu có người chọn "Local (Hugging Face)", sau đó giữ trong bộ nhớ (singleton, có khóa để hai request song song không tải hai lần).
- Lần đầu tìm kiếm chậm hơn vài giây (tải khoảng 90 MB và nạp model). Mục 6 sẽ ghi số đo thật.
- Model lưu trong cache mặc định của Hugging Face (`~/.cache/huggingface`).

### 3.5 Cấu hình (biến môi trường, đều có mặc định)

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `HF_RERANK_MODEL` | `cross-encoder/ms-marco-MiniLM-L6-v2` | Đổi model, ví dụ `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` cho câu hỏi tiếng Việt |
| `HF_RERANK_THRESHOLD` | `0.35` (tạm) | Ngưỡng chấp nhận |
| `HF_RERANK_DEVICE` | `cpu` | `cuda` nếu có GPU |

### 3.6 Phạm vi áp dụng

- Theo đúng quy tắc hiện có của `select_verifier`: lựa chọn theo từng lần tìm **chỉ có hiệu lực khi server chạy verifier thật** (`USE_REAL_VERIFIER=1`). Server ở chế độ mock vẫn chạy offline như cũ.
- **Study notes** (`routers/notebooks.py` cũng nhận `ai_provider`): `hf_local` không sinh được văn bản, nên dùng bản tóm tắt dạng outline hiện có, giống lựa chọn "None".

## 4. Thay đổi code

| File | Thay đổi |
|---|---|
| `backend/app/pipeline/retrieval/hf_reranker.py` | **Mới.** `hf_rerank_available()`, `hf_rerank_model()`, class `HuggingFaceRerankVerifier(BaseVLMVerifier)` có `process`, `process_batch`, `verify_with_warning`; `sees_images = False` |
| `backend/app/pipeline/retrieval/providers.py` | `select_verifier`: thêm nhánh `"hf_local"` (singleton). `provider_options`: thêm `{"id": "hf_local", "label": "Local (Hugging Face)", "model": ..., "available": ...}`. Sửa docstring |
| `backend/app/schemas/search.py`, `backend/app/routers/notebooks.py` | `Literal["gemini", "claude", "none"]` thêm `"hf_local"` |
| `backend/app/routers/system.py` | Kiểu `AIProviderInfo.id` thêm `"hf_local"`, nếu có ràng buộc kiểu |
| `frontend/src/types.ts`, `services/api.ts` (3 chỗ), `services/auth.ts` | Union type và danh sách giá trị hợp lệ thêm `'hf_local'` |
| `frontend/src/components/SettingsModal.tsx` | Danh sách mặc định (khi server chưa trả lời) thêm `Local (Hugging Face)` |
| `backend/tests/unit/test_hf_reranker.py` | **Mới**, xem mục 5 |
| `backend/tests/unit/test_claude_verifier.py` | Phép kiểm tra tập lựa chọn thêm `"hf_local"` |

Ước tính: khoảng 150 dòng backend, khoảng 15 dòng frontend, khoảng 120 dòng test.

## 5. Kiểm thử

Unit test dùng **model giả** (trả logit cố định), không tải model thật, nên chạy nhanh và không cần mạng:

1. Điểm cao → `is_verified=True`, `adjusted_confidence` đúng bằng sigmoid đã kẹp, `reason` có tên model.
2. Điểm thấp → `is_verified=False`.
3. Thứ tự kết quả trùng thứ tự đầu vào; model được gọi **đúng 1 lần** cho cả lô.
4. Ứng viên không có OCR/ASR → chuyển cho verifier cục bộ, không gọi model cho ứng viên đó.
5. Text dài bị cắt ≤ 1,500 ký tự, OCR đứng trước.
6. Nạp model lỗi → dùng verifier cục bộ và trả cảnh báo; không ném exception ra ngoài.
7. `select_verifier(..., "hf_local")` trả về `HuggingFaceRerankVerifier`; `provider_options` có `hf_local`, và báo không khả dụng khi thiếu thư viện.
8. Toàn bộ bộ test hiện có vẫn pass.

Kiểm thử tay: chạy backend + frontend, chọn "Local (Hugging Face)", tìm vài câu, xem lý do (reason) hiện trên kết quả.

## 6. Đo hiệu quả (bằng chứng cho báo cáo)

Dùng `backend/scripts/eval_search.py` có sẵn, chạy cùng bộ câu hỏi với 2 cấu hình: **None** (đếm từ) và **Local HF**.

- **Bộ câu hỏi:** cần câu hỏi đã có gold span. File mẫu `eval_queries.sample.json` vẫn toàn `TODO`. Mình sẽ dùng bộ benchmark của Team B nếu đã có; nếu chưa, gán nhãn nhanh khoảng 15 câu cho 1–2 video đã ingest (có 2–3 câu "ngoài đề" để đo "not found").
- **Chỉ số:** Hit@1, Hit@5, MRR, tỉ lệ "not found" đúng ở câu ngoài đề, thời gian verify mỗi câu (ms), thời gian lần đầu (tải và nạp model).
- **Chỉnh `THRESHOLD`:** thử 0.2 / 0.35 / 0.5 / 0.65, chọn giá trị cân bằng Hit@1 và "not found" đúng, ghi lại bảng.
- **Trung thực:** bộ câu hỏi nhỏ, nên ghi rõ đây là kiểm tra sơ bộ, không phải kết luận chung.

## 7. Rủi ro và giới hạn

- **Không nhìn ảnh:** câu hỏi kiểu "the blue triangle diagram" vẫn cần Gemini hoặc Claude. Lựa chọn này mạnh ở câu hỏi về **nội dung chữ và lời giảng**.
- **Model tiếng Anh:** câu hỏi tiếng Việt cần đổi `HF_RERANK_MODEL` sang model đa ngôn ngữ. Proposal hiện giới hạn câu hỏi tiếng Anh.
- **OCR/ASR sai** thì cross-encoder cũng chấm sai: nó chỉ tốt bằng chữ nó đọc được.
- **Lần đầu chậm** do tải model; các lần sau nhanh.

## 8. Quy trình git (bạn tự chạy, mình chỉ đưa lệnh)

1. Tạo branch `feat/hf-local-reranker` từ `main` (đã cập nhật lên `4d356d7`).
2. Commit theo bước: verifier + test → nối vào providers/schemas → frontend → script/kết quả đo.
3. Push, mở PR vào `main` của nhóm, nhờ một bạn review.

## 9. Nộp Lab08 (thư mục `CS252/Week08/`)

Theo khung Week07:
- `README.md` + `.pdf`: vấn đề, feature, cách tích hợp Hugging Face (Hub + `sentence-transformers` cross-encoder), kết quả đo, AI usage, link PR.
- `Exercise01/src/`: bản sao các file đã thêm hoặc sửa.
- `Exercise01/results/`: kết quả đo.
- `Git Commit Log.md` + `.pdf`.
- Video demo: đề có yêu cầu, bạn quyết có quay hay không.

## 10. Câu hỏi cần bạn quyết khi review

1. Tên hiển thị: **"Local (Hugging Face)"** được chưa?
2. Ngưỡng tạm **0.35**, chỉnh sau khi đo: ok?
3. Bộ câu hỏi đo: đã có benchmark Team B gán gold span chưa, hay để mình gán nhanh khoảng 15 câu?
4. Có quay video demo không?
