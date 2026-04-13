import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

# --- BAGIAN 1: LOGIKA DATABASE (Sama seperti sebelumnya) ---
FILE_JSON = 'buku.json'

DATA_AWAL = [
    {"id": "B001", "judul": "Clean Code", "penulis": "Robert C. Martin", "tahun": 2008, "kategori": "Teknologi", "stok": 5},
    {"id": "B002", "judul": "Laskar Pelangi", "penulis": "Andrea Hirata", "tahun": 2005, "kategori": "Fiksi", "stok": 8},
    {"id": "B003", "judul": "Introduction to Algorithms", "penulis": "Thomas H. Cormen", "tahun": 2009, "kategori": "Teknologi", "stok": 3},
    {"id": "B004", "judul": "Sapiens", "penulis": "Yuval Noah Harari", "tahun": 2011, "kategori": "Sejarah", "stok": 4},
    {"id": "B005", "judul": "Filosofi Teras", "penulis": "Henry Manampiring", "tahun": 2018, "kategori": "Pengembangan Diri", "stok": 10},
]

def muat_data():
    if not os.path.exists(FILE_JSON):
        simpan_data(DATA_AWAL)
        return DATA_AWAL
    try:
        with open(FILE_JSON, 'r') as file:
            return json.load(file)
    except:
        return []

def simpan_data(data):
    with open(FILE_JSON, 'w') as file:
        json.dump(data, file, indent=4)

# --- BAGIAN 2: TAMPILAN GUI ---

class AplikasiPerpus:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Manajemen Perpustakaan")
        self.root.geometry("900x600")
        
        # Load Data
        self.data_buku = muat_data()

        # Frame Utama
        main_frame = tk.Frame(root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Bagian Atas: Form Input ---
        input_frame = tk.LabelFrame(main_frame, text="Tambah / Edit Buku", padx=10, pady=10)
        input_frame.pack(fill=tk.X, mb=10)

        # Grid Layout untuk Input
        tk.Label(input_frame, text="ID Buku:").grid(row=0, column=0, sticky="w")
        self.entry_id = tk.Entry(input_frame, width=15)
        self.entry_id.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Judul:").grid(row=0, column=2, sticky="w")
        self.entry_judul = tk.Entry(input_frame, width=30)
        self.entry_judul.grid(row=0, column=3, padx=5, pady=2)

        tk.Label(input_frame, text="Penulis:").grid(row=0, column=4, sticky="w")
        self.entry_penulis = tk.Entry(input_frame, width=20)
        self.entry_penulis.grid(row=0, column=5, padx=5, pady=2)

        tk.Label(input_frame, text="Tahun:").grid(row=1, column=0, sticky="w")
        self.entry_tahun = tk.Entry(input_frame, width=15)
        self.entry_tahun.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Kategori:").grid(row=1, column=2, sticky="w")
        self.entry_kategori = tk.Entry(input_frame, width=30)
        self.entry_kategori.grid(row=1, column=3, padx=5, pady=2)

        tk.Label(input_frame, text="Stok:").grid(row=1, column=4, sticky="w")
        self.entry_stok = tk.Entry(input_frame, width=10)
        self.entry_stok.grid(row=1, column=5, padx=5, pady=2, sticky="w")

        # Tombol Tambah
        btn_tambah = tk.Button(input_frame, text="Simpan Buku Baru", bg="#4CAF50", fg="white", command=self.tambah_buku)
        btn_tambah.grid(row=2, column=0, columnspan=2, pady=10, sticky="we")

        # --- Bagian Tengah: Pencarian & Tombol Aksi ---
        action_frame = tk.Frame(main_frame)
        action_frame.pack(fill=tk.X, mb=10)

        tk.Label(action_frame, text="Cari Judul:").pack(side=tk.LEFT)
        self.entry_cari = tk.Entry(action_frame, width=25)
        self.entry_cari.pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Cari", command=self.cari_buku).pack(side=tk.LEFT)
        tk.Button(action_frame, text="Reset", command=self.refresh_tabel).pack(side=tk.LEFT, padx=5)

        tk.Button(action_frame, text="PINJAM BUKU DIPILIH", bg="#FF9800", fg="white", command=self.pinjam_buku).pack(side=tk.RIGHT)

        # --- Bagian Bawah: Tabel Data (Treeview) ---
        tree_frame = tk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("ID", "Judul", "Penulis", "Tahun", "Kategori", "Stok")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Setting Kolom
        self.tree.heading("ID", text="ID")
        self.tree.column("ID", width=50, anchor="center")
        self.tree.heading("Judul", text="Judul Buku")
        self.tree.column("Judul", width=250)
        self.tree.heading("Penulis", text="Penulis")
        self.tree.column("Penulis", width=150)
        self.tree.heading("Tahun", text="Tahun")
        self.tree.column("Tahun", width=60, anchor="center")
        self.tree.heading("Kategori", text="Kategori")
        self.tree.column("Kategori", width=100)
        self.tree.heading("Stok", text="Stok")
        self.tree.column("Stok", width=50, anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Isi Tabel Pertama Kali
        self.refresh_tabel()

    def refresh_tabel(self, data=None):
        # Hapus data lama di tabel
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Gunakan data default jika tidak ada filter
        if data is None:
            data = self.data_buku

        # Masukkan data ke tabel
        for buku in data:
            self.tree.insert("", tk.END, values=(buku['id'], buku['judul'], buku['penulis'], buku['tahun'], buku['kategori'], buku['stok']))

    def tambah_buku(self):
        id_buku = self.entry_id.get()
        judul = self.entry_judul.get()
        penulis = self.entry_penulis.get()
        tahun = self.entry_tahun.get()
        kategori = self.entry_kategori.get()
        stok = self.entry_stok.get()

        if not id_buku or not judul or not stok:
            messagebox.showerror("Error", "ID, Judul, dan Stok wajib diisi!")
            return

        if any(b['id'] == id_buku for b in self.data_buku):
            messagebox.showerror("Error", "ID Buku sudah ada!")
            return

        try:
            buku_baru = {
                "id": id_buku,
                "judul": judul,
                "penulis": penulis,
                "tahun": int(tahun) if tahun.isdigit() else 0,
                "kategori": kategori,
                "stok": int(stok)
            }
            self.data_buku.append(buku_baru)
            simpan_data(self.data_buku)
            self.refresh_tabel()
            self.bersihkan_form()
            messagebox.showinfo("Sukses", "Buku berhasil ditambahkan!")
        except ValueError:
            messagebox.showerror("Error", "Stok/Tahun harus angka!")

    def cari_buku(self):
        keyword = self.entry_cari.get().lower()
        hasil = [b for b in self.data_buku if keyword in b['judul'].lower() or keyword in b['kategori'].lower()]
        self.refresh_tabel(hasil)

    def pinjam_buku(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Peringatan", "Pilih buku di tabel dulu!")
            return

        item_values = self.tree.item(selected_item)['values']
        id_buku = str(item_values[0]) # Ambil ID

        for buku in self.data_buku:
            if buku['id'] == id_buku:
                if buku['stok'] > 0:
                    buku['stok'] -= 1
                    simpan_data(self.data_buku)
                    self.refresh_tabel()
                    messagebox.showinfo("Berhasil", f"Berhasil meminjam: {buku['judul']}\nSisa stok: {buku['stok']}")
                else:
                    messagebox.showerror("Gagal", "Stok buku habis!")
                return

    def bersihkan_form(self):
        self.entry_id.delete(0, tk.END)
        self.entry_judul.delete(0, tk.END)
        self.entry_penulis.delete(0, tk.END)
        self.entry_tahun.delete(0, tk.END)
        self.entry_kategori.delete(0, tk.END)
        self.entry_stok.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiPerpus(root)
    root.mainloop()