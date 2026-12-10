import math


def demNhan(duLieu):
    dem = {}
    for i in duLieu:
       nhan = i[-1]
       dem[nhan] = dem.get(nhan,0)+1
    return dem


def nhanMax(duLieu):
    dem = demNhan(duLieu)
    return max(dem,key=dem.get)


def entropy(dl):
    e=0.00
    for i in demNhan(dl).values():
        xs = i/len(dl)
        e -= xs * math.log2(xs)
    return e


def chiaNhom(duLieu,viTri):
    cacNhom={}
    for dong in duLieu:
        i = dong[viTri]
        if i not in cacNhom:
            cacNhom[i] =[]
        cacNhom[i].append(dong)
    return cacNhom


def gain(duLieu,viTri):
    eCon=0.00
    for nhom in chiaNhom(duLieu,viTri).values():
        eCon += len(nhom)/len(duLieu) * entropy(nhom)
    return entropy(duLieu) - eCon


def taoCay(duLieu,cot):
    if len(demNhan(duLieu)) == 1 or len(cot) == 0:
        return nhanMax(duLieu)

    cacDoLoi = [gain(duLieu,i) for i in range(len(cot))]
    viTriTot = cacDoLoi.index(max(cacDoLoi))

    cotConLai = cot[:viTriTot] + cot[viTriTot+1:]
    nut = {
            "cot":cot[viTriTot],
            "nhanh":{},
            "macDinh":nhanMax(duLieu)
            }

    for giaTri,nhom in chiaNhom(duLieu,viTriTot).items():
        nhomMoi = [dong[:viTriTot]+dong[viTriTot+1:] for dong in nhom]
        nut["nhanh"][giaTri] = taoCay(nhomMoi,cotConLai)
    return nut


def ganNhan(cay,mau):
    nut = cay
    while isinstance(nut,dict):
        i = mau[nut["cot"]]
        if i not in nut["nhanh"]:
            return nut["macDinh"]
        nut = nut["nhanh"][i]
    return nut


def xuatTapLuat(cay, tenNhan):
    """Duyệt cây quyết định từ gốc đến lá để sinh danh sách chuỗi luật suy diễn."""
    danhSachLuat = []

    if not isinstance(cay, dict):
        danhSachLuat.append(f"1. THÌ {tenNhan} = {cay}")
        return danhSachLuat

    def duyetNhanh(nut, cacDieuKien):
        if not isinstance(nut, dict):
            chuoiDieuKien = " VÀ ".join(
                f"{tenCot} = {giaTri}" for tenCot, giaTri in cacDieuKien
            )
            soThuTu = len(danhSachLuat) + 1
            danhSachLuat.append(
                f"{soThuTu}. NẾU {chuoiDieuKien} THÌ {tenNhan} = {nut}"
            )
            return

        tenCot = nut["cot"]
        for giaTri, nutCon in nut["nhanh"].items():
            duyetNhanh(nutCon, cacDieuKien + [(tenCot, giaTri)])

    duyetNhanh(cay, [])
    return danhSachLuat
