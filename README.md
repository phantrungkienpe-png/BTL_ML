# Phân loại sở thích kênh mua sắm

Bài tập lớn IT3190 · Nhóm 20 · Đại học Bách khoa Hà Nội

Dự án dùng thông tin hồ sơ và hành vi mua sắm để phân loại khách hàng thành **Online**, **Store** hoặc **Hybrid**. [Bộ dữ liệu mô phỏng](https://huggingface.co/datasets/shree0910/Online-vs-In-Store-Shopping-Behaviour-Dataset) có 11.789 hồ sơ, 24 thuộc tính đầu vào và một nhãn. Nhóm dùng Macro F1 để ba lớp có trọng số ngang nhau khi đánh giá.

## Năm kịch bản thực nghiệm

| Kịch bản | Đầu vào |
| --- | --- |
| A | 4 thuộc tính nhân khẩu học. |
| B | 16 thuộc tính, gồm A và thông tin công nghệ, thái độ. |
| C | 24 thuộc tính gốc, bổ sung giao dịch và trải nghiệm mua sắm. |
| D | 30 thuộc tính, gồm C và 6 đặc trưng tự tạo. |
| E | Lọc các đặc trưng của D sau mã hóa bằng Random Forest. |

Nhóm so sánh Logistic Regression, KNN, Decision Tree, Random Forest, SVM và XGBoost. Dữ liệu được chia phân tầng thành 9.431 hồ sơ huấn luyện và 2.358 hồ sơ kiểm thử. Nhóm dùng kiểm định chéo 5 phần trên tập huấn luyện để chọn cấu hình.

SVM tuyến tính ở **kịch bản D** đạt kết quả kiểm thử cao nhất theo Macro F1 trong các cấu hình được chọn. Mô hình đạt **99,41% Accuracy**, **0,9631 Macro F1** và **0,9041 F1 Hybrid**. Đây là kết quả trên bộ dữ liệu mô phỏng của đồ án.

## Chạy notebook

Mở PowerShell tại thư mục gốc của repo, dùng Python 3.14 và chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install jupyterlab ipykernel numpy==2.5.3 pandas==3.0.6 scikit-learn==1.9.1 xgboost==3.4.1 matplotlib==3.11.2 joblib==1.6.0
.\.venv\Scripts\jupyter-lab.exe IT3190_Nhom20.ipynb
```

Giữ [dataset.csv](dataset.csv) cạnh [IT3190_Nhom20.ipynb](IT3190_Nhom20.ipynb) và chạy các ô theo thứ tự. Notebook ghi bảng điểm, biểu đồ và pipeline đã huấn luyện vào thư mục `results_nhom20/`.

## Chạy demo Streamlit

1. **Cài đặt lần đầu** (bỏ qua nếu máy đã tạo `.venv` và cài thư viện cho demo): mở PowerShell tại thư mục gốc của repo (dùng Python 3.14) và chạy:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r demo\requirements.txt
   ```

   *(Nếu đã tạo `.venv` ở bước chạy notebook phía trên, chỉ cần chạy dòng `pip install` thứ hai.)*

2. **Mở demo:**
   - **Cách nhanh trên Windows:** vào thư mục `demo/` và nhấp đúp [Mo-demo.bat](demo/Mo-demo.bat).
   - **Hoặc chạy bằng PowerShell** từ thư mục gốc của repo:

     ```powershell
     Set-Location demo
     ..\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
     ```

Khi trình duyệt mở lên (hoặc mở địa chỉ in trong terminal), chọn hồ sơ mẫu, sửa số đơn online, lượt ghé cửa hàng hoặc mức chi ở hai kênh rồi bấm **Dự đoán**. Demo tính sáu đặc trưng tự tạo và trả về nhãn bằng pipeline D (đọc `metadata.json`, `pipeline_D.joblib` và `test_results.csv` trong `results_nhom20/`). Xem thêm hướng dẫn thao tác và ví dụ trình bày tại [demo/README.txt](demo/README.txt).
