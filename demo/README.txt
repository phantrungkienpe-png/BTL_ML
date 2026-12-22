DEMO PHÂN LOẠI SỞ THÍCH KÊNH MUA SẮM
Nhóm 20 · IT3190

Ứng dụng dùng pipeline SVM tuyến tính của kịch bản D đã lưu trong dự án.
Giữ thư mục demo cùng cấp với dataset.csv và results_nhom20.

Mở bằng chuột trên Windows

Mở thư mục demo trong File Explorer và nhấp đúp Mo-demo.bat. Ứng dụng sẽ
mở trong trình duyệt mặc định. Giữ cửa sổ Streamlit mở trong lúc sử dụng
và đóng cửa sổ đó khi muốn dừng demo.

Tệp Mo-demo.bat tự tìm .venv trong thư mục demo hoặc .venv ở thư mục gốc repo.
Nếu máy chưa có môi trường và các thư viện cần thiết, xem hướng dẫn bên dưới.

Chạy bằng môi trường .venv ở thư mục gốc repo

Mở PowerShell tại thư mục gốc của repo (nơi chứa dataset.csv và results_nhom20),
dùng Python 3.14 và chạy:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r demo\requirements.txt
    Set-Location demo
    ..\.venv\Scripts\python.exe -m streamlit run streamlit_app.py

(Nếu đã tạo .venv từ trước khi chạy notebook, chỉ cần bỏ qua dòng python -m venv .venv.)

Nếu muốn tạo môi trường riêng trong thư mục demo, mở PowerShell tại thư mục demo
rồi chạy với Python 3.14:

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run streamlit_app.py

Mở địa chỉ Streamlit in trong cửa sổ PowerShell, thường là http://127.0.0.1:8501.
Để dừng ứng dụng, nhấn Ctrl+C trong cửa sổ đó.

Thao tác trên giao diện

1. Chọn hồ sơ mẫu Online, Store hoặc Hybrid.
2. Giữ hoặc chỉnh số đơn online, lượt ghé cửa hàng và hai mức chi trung bình.
   Mức chi giữ đơn vị gốc của CSV. Mở 20 thông số hồ sơ để xem tab Giá trị gốc
   hoặc chọn tab Chỉnh sửa để thay đổi các thông số còn lại của hồ sơ.
3. Bấm Dự đoán. Giao diện hiện riêng nhãn hồ sơ mẫu trong dữ liệu, nhãn mô hình
   dự đoán và sáu đặc trưng tính từ đầu vào vừa gửi.
   Nếu có chỉnh sửa, app đặt dự đoán và sáu đặc trưng của đầu vào gốc cạnh
   kết quả sau khi chỉnh. Các giá trị khác ở độ chính xác hiển thị được in đậm.
4. Bấm Về giá trị gốc để khôi phục cả 24 thông số của hồ sơ đang chọn
   và xóa kết quả dự đoán trước đó.

Luồng dự đoán

    Chọn hồ sơ mẫu từ dataset.csv
        ↓
    Điền 24 thông số từ hồ sơ mẫu, cho phép chỉnh trước khi dự đoán
        ↓
    Bấm Dự đoán → ghép đủ 24 thuộc tính gốc và tính 6 đặc trưng tự tạo
        ↓
    Xếp 30 cột theo thứ tự trong metadata.json
        ↓
    Chạy pipeline_D.joblib
        Điền giá trị thiếu, chuẩn hóa cột số, mã hóa giới tính và hạng thành phố
        → SVM tuyến tính (C = 1, trọng số lớp mặc định)
        ↓
    Đổi mã dự đoán thành Online, Store hoặc Hybrid theo metadata.json
        ↓
    Hiển thị nhãn dự đoán và sáu đặc trưng tự tạo

Nhãn gốc của hồ sơ mẫu được giữ riêng để hiển thị và đối chiếu trên giao diện.
Nếu có chỉnh sửa, app chạy cùng pipeline D cho cả đầu vào gốc và đầu vào
đã chỉnh, rồi hiển thị kết quả cạnh nhau.

Ví dụ trình bày

Chọn Hybrid và giữ nguyên ba ô còn lại trong suốt ví dụ.

- Giữ Chi trung bình tại cửa hàng ở 17.754 rồi bấm Dự đoán. Mô hình trả về Hybrid.
- Nhập 80000 vào ô đó rồi bấm Dự đoán. Mô hình trả về Store và chênh lệch
  mức chi đổi từ 57.065 thành -5.181.
- Nhập 10000 rồi bấm Dự đoán. Mô hình trả về Online và chênh lệch mức chi
  là 64.819. Bảng vẫn lấy đầu vào gốc làm mốc so sánh.

Ở cả ba lượt, nhãn của hồ sơ mẫu trong dữ liệu là Hybrid.

Các tệp ứng dụng sử dụng

- dataset.csv chứa ba hồ sơ mẫu, lấy từ tập kiểm thử của Nhóm 20.
- results_nhom20/metadata.json ghi thứ tự cột và ánh xạ nhãn của mô hình.
- results_nhom20/pipeline_D.joblib chứa bước tiền xử lý và SVM đã huấn luyện.
- results_nhom20/test_results.csv cung cấp các chỉ số test hiển thị trong demo.
- streamlit_app.py dựng giao diện và tính sáu đặc trưng theo IT3190_Nhom20.ipynb.
