import logging
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from CayQuyetDinh import ganNhan, taoCay, xuatTapLuat
from QuanLyDuLieu import (
    LoiDuLieu,
    duongDanData,
    docDuLieuCsv,
    napFileCsvMoi,
    quetFileCsv,
    taoMauTuGiaoDien,
)


def tinhDoSauVaSoLa(cay):
    """Trả về (soLa, doSau) của cây quyết định để hiển thị trên thanh trạng thái."""
    if not isinstance(cay, dict):
        return 1, 1
    tongLa = 0
    doSauLonNhat = 0
    for nutCon in cay["nhanh"].values():
        laCon, sauCon = tinhDoSauVaSoLa(nutCon)
        tongLa += laCon
        if sauCon > doSauLonNhat:
            doSauLonNhat = sauCon
    return max(tongLa, 1), doSauLonNhat + 1


class UngDung(tk.Tk):
    """Giao diện chính của ứng dụng dự đoán tình trạng sức khỏe bằng cây ID3."""

    def __init__(self):
        super().__init__()
        self.title("Dự đoán tình trạng sức khỏe - Cây quyết định ID3")
        self.geometry("1160x720")
        self.minsize(920, 600)

        self.thuMucData = duongDanData
        self.cayQuyetDinh = None
        self.danhSachCot = []
        self.tenNhan = ""
        self.thongTinCot = {}
        self.duLieuHuanLuyen = []
        self.oNhapTheoCot = {}
        self.tenFileDangDung = None

        self.thietLapPhongChu()
        self.dungGiaoDien()
        self.khoiDongDuLieu()

    def report_callback_exception(self, loaiLoi, giaTriLoi, vetLoi):
        """Ghi nhận mọi lỗi phát sinh trong vòng lặp Tkinter và thông báo tiếng Việt."""
        logging.error("Lỗi giao diện không mong muốn", exc_info=(loaiLoi, giaTriLoi, vetLoi))
        messagebox.showerror(
            "Đã xảy ra lỗi",
            f"Ứng dụng gặp sự cố ngoài ý muốn:\n{giaTriLoi}\n\nChi tiết đã được ghi vào nhatKy.log.",
        )

    def thietLapPhongChu(self):
        """Thiết lập font Segoe UI đồng bộ cho các thành phần ttk."""
        kieu = ttk.Style(self)
        kieu.configure(".", font=("Segoe UI", 10))
        kieu.configure("TButton", font=("Segoe UI", 10), padding=(10, 5))
        kieu.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))

    def dungGiaoDien(self):
        """Khởi tạo bố cục: thanh dữ liệu trên, trái nhập/kết quả, phải tập luật, dưới trạng thái."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Khu vực trên: Quản lý bộ dữ liệu
        khungDuLieu = ttk.LabelFrame(self, text="Bộ dữ liệu CSV", padding=10)
        khungDuLieu.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 6))
        khungDuLieu.columnconfigure(1, weight=1)

        ttk.Label(khungDuLieu, text="Chọn bộ dữ liệu:").grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.bienFileChon = tk.StringVar()
        self.hopChonFile = ttk.Combobox(
            khungDuLieu,
            textvariable=self.bienFileChon,
            state="readonly",
            font=("Segoe UI", 10),
        )
        self.hopChonFile.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.hopChonFile.bind("<<ComboboxSelected>>", self.xuLyChonFileTrongDanhSach)

        self.nutNapMoi = ttk.Button(
            khungDuLieu,
            text="Nạp file CSV mới",
            command=self.xuLyNapFileCsvMoi,
        )
        self.nutNapMoi.grid(row=0, column=2)

        # Khu vực giữa: Chia trái (nhập + kết quả) và phải (tập luật)
        khungChinh = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        khungChinh.grid(row=1, column=0, sticky="nsew", padx=12, pady=6)

        # Khung trái
        khungTrai = ttk.Frame(khungChinh, width=420)
        khungTrai.columnconfigure(0, weight=1)
        khungTrai.rowconfigure(0, weight=1)
        khungChinh.add(khungTrai, weight=1)

        khungNhapCha = ttk.LabelFrame(khungTrai, text="Nhập thông số dự đoán", padding=8)
        khungNhapCha.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
        khungNhapCha.columnconfigure(0, weight=1)
        khungNhapCha.rowconfigure(0, weight=1)

        self.khungCuonNhap = tk.Canvas(khungNhapCha, highlightthickness=0)
        thanhCuonNhap = ttk.Scrollbar(khungNhapCha, orient=tk.VERTICAL, command=self.khungCuonNhap.yview)
        self.khungCuonNhap.configure(yscrollcommand=thanhCuonNhap.set)
        self.khungCuonNhap.grid(row=0, column=0, sticky="nsew")
        thanhCuonNhap.grid(row=0, column=1, sticky="ns")

        self.vungNhapDong = ttk.Frame(self.khungCuonNhap)
        self.vungNhapDong.columnconfigure(1, weight=1)
        self.idCuaSoNhap = self.khungCuonNhap.create_window((0, 0), window=self.vungNhapDong, anchor="nw")
        self.vungNhapDong.bind(
            "<Configure>",
            lambda suKien: self.khungCuonNhap.configure(scrollregion=self.khungCuonNhap.bbox("all")),
        )
        self.khungCuonNhap.bind(
            "<Configure>",
            lambda suKien: self.khungCuonNhap.itemconfigure(self.idCuaSoNhap, width=suKien.width),
        )

        khungNutDuDoan = ttk.Frame(khungTrai)
        khungNutDuDoan.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        khungNutDuDoan.columnconfigure(0, weight=1)

        self.nutDuDoan = ttk.Button(
            khungNutDuDoan,
            text="Dự đoán",
            command=self.xuLyDuDoan,
        )
        self.nutDuDoan.grid(row=0, column=0, sticky="ew")

        khungKetQua = ttk.LabelFrame(khungTrai, text="Kết quả dự đoán", padding=14)
        khungKetQua.grid(row=2, column=0, sticky="ew")
        khungKetQua.columnconfigure(0, weight=1)

        self.nhanKetLuan = ttk.Label(
            khungKetQua,
            text="Chưa có kết quả",
            font=("Segoe UI", 16, "bold"),
            foreground="#1D4ED8",
            wraplength=370,
        )
        self.nhanKetLuan.grid(row=0, column=0, sticky="w", pady=6)

        # Khung phải: Chỉ hiển thị tập luật suy diễn
        khungTapLuat = ttk.LabelFrame(khungChinh, text="Tập luật suy diễn", padding=8)
        khungTapLuat.columnconfigure(0, weight=1)
        khungTapLuat.rowconfigure(0, weight=1)
        khungChinh.add(khungTapLuat, weight=2)

        self.hopTapLuat = scrolledtext.ScrolledText(
            khungTapLuat,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            state=tk.DISABLED,
        )
        self.hopTapLuat.grid(row=0, column=0, sticky="nsew")

        # Khu vực dưới cùng: Thanh trạng thái và miễn trừ cố định
        khungDuoi = ttk.Frame(self, padding=(12, 4, 12, 8))
        khungDuoi.grid(row=2, column=0, sticky="ew")
        khungDuoi.columnconfigure(0, weight=1)

        self.bienTrangThai = tk.StringVar()
        ttk.Label(
            khungDuoi,
            textvariable=self.bienTrangThai,
            font=("Segoe UI", 9),
            foreground="#374151",
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            khungDuoi,
            text="Chỉ mang tính học tập và tham khảo, không thay thế chẩn đoán y khoa.",
            font=("Segoe UI", 9, "italic"),
            foreground="#6B7280",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

    def capNhatDanhSachCombobox(self, tenFileChon=None):
        """Quét lại thư mục data và cập nhật giá trị cho Combobox bộ dữ liệu."""
        danhSachCsv = quetFileCsv(self.thuMucData)
        self.hopChonFile["values"] = danhSachCsv
        if tenFileChon and tenFileChon in danhSachCsv:
            self.bienFileChon.set(tenFileChon)
        else:
            self.bienFileChon.set("")
        return danhSachCsv

    def khoiDongDuLieu(self):
        """Quét thư mục data và đưa ứng dụng về trạng thái chưa có dữ liệu."""
        self.capNhatDanhSachCombobox()
        self.datTrangThaiChuaCoDuLieu()

    def datTrangThaiChuaCoDuLieu(self):
        """Vô hiệu hóa vùng dự đoán, tập luật và hiển thị hướng dẫn ban đầu."""
        self.cayQuyetDinh = None
        self.danhSachCot = []
        self.tenNhan = ""
        self.thongTinCot = {}
        self.duLieuHuanLuyen = []
        self.oNhapTheoCot = {}
        self.tenFileDangDung = None

        for thanhPhan in self.vungNhapDong.winfo_children():
            thanhPhan.destroy()

        nhanHuongDan = ttk.Label(
            self.vungNhapDong,
            text="Chưa có dữ liệu huấn luyện. Hãy bấm 'Nạp file CSV mới' để bắt đầu.",
            font=("Segoe UI", 10, "italic"),
            foreground="#4B5563",
            wraplength=350,
            justify=tk.LEFT,
        )
        nhanHuongDan.grid(row=0, column=0, columnspan=2, padx=8, pady=18, sticky="w")

        self.nutDuDoan.configure(state=tk.DISABLED)
        self.ghiHopVanBan(self.hopTapLuat, "")
        self.nhanKetLuan.configure(text="Chưa có dữ liệu")

        self.bienTrangThai.set(
            f"Trạng thái: Chưa có dữ liệu | Thư mục data: {self.thuMucData}"
        )

    def dungVungNhapThongSo(self):
        """Xóa vùng nhập cũ và dựng các ô nhập mới tương ứng với các cột thuộc tính."""
        for thanhPhan in self.vungNhapDong.winfo_children():
            thanhPhan.destroy()
        self.oNhapTheoCot = {}

        for chiSo, tenCot in enumerate(self.danhSachCot):
            thongTin = self.thongTinCot[tenCot]
            ttk.Label(
                self.vungNhapDong,
                text=f"{tenCot}:",
                font=("Segoe UI", 10),
            ).grid(row=chiSo, column=0, sticky="w", padx=(6, 10), pady=6)

            bienGiaTri = tk.StringVar()
            if thongTin["loai"] == "so":
                oNhap = ttk.Entry(self.vungNhapDong, textvariable=bienGiaTri, font=("Segoe UI", 10))
                oNhap.grid(row=chiSo, column=1, sticky="ew", padx=(0, 8), pady=6)
            else:
                hopChon = ttk.Combobox(
                    self.vungNhapDong,
                    textvariable=bienGiaTri,
                    values=thongTin["giaTri"],
                    state="readonly",
                    font=("Segoe UI", 10),
                )
                if thongTin["giaTri"]:
                    bienGiaTri.set(thongTin["giaTri"][0])
                hopChon.grid(row=chiSo, column=1, sticky="ew", padx=(0, 8), pady=6)

            self.oNhapTheoCot[tenCot] = bienGiaTri

    def napVaHuanLuyen(self, duongDan):
        """Đọc CSV, huấn luyện cây ID3, dựng giao diện nhập và xuất tập luật."""
        duLieu, cot, tenNhan, thongTinCot, _ = docDuLieuCsv(duongDan)
        cay = taoCay(duLieu, cot)

        self.duLieuHuanLuyen = duLieu
        self.danhSachCot = cot
        self.tenNhan = tenNhan
        self.thongTinCot = thongTinCot
        self.cayQuyetDinh = cay
        self.tenFileDangDung = os.path.basename(duongDan)

        self.dungVungNhapThongSo()
        self.nutDuDoan.configure(state=tk.NORMAL)

        danhSachLuat = xuatTapLuat(self.cayQuyetDinh, self.tenNhan)
        self.ghiHopVanBan(self.hopTapLuat, "\n\n".join(danhSachLuat))
        self.nhanKetLuan.configure(text="Sẵn sàng dự đoán")

        soLa, doSau = tinhDoSauVaSoLa(self.cayQuyetDinh)
        self.bienTrangThai.set(
            f"File: {self.tenFileDangDung} | Dòng: {len(self.duLieuHuanLuyen)} | "
            f"Thuộc tính: {len(self.danhSachCot)} | Số lá: {soLa} | Độ sâu: {doSau} | "
            f"Thư mục data: {self.thuMucData}"
        )

    def xuLyChonFileTrongDanhSach(self, _suKien=None):
        """Huấn luyện lại ngay khi người dùng chọn một bộ dữ liệu từ Combobox."""
        tenFile = self.bienFileChon.get().strip()
        if not tenFile:
            return
        duongDan = os.path.join(self.thuMucData, tenFile)
        try:
            self.napVaHuanLuyen(duongDan)
        except LoiDuLieu as loi:
            messagebox.showerror("Dữ liệu không hợp lệ", str(loi))
            if self.tenFileDangDung:
                self.bienFileChon.set(self.tenFileDangDung)
            else:
                self.bienFileChon.set("")

    def xuLyNapFileCsvMoi(self):
        """Mở hộp thoại chọn file CSV, kiểm tra hợp lệ, chép vào data và huấn luyện."""
        duongDanNguon = filedialog.askopenfilename(
            title="Chọn file dữ liệu CSV",
            filetypes=[("Tệp CSV", "*.csv"), ("Tất cả tệp", "*.*")],
        )
        if not duongDanNguon:
            return

        try:
            duongDanDich = napFileCsvMoi(duongDanNguon, self.thuMucData)
            tenFileMoi = os.path.basename(duongDanDich)
            self.capNhatDanhSachCombobox(tenFileChon=tenFileMoi)
            self.napVaHuanLuyen(duongDanDich)
        except LoiDuLieu as loi:
            messagebox.showerror("Không thể nạp file CSV", str(loi))
        except OSError as loi:
            logging.exception("Lỗi hệ thống tập tin khi nạp CSV")
            messagebox.showerror("Lỗi tập tin", f"Không thể sao chép file vào thư mục data:\n{loi}")

    def xuLyDuDoan(self):
        """Quy đổi thông số nhập, chạy ganNhan và chỉ hiển thị kết quả dự đoán."""
        if self.cayQuyetDinh is None:
            return

        giaTriNhap = {tenCot: bien.get() for tenCot, bien in self.oNhapTheoCot.items()}
        try:
            mau = taoMauTuGiaoDien(giaTriNhap, self.thongTinCot)
        except LoiDuLieu as loi:
            messagebox.showwarning("Thiếu hoặc sai dữ liệu nhập", str(loi))
            return

        ketQua = ganNhan(self.cayQuyetDinh, mau)
        self.nhanKetLuan.configure(text=f"{self.tenNhan}: {ketQua}")

    def ghiHopVanBan(self, hopVanBan, noiDung):
        """Cập nhật nội dung cho ScrolledText ở chế độ chỉ đọc."""
        hopVanBan.configure(state=tk.NORMAL)
        hopVanBan.delete("1.0", tk.END)
        hopVanBan.insert(tk.END, noiDung)
        hopVanBan.configure(state=tk.DISABLED)