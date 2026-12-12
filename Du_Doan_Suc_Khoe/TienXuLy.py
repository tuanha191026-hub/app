import numpy as np
import pandas as pd
kyHieuThieu = {"", "?", "-", "na", "n/a", "nan", "null", "none", "unknown"}
nguongSoGiaTri = 10     # cột số có <= 10 giá trị khác nhau thì coi là cột phân loại

def lamTron(so, chuSo=3):
    return float(f"{float(so):.{chuSo}g}")

def dinhDang(so, chuSo=3):

    return np.format_float_positional(lamTron(so, chuSo), trim="-")

def taoNhanKhoang(q1, q2, q3):
    return [f"0 - {dinhDang(q1)}", f"{dinhDang(q1)} - {dinhDang(q2)}",
            f"{dinhDang(q2)} - {dinhDang(q3)}", f"> {dinhDang(q3)}"]

#Đổi một số thành nhãn khoảng theo 3 mốc (Q1, Q2, Q3)
def chiaKhoang(giaTri, moc):
    nhan = taoNhanKhoang(*moc)
    for i in range(3):
        if giaTri <= moc[i]:
            return nhan[i]
    return nhan[3]

#Làm sạch dữ liệu từng cột
def lamSach(cot):
    if pd.api.types.is_numeric_dtype(cot) and not pd.api.types.is_bool_dtype(cot):
        return cot
    cot = cot.astype("string").str.strip().str.lower()
    return cot.where(~cot.isin(kyHieuThieu), pd.NA)

def thanhChuoi(cot):
    """Cột số ít giá trị dùng như cột phân loại: 1.0 -> "1"."""
    if pd.api.types.is_numeric_dtype(cot):
        return cot.map(lambda v: dinhDang(v, 12) if pd.notna(v) else pd.NA)   # 12 chữ số: không gộp các giá trị khác nhau
    return cot

#Học quy tắc từng cột
def hocCotSo(so):
    q1, q3 = so.quantile(0.25), so.quantile(0.75)
    bien = (q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1))     # ngoài biên này là ngoại lai
    so = so.clip(*bien)
    moc = tuple(lamTron(so.quantile(p)) for p in (0.25, 0.5, 0.75))   # so đã > 0 nên Q1, Q2, Q3 luôn > 0
    return {"loai": "so", "bien": bien,
            "trungVi": moc[1],                              # giá trị điền ô thiếu
            "moc": moc,                                     # mốc chia khoảng Q1, Q2, Q3
            "giaTri": list(dict.fromkeys(taoNhanKhoang(*moc)))}

def hocQuyTac(bang, tenNhan):
    quyTac = {}
    for ten in bang.columns:
        if ten == tenNhan:
            continue
        coDuLieu = lamSach(bang[ten]).dropna()
        if coDuLieu.nunique() <= 1:
            continue                                        # toàn ô trống hoặc chỉ 1 giá trị -> bỏ

        so = pd.to_numeric(coDuLieu, errors="coerce").dropna().astype("float64")
        laSo = len(so) >= 0.9 * len(coDuLieu)               # ít nhất 90% ô đọc được thành số
        soDuong = so[so > 0]                                # giá trị <= 0 là nhập sai, không dùng để học

        if laSo and soDuong.nunique() > nguongSoGiaTri:
            quyTac[ten] = hocCotSo(soDuong)
        elif len(so) == 0 and coDuLieu.nunique() >= 0.9 * len(bang):
            continue                                        # cột chữ giống mã định danh (id, tên)
        else:
            chu = thanhChuoi(coDuLieu)
            quyTac[ten] = {"loai": "chu", "yeuVi": str(chu.mode().iloc[0]),
                           "giaTri": sorted(chu.unique())}

    if not quyTac:
        raise ValueError("Không còn cột thuộc tính hợp lệ nào.")
    return quyTac

#Áp dụng quy tắc (dữ liệu CSV và dữ liệu nhập từ giao diện)
def apDungQuyTac(bang, quyTac, tenNhan=None):
    ketQua = pd.DataFrame(index=bang.index)
    for ten, qt in quyTac.items():
        cot = lamSach(bang[ten])
        if qt["loai"] == "so":
            so = pd.to_numeric(cot, errors="coerce").astype("float64")
            so = so.where(so > 0)                           # giá trị <= 0 coi là thiếu
            so = so.clip(*qt["bien"]).fillna(qt["trungVi"])  # cắt ngoại lai rồi điền thiếu
            ketQua[ten] = so.map(lambda v: chiaKhoang(v, qt["moc"]))
        else:
            ketQua[ten] = thanhChuoi(cot).fillna(qt["yeuVi"]).astype(str)
    if tenNhan is not None and tenNhan in bang.columns:
        ketQua[tenNhan] = bang[tenNhan].astype(str)
    return ketQua

#Kiểm tra số người dùng nhập
def docSoDuong(ten, chuoi):
    try:
        so = float(str(chuoi).strip().replace(",", "."))    # chấp nhận cả "36,5"
    except ValueError:
        raise ValueError(f"'{ten}' phải là một số (nhận: '{chuoi}').")
    if not 0 < so < float("inf"):
        raise ValueError(f"'{ten}' phải lớn hơn 0 (nhận: '{chuoi}').")
    return so
