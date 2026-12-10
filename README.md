# Dự đoán tình trạng sức khỏe bằng cây quyết định ID3

Ứng dụng desktop (Tkinter) dùng thuật toán cây quyết định ID3 để học từ một bộ dữ liệu CSV, sau đó dự đoán nhãn (ví dụ tình trạng sức khỏe) cho một trường hợp mới và hiển thị tập luật suy diễn mà cây đã học.

> Ứng dụng chỉ mang tính học tập và tham khảo, không thay thế chẩn đoán y khoa.

## Chức năng

1. Đọc file CSV và tự động làm sạch dữ liệu.
2. Huấn luyện cây quyết định ID3 từ dữ liệu đó.
3. Nhập thông số của một trường hợp mới để dự đoán kết quả.
4. Hiển thị toàn bộ tập luật dạng `NẾU ... THÌ ...`.

## Cấu trúc dự án

```
.
├── Main.py            # Điểm khởi động ứng dụng
├── GiaoDien.py        # Giao diện Tkinter
├── CayQuyetDinh.py    # Thuật toán ID3, gán nhãn, xuất tập luật
├── QuanLyDuLieu.py    # Đọc CSV, kiểm tra dữ liệu, nạp file mới
├── ChayUngDung.bat    # Khởi động nhanh
├── TienXuLy.py        # Làm sạch dữ liệu, chia khoảng cột số
└── data/              # Chứa các file CSV (tự dùng, nằm cạnh chương trình)
```

## Cài đặt và chạy

Yêu cầu: Python 3 và thư viện `pandas`. Tkinter đi kèm sẵn với Python trên Windows.

```bash
pip install pandas
python Main.py
```
Hoặc click ChayUngDung.bat 
```
Khi mở lên, ứng dụng luôn ở trạng thái **"Chưa có dữ liệu"**. Bạn cần chọn hoặc nạp một bộ dữ liệu trước khi dự đoán. Nút **Dự đoán** bị khóa cho đến khi có dữ liệu. Ứng dụng **không ghi nhớ** file đã dùng lần trước.

## Giao diện chính

| Khu vực | Vị trí | Chức năng |
|---|---|---|
| Bộ dữ liệu CSV | Phía trên | Chọn bộ dữ liệu có sẵn hoặc nạp file CSV mới |
| Nhập thông số dự đoán | Bên trái, phía trên | Ô nhập/chọn giá trị cho từng thuộc tính |
| Nút Dự đoán | Bên trái, ở giữa | Chạy dự đoán với các giá trị đã nhập |
| Kết quả dự đoán | Bên trái, phía dưới | Hiển thị nhãn được dự đoán |
| Tập luật suy diễn | Bên phải | Danh sách luật `NẾU ... THÌ ...` của cây |
| Thanh trạng thái | Dưới cùng | Thông tin về bộ dữ liệu và cây đang dùng |

## Chuẩn bị file dữ liệu CSV

File CSV cần đáp ứng các yêu cầu sau, nếu không ứng dụng sẽ báo lỗi và không nạp file:

- Lưu bằng bảng mã **UTF-8**.
- Các cột ngăn cách bằng **dấu phẩy**.
- Có **ít nhất 2 cột**. Các cột đầu là thuộc tính, **cột cuối cùng luôn là cột nhãn** (kết quả cần dự đoán).
- Dòng đầu tiên là tên cột.
- Sau khi làm sạch, còn **ít nhất 10 dòng** hợp lệ.
- Cột nhãn có **ít nhất 2 giá trị khác nhau**.

Ví dụ:

```csv
Tuoi,NhipTim,HutThuoc,TinhTrang
45,82,co,benh
30,70,khong,khoe
```

### Ứng dụng tự xử lý dữ liệu

Bạn không cần làm sạch dữ liệu thủ công. Ứng dụng tự động:

- **Bỏ dòng trùng lặp** và **bỏ dòng thiếu nhãn**.
- **Coi các ký hiệu sau là ô trống**: ô rỗng, `?`, `-`, `na`, `n/a`, `nan`, `null`, `none`, `unknown`.
- **Điền ô trống ở cột thuộc tính**: cột số dùng trung vị, cột chữ dùng giá trị xuất hiện nhiều nhất.
- **Loại cột không hữu ích**: cột chỉ có 1 giá trị, cột toàn ô trống, hoặc cột chữ giống mã định danh (mã số, tên riêng).
- **Cột số có nhiều giá trị** (hơn 10 giá trị khác nhau): cắt giá trị ngoại lai rồi chia thành 4 khoảng theo các mốc tứ phân vị, ví dụ `≤ 40`, `40 - 52`, `52 - 65`, `> 65`.
- **Cột số ít giá trị** (từ 10 giá trị khác nhau trở xuống) được xem như cột phân loại.
- **Giá trị số nhỏ hơn hoặc bằng 0** được coi là nhập sai và xử lý như ô trống.

Nếu số dòng hoặc số thuộc tính trên thanh trạng thái ít hơn dự kiến, hãy kiểm tra lại dữ liệu gốc.

## Nạp bộ dữ liệu

### Cách 1: Chọn bộ dữ liệu có sẵn

1. Mở danh sách **"Chọn bộ dữ liệu"** ở phía trên.
2. Chọn một file CSV. Danh sách liệt kê các file `.csv` trong thư mục `data` cạnh chương trình.
3. Ứng dụng huấn luyện lại cây ngay khi bạn chọn.

### Cách 2: Nạp file CSV mới

1. Bấm nút **"Nạp file CSV mới"**.
2. Chọn file CSV trên máy tính.
3. Nếu file hợp lệ, ứng dụng sao chép file vào thư mục `data`, thêm vào danh sách và huấn luyện ngay.

Nếu file không hợp lệ, một hộp thoại báo lỗi nêu rõ lý do. Dữ liệu đang dùng không bị ảnh hưởng.

## Dự đoán cho một trường hợp mới

Sau khi nạp dữ liệu, khung **"Nhập thông số dự đoán"** hiện các ô tương ứng với từng thuộc tính.

1. **Thuộc tính dạng số**: gõ giá trị vào ô. Chỉ nhập số lớn hơn 0. Có thể dùng dấu phẩy hoặc dấu chấm thập phân (`36,5` hoặc `36.5`).
2. **Thuộc tính dạng chữ/phân loại**: chọn một giá trị trong danh sách thả xuống. Danh sách chỉ chứa các giá trị có trong dữ liệu huấn luyện.
3. Bấm **"Dự đoán"**.
4. Xem kết quả ở khung **"Kết quả dự đoán"**, hiển thị dạng `tên nhãn: giá trị`.

Nếu để trống ô, nhập sai số hoặc nhập số không dương, ứng dụng sẽ hiện cảnh báo và chỉ rõ ô cần sửa.

## Đọc tập luật suy diễn

Khung bên phải hiển thị mọi luật mà cây đã học. Mỗi luật là một đường đi từ gốc đến một lá của cây:

```
1. NẾU HutThuoc = co VÀ Tuoi = > 52 THÌ TinhTrang = benh
```

Cách đọc: nếu tất cả điều kiện ở phần `NẾU` cùng đúng thì kết luận là giá trị sau `THÌ`.

- Với cột số, giá trị trong luật là **khoảng** (như `> 52`), không phải số cụ thể.
- Luật chỉ gồm các thuộc tính mà cây thật sự dùng, một số thuộc tính có thể không xuất hiện.
- Khung này chỉ để đọc, không chỉnh sửa được.

## Thanh trạng thái

| Mục | Ý nghĩa |
|---|---|
| File | Tên bộ dữ liệu đang dùng |
| Dòng | Số dòng dữ liệu sau khi làm sạch |
| Thuộc tính | Số cột thuộc tính còn lại sau khi loại cột không hữu ích |
| Số lá | Số luật (số nhánh kết thúc) của cây |
| Độ sâu | Độ sâu lớn nhất của cây |
| Thư mục data | Nơi ứng dụng đọc và lưu các file CSV |

## Các lỗi thường gặp

| Thông báo / hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| File CSV phải được lưu bằng bảng mã UTF-8 | File lưu bằng bảng mã khác | Mở file bằng Excel hoặc Notepad, chọn *Save As* và đặt Encoding là UTF-8 |
| File CSV phải có ít nhất 2 cột | Sai dấu ngăn cách (dấu chấm phẩy, tab) hoặc chỉ có 1 cột | Đổi dấu ngăn cách thành dấu phẩy |
| Chỉ còn ... dòng hợp lệ (yêu cầu tối thiểu 10 dòng) | Quá ít dữ liệu, hoặc nhiều dòng trùng/thiếu nhãn | Bổ sung thêm dữ liệu |
| Cột nhãn phải có ít nhất 2 giá trị khác nhau | Cột cuối chỉ có một giá trị | Kiểm tra cột cuối đã đúng là cột nhãn chưa |
| Không còn cột thuộc tính hợp lệ nào | Mọi cột thuộc tính đều bị loại | Kiểm tra lại nội dung các cột |
| Vui lòng nhập hoặc chọn giá trị cho '...' | Còn ô nhập để trống | Điền đủ tất cả ô |
| '...' phải là một số / phải lớn hơn 0 | Nhập chữ hoặc số không dương | Nhập số lớn hơn 0 |
| Không thể sao chép file vào thư mục data | Thiếu quyền ghi hoặc thư mục bị khóa | Kiểm tra quyền ghi của thư mục chứa chương trình |
| Nút Dự đoán bị mờ | Chưa nạp dữ liệu | Chọn bộ dữ liệu hoặc nạp file CSV mới |

## Mẹo sử dụng

- Dữ liệu càng nhiều dòng và càng đa dạng thì cây càng đáng tin cậy.
- Có thể đặt nhiều bộ dữ liệu vào thư mục `data` rồi chuyển qua lại để so sánh các tập luật.
- Nếu kết quả dự đoán có vẻ lạ, hãy đọc tập luật bên phải để xem trường hợp của bạn rơi vào nhánh nào.
- Với giá trị chưa từng xuất hiện trong nhánh đã học, ứng dụng tự dùng nhãn phổ biến nhất của nhánh đó làm kết quả.
