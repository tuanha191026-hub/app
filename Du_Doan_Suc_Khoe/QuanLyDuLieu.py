import os
import shutil
import sys
import pandas as pd
from TienXuLy import lamSach, thanhChuoi, hocQuyTac, apDungQuyTac, docSoDuong
soDongToiThieu = 10     # số dòng tối thiểu sau khi làm sạch

class LoiDuLieu(Exception):
    """Lỗi dữ liệu (thông báo được hiển thị cho người dùng)."""

# thư mục và cấu hình vị trí file csv
if getattr(sys, "frozen", False):        
    duongDanData = os.path.join(os.path.dirname(sys.executable), "data")
else:
    duongDanData = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def quetFileCsv(thuMucData):
    if not os.path.isdir(thuMucData):
        return []
    cacFile = [ten for ten in os.listdir(thuMucData) if ten.lower().endswith(".csv")]
    return sorted(cacFile, key=str.lower)

# Đọc file CSV thô. File phải lưu bằng UTF-8 và ngăn cách các cột bằng dấu phẩy.
def docFileCsv(duongDan):
    if not os.path.isfile(duongDan):
        raise LoiDuLieu(f"Không tìm thấy file: {duongDan}")
    try:
        bang = pd.read_csv(duongDan, encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise LoiDuLieu("File CSV phải được lưu bằng bảng mã UTF-8.")
    except pd.errors.EmptyDataError:
        raise LoiDuLieu("File CSV rỗng, không có dữ liệu.")
    except Exception as loi:
        raise LoiDuLieu(f"Không đọc được file CSV: {loi}")
    bang.columns = [str(cot).strip() for cot in bang.columns]
    return bang

# đọc và làm sạch bảng (chưa tiền xử lý các cột thuộc tính)
def docBangSach(duongDan):
    bang = docFileCsv(duongDan)
    if len(bang.columns) < 2:
        raise LoiDuLieu("File CSV phải có ít nhất 2 cột, ngăn cách bằng dấu phẩy (các thuộc tính và cột nhãn ở cuối).")

    tenNhan = bang.columns[-1]              # cột cuối luôn là cột nhãn
    thongBao = []

    # Bỏ dòng trùng và dòng thiếu nhãn (ô thiếu ở cột thuộc tính để TienXuLy điền)
    soDong = len(bang)
    bang = bang.drop_duplicates().copy()
    bang[tenNhan] = thanhChuoi(lamSach(bang[tenNhan]))
    bang = bang.dropna(subset=[tenNhan]).reset_index(drop=True)
    if len(bang) < soDong:
        thongBao.append(f"Đã bỏ {soDong - len(bang)} dòng trùng lặp hoặc thiếu nhãn.")

    if len(bang) < soDongToiThieu:
        raise LoiDuLieu(f"Chỉ còn {len(bang)} dòng hợp lệ (yêu cầu tối thiểu {soDongToiThieu} dòng).")
    if bang[tenNhan].nunique() < 2:
        raise LoiDuLieu(f"Cột nhãn '{tenNhan}' phải có ít nhất 2 giá trị khác nhau.")
    return bang, tenNhan, thongBao

# tiền xử lý dữ liệu
def docDuLieuCsv(duongDan):
    bang, tenNhan, thongBao = docBangSach(duongDan)

    try:
        quyTac = hocQuyTac(bang, tenNhan)
    except ValueError as loi:
        raise LoiDuLieu(str(loi))

    cacCotBoQua = [cot for cot in bang.columns[:-1] if cot not in quyTac]
    if cacCotBoQua:
        thongBao.append("Đã loại cột: " + ", ".join(cacCotBoQua)
                        + " (chỉ có 1 giá trị, toàn ô trống hoặc giống mã định danh).")

    bang = apDungQuyTac(bang, quyTac, tenNhan)
    return bang.values.tolist(), list(quyTac), tenNhan, quyTac, thongBao

# nạp file
def napFileCsvMoi(duongDanNguon, thuMucData):
    docDuLieuCsv(duongDanNguon)             # file lỗi sẽ ném LoiDuLieu
    duongDanDich = os.path.join(thuMucData, os.path.basename(duongDanNguon))
    if os.path.abspath(duongDanNguon) != os.path.abspath(duongDanDich):    # chưa nằm trong data
        shutil.copy2(duongDanNguon, duongDanDich)
    return duongDanDich

# tạo mẫu từ bàn phím để gán nhán cho trường hợp mới
def taoMauTuGiaoDien(giaTriNhap, quyTac):
    dong = {}
    for ten, qt in quyTac.items():
        chuoi = str(giaTriNhap.get(ten, "")).strip()
        if not chuoi:
            raise LoiDuLieu(f"Vui lòng nhập hoặc chọn giá trị cho '{ten}'.")

        if qt["loai"] == "so":
            try:
                dong[ten] = docSoDuong(ten, chuoi)
            except ValueError as loi:
                raise LoiDuLieu(str(loi))
        else:
            if chuoi not in qt["giaTri"]:
                raise LoiDuLieu(f"'{ten}' phải là một trong: {', '.join(qt['giaTri'])}.")
            dong[ten] = chuoi
            
    # Dùng đúng quy tắc đã học: cắt ngoại lai, đổi số thành nhãn khoảng...
    return apDungQuyTac(pd.DataFrame([dong]), quyTac).iloc[0].to_dict()
