import random
from CayQuyetDinh import taoCay, ganNhan
from TienXuLy import hocQuyTac, apDungQuyTac

def chiaFold(duLieu, k, hatGiong=0):
    dsDong = list(duLieu)               # sao chép để không làm đổi dữ liệu gốc
    random.seed(hatGiong)               # cùng hatGiong thì xáo trộn giống nhau
    random.shuffle(dsDong)

    cacFold = []
    for i in range(k):
        cacFold.append([])

    for i in range(len(dsDong)):
        cacFold[i % k].append(dsDong[i])    # dòng thứ i vào fold số (i % k)
    return cacFold


def doChinhXac(cay, duLieuKiemTra, cot):
    # tỉ lệ dòng được đoán đúng nhãn
    dung = 0
    for dong in duLieuKiemTra:
        mau = dict(zip(cot, dong))      # ghép tên cột với giá trị thành mẫu {tên cột: giá trị}
        if ganNhan(cay, mau) == dong[-1]:
            dung += 1
    return dung / len(duLieuKiemTra)


def kiemTraCheo(bang, tenNhan, k=5, hatGiong=0):
    # bang là bảng đã làm sạch (từ docBangSach), CHƯA tiền xử lý các cột thuộc tính
    # Trả về: list độ chính xác của từng fold, và độ chính xác trung bình
    if k < 2 or k > len(bang):
        raise ValueError("k phải từ 2 đến số dòng dữ liệu.")

    cacFold = chiaFold(range(len(bang)), k, hatGiong)      # chia theo số thứ tự dòng
    cacDoChinhXac = []

    for i in range(k):
        # fold i làm tập kiểm tra
        kiemTra = bang.iloc[cacFold[i]]

        # các fold còn lại ghép thành tập huấn luyện
        soThuTuHuanLuyen = []
        for j in range(k):
            if j != i:
                soThuTuHuanLuyen = soThuTuHuanLuyen + cacFold[j]
        huanLuyen = bang.iloc[soThuTuHuanLuyen]

        # Tiền xử lý phải làm TRONG mỗi lần lặp: quy tắc chỉ học từ huanLuyen rồi áp dụng cho kiemTra.
        # Nếu học trên cả bảng trước khi chia fold, thông tin của tập kiểm tra
        # (trung vị, mốc, ...) lọt vào lúc huấn luyện làm kết quả đẹp hơn thực tế.
        quyTac = hocQuyTac(huanLuyen, tenNhan)
        cot = list(quyTac)
        hl = apDungQuyTac(huanLuyen, quyTac, tenNhan).values.tolist()
        kt = apDungQuyTac(kiemTra, quyTac, tenNhan).values.tolist()

        cay = taoCay(hl, cot)
        cacDoChinhXac.append(doChinhXac(cay, kt, cot))

    trungBinh = sum(cacDoChinhXac) / k
    return cacDoChinhXac, trungBinh
