# Dự đoán tình trạng sức khỏe bằng cây quyết định ID3

Ứng dụng viết bằng Pythondùng thuật toán **cây quyết định ID3** tự cài đặt để dự đoán khả năng mắc một số bệnh phổ biến từ các chỉ số xét nghiệm và triệu chứng. Người dùng chọn một bộ dữ liệu CSV, ứng dụng huấn luyện cây ngay lập tức, hiển thị **tập luật suy diễn** dạng `NẾU ... THÌ ...` và cho phép nhập thông số của một trường hợp mới để dự đoán.

## Tính năng

- Huấn luyện cây ID3 từ bất kỳ file CSV hợp lệ (cột cuối là cột nhãn).
- Tự động tiền xử lý: làm sạch, điền giá trị thiếu, cắt ngoại lai, chia cột số thành 4 khoảng theo tứ phân vị.
- Giao diện nhập liệu **tự sinh theo cấu trúc file CSV**: ô nhập số cho cột số, hộp chọn cho cột phân loại.
- Hiển thị toàn bộ tập luật suy diễn của cây đã học.
- Nạp thêm file CSV mới ngay trong ứng dụng (file được kiểm tra rồi sao chép vào thư mục `data/`).
- Kiểm tra chéo k-fold (`CrossValidation.py`) để ước lượng độ chính xác, tiền xử lý được học riêng trong từng fold để tránh rò rỉ dữ liệu.
- Thông báo lỗi bằng tiếng Việt, dễ hiểu.

## Yêu cầu hệ thống

- Python 3.10 trở lên (tác giả phát triển trên Python 3.14; phần logic đã được kiểm thử trên Python 3.12).
- Thư viện: `pandas`, `numpy`.
- `tkinter` (đi kèm bản cài Python chính thức trên Windows/macOS; trên Linux cài thêm `python3-tk`).

```bash
pip install pandas numpy
# Linux (Debian/Ubuntu):
sudo apt install python3-tk
```

## Chạy ứng dụng
**Windows:** nhấp đúp `ChayUngDung.bat`.
**Mọi hệ điều hành:**

```bash
cd Du_Doan_Suc_Khoe
python Main.py
```

## Hướng dẫn sử dụng

1. Mở ứng dụng. Ban đầu chưa có dữ liệu được nạp.
2. Chọn một bộ dữ liệu trong ô **Chọn bộ dữ liệu**, hoặc bấm **Nạp file CSV mới** để chọn file của riêng bạn.
3. Ứng dụng huấn luyện cây và hiển thị **Tập luật suy diễn** ở khung bên phải.
4. Nhập thông số ở khung **Nhập thông số dự đoán** (chấp nhận cả dấu phẩy thập phân, ví dụ `6,8`).
5. Bấm **Dự đoán** để xem kết quả ở khung **Kết quả dự đoán**.

## Cấu trúc thư mục

```
Du_Doan_Suc_Khoe/
├── Main.py                 # Điểm khởi chạy
├── GiaoDien.py             # Giao diện Tkinter (lớp UngDung)
├── CayQuyetDinh.py         # Thuật toán ID3: entropy, gain, tạo cây, gán nhãn, xuất luật
├── TienXuLy.py             # Làm sạch, học và áp dụng quy tắc tiền xử lý
├── QuanLyDuLieu.py         # Đọc/kiểm tra CSV, nạp file mới, tạo mẫu từ giao diện
├── CrossValidation.py      # Kiểm tra chéo k-fold
├── ChayUngDung.bat         # Chạy nhanh trên Windows
└── data/
    ├── 01_benh_thieu_mau.csv
    ├── 02_benh_suy_giap.csv
    ├── 03_benh_loang_xuong.csv
    └── gout.csv
```

## Định dạng file CSV

- Mã hóa **UTF-8** (có hoặc không có BOM), ngăn cách cột bằng **dấu phẩy**, dòng đầu là tên cột.
- **Cột cuối cùng luôn là cột nhãn** (kết quả cần dự đoán), các cột còn lại là thuộc tính.
- Tối thiểu 2 cột, tối thiểu **10 dòng** hợp lệ sau khi làm sạch, nhãn có ít nhất **2 giá trị khác nhau**.
- Ô thiếu có thể để trống hoặc ghi `?`, `-`, `na`, `n/a`, `nan`, `null`, `none`, `unknown`.
- Dòng trùng lặp và dòng thiếu nhãn sẽ bị loại.

## Bộ dữ liệu kèm theo

| File | Bệnh | Thuộc tính | Nhãn | Số mẫu |
|---|---|---|---|---|
| `01_benh_thieu_mau.csv` | Thiếu máu | Tuổi, Giới tính, Hemoglobin, Ferritin, Số lượng hồng cầu, Mệt mỏi chóng mặt | `Kết quả` (có/không) | 50 (25/25) |
| `02_benh_suy_giap.csv` | Suy giáp | Tuổi, Giới tính, TSH, FT4, Tăng cân bất thường, Sợ lạnh khô da | `Kết quả` (có/không) | 50 (25/25) |
| `03_benh_loang_xuong.csv` | Loãng xương | Tuổi, Giới tính, BMI, T-score mật độ xương, Canxi máu, Mức độ vận động | `Kết quả` (có/không) | 50 (25/25) |
| `gout.csv` | Gút | Tuổi, Giới tính, Axit uric, Uống rượu bia, Ăn nhiều đạm, Sưng đau khớp ngón chân cái, Tiền sử gia đình | `Kết luận` (bệnh gút/không bệnh gút) | 250 (37 gút / 213 không) |
