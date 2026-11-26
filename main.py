import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv, os
from database import Database
from exports import export_excel, export_pdf

BG="#eef4fb"; PANEL="#ffffff"; CARD="#ffffff"; CARD2="#e8f0ff"
BLUE="#2563eb"; CYAN="#0891b2"; TEXT="#172b4d"; MUTED="#64748b"
GREEN="#16a34a"; RED="#dc2626"; GOLD="#d97706"

class InventoryApp:
    def __init__(self, root):
        self.root=root
        self.root.title("SIP - Sistem Inventaris Sekolah")
        self.root.geometry("1280x780")
        self.root.minsize(1050,650)
        self.db=Database()
        self.user=None
        self.style=ttk.Style()
        try: self.style.theme_use("clam")
        except: pass
        self.configure_style()
        self.show_login()

    def configure_style(self):
        self.style.configure("Treeview", background="#ffffff", foreground=TEXT,
            fieldbackground="#ffffff", rowheight=31, borderwidth=0, font=("Segoe UI",9))
        self.style.configure("Treeview.Heading", background="#dbeafe", foreground="#17345f",
            font=("Segoe UI",9,"bold"), relief="flat")
        self.style.map("Treeview", background=[("selected", "#bfdbfe")])
        self.style.configure("TCombobox", fieldbackground="#ffffff", background="#e8f0ff",
            foreground=TEXT, arrowcolor=TEXT)

    def clear(self):
        for w in self.root.winfo_children(): w.destroy()

    def label(self,parent,text,size=10,color=TEXT,bold=False):
        return tk.Label(parent,text=text,bg=parent.cget("bg"),fg=color,
                        font=("Segoe UI",size,"bold" if bold else "normal"))

    def button(self,parent,text,cmd,color=BLUE):
        return tk.Button(parent,text=text,command=cmd,bg=color,fg="white",
            activebackground=color,activeforeground="white",relief="flat",
            cursor="hand2",font=("Segoe UI",9,"bold"),padx=13,pady=8)

    def entry(self,parent,show=None):
        e=tk.Entry(parent,bg="#ffffff",fg=TEXT,insertbackground=TEXT,
                   relief="flat",font=("Segoe UI",10),show=show)
        e.configure(highlightthickness=1,highlightbackground="#cbd5e1",
                    highlightcolor=BLUE)
        return e

    def show_login(self):
        self.clear(); self.root.configure(bg=BG)
        wrap=tk.Frame(self.root,bg=BG); wrap.pack(expand=True,fill="both")
        card=tk.Frame(wrap,bg=PANEL,padx=42,pady=38,highlightthickness=1,
                      highlightbackground="#d7e2f0")
        card.place(relx=.5,rely=.5,anchor="center",width=420,height=510)
        tk.Label(card,text="🏫",bg=PANEL,fg=CYAN,font=("Segoe UI",34)).pack(pady=(10,2))
        tk.Label(card,text="SIP SEKOLAH",bg=PANEL,fg=TEXT,font=("Segoe UI",21,"bold")).pack()
        tk.Label(card,text="Sistem Informasi Inventaris Barang",bg=PANEL,fg=MUTED,
                 font=("Segoe UI",9)).pack(pady=(4,28))
        self.label(card,"USERNAME",9,MUTED,True).pack(anchor="w")
        self.login_user=self.entry(card); self.login_user.pack(fill="x",ipady=10,pady=(7,18))
        self.label(card,"PASSWORD",9,MUTED,True).pack(anchor="w")
        self.login_pass=self.entry(card,"●"); self.login_pass.pack(fill="x",ipady=10,pady=(7,24))
        self.button(card,"MASUK KE APLIKASI  →",self.login,BLUE).pack(fill="x",ipady=3)
        tk.Label(card,text="Akun awal: admin  |  admin123",bg=PANEL,fg=MUTED,
                 font=("Segoe UI",8)).pack(pady=18)
        self.login_user.focus_set()
        self.root.bind("<Return>",lambda e:self.login())

    def login(self):
        u=self.login_user.get().strip(); p=self.login_pass.get()
        if self.db.check_login(u,p):
            self.user=u; self.root.unbind("<Return>"); self.show_main()
        else: messagebox.showerror("Login gagal","Username atau password salah.")

    def show_main(self):
        self.clear(); self.root.configure(bg=BG)
        shell=tk.Frame(self.root,bg=BG); shell.pack(fill="both",expand=True)
        side=tk.Frame(shell,bg="#1e40af",width=220); side.pack(side="left",fill="y"); side.pack_propagate(False)
        tk.Label(side,text="◈  SIP SEKOLAH",bg="#1e40af",fg=CYAN,
                 font=("Segoe UI",16,"bold")).pack(anchor="w",padx=20,pady=(25,4))
        tk.Label(side,text="INVENTARIS & ASET",bg="#1e40af",fg=MUTED,
                 font=("Segoe UI",8,"bold")).pack(anchor="w",padx=22,pady=(0,30))
        self.content=tk.Frame(shell,bg=BG); self.content.pack(side="left",fill="both",expand=True)
        nav=[("▦  Dashboard","dashboard"),("▤  Data Barang","barang"),
             ("▣  Kategori","kategori"),("⌂  Ruangan","ruangan"),
             ("⇄  Barang Masuk/Keluar","mutasi"),("▧  Laporan","laporan")]
        for title,key in nav:
            self.button(side,title,lambda k=key:self.navigate(k), "#3159ad").pack(fill="x",padx=13,pady=4)
        tk.Frame(side,bg="#1e40af").pack(fill="both",expand=True)
        tk.Label(side,text=f"Login: {self.user}",bg="#1e40af",fg=MUTED,
                 font=("Segoe UI",9)).pack(anchor="w",padx=20,pady=5)
        self.button(side,"Keluar",self.logout,RED).pack(fill="x",padx=13,pady=(5,20))
        self.navigate("dashboard")

    def logout(self):
        if messagebox.askyesno("Keluar","Yakin ingin keluar?"): self.show_login()

    def navigate(self,key):
        for w in self.content.winfo_children(): w.destroy()
        pages={"dashboard":self.page_dashboard,"barang":self.page_barang,
               "kategori":self.page_kategori,"ruangan":self.page_ruangan,
               "mutasi":self.page_mutasi,"laporan":self.page_laporan}
        pages[key]()

    def heading(self,title,sub):
        tk.Label(self.content,text=title,bg=BG,fg=TEXT,font=("Segoe UI",22,"bold")).pack(anchor="w",padx=28,pady=(24,2))
        tk.Label(self.content,text=sub,bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=29,pady=(0,18))

    def card(self,parent,title,value,color=BLUE):
        f=tk.Frame(parent,bg=CARD,padx=18,pady=16,highlightthickness=1,highlightbackground="#d7e2f0")
        tk.Label(f,text=title,bg=CARD,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(f,text=str(value),bg=CARD,fg=color,font=("Segoe UI",25,"bold")).pack(anchor="w",pady=(7,0))
        return f

    def page_dashboard(self):
        self.heading("Dashboard","Ringkasan kondisi dan pengelolaan aset sekolah")
        stats=self.db.stats()
        row=tk.Frame(self.content,bg=BG); row.pack(fill="x",padx=28)
        for title,val,col in [("TOTAL BARANG",stats["barang"],CYAN),("KATEGORI",stats["kategori"],BLUE),
                              ("RUANGAN",stats["ruangan"],GOLD),("BARANG RUSAK",stats["rusak"],RED)]:
            self.card(row,title,val,col).pack(side="left",fill="x",expand=True,padx=(0,12))
        panel=tk.Frame(self.content,bg=PANEL,padx=18,pady=16); panel.pack(fill="both",expand=True,padx=28,pady=22)
        tk.Label(panel,text="Barang terbaru",bg=PANEL,fg=TEXT,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(0,12))
        self.make_tree(panel,("kode","nama","kategori","ruangan","jumlah","kondisi"),self.db.get_items()[:8],
                       ("Kode","Nama Barang","Kategori","Ruangan","Jumlah","Kondisi"))

    def make_tree(self,parent,keys,rows,heads):
        frame=tk.Frame(parent,bg=parent.cget("bg")); frame.pack(fill="both",expand=True)
        tree=ttk.Treeview(frame,columns=keys,show="headings")
        for k,h in zip(keys,heads):
            tree.heading(k,text=h); tree.column(k,width=125,anchor="w")
        vs=ttk.Scrollbar(frame,orient="vertical",command=tree.yview); tree.configure(yscrollcommand=vs.set)
        tree.pack(side="left",fill="both",expand=True); vs.pack(side="right",fill="y")
        for r in rows: tree.insert("","end",values=r)
        return tree

    def page_barang(self):
        self.heading("Data Barang","Kelola aset sekolah, kondisi, kategori, dan lokasi penyimpanan")
        top=tk.Frame(self.content,bg=BG); top.pack(fill="x",padx=28,pady=(0,12))
        search=self.entry(top); search.pack(side="left",ipady=8,fill="x",expand=True,padx=(0,8))
        tree=self.make_tree(self.content,("kode","nama","kategori","ruangan","jumlah","kondisi","keterangan"),
            self.db.get_items(),("Kode","Nama Barang","Kategori","Ruangan","Jumlah","Kondisi","Keterangan"))
        def refresh():
            for i in tree.get_children(): tree.delete(i)
            for r in self.db.get_items(search.get()): tree.insert("","end",values=r)
        self.button(top,"Cari",refresh).pack(side="left",padx=3)
        self.button(top,"＋ Tambah",lambda:self.item_form(refresh)).pack(side="left",padx=3)
        def selected():
            s=tree.selection()
            if not s: messagebox.showinfo("Info","Pilih barang terlebih dahulu."); return None
            return tree.item(s[0],"values")
        def edit():
            r=selected()
            if r:self.item_form(refresh,r)
        def delete():
            r=selected()
            if r and messagebox.askyesno("Hapus",f"Hapus barang {r[1]}?"):
                self.db.delete_item(r[0]); refresh()
        self.button(top,"Edit",edit,"#64748b").pack(side="left",padx=3)
        self.button(top,"Hapus",delete,RED).pack(side="left",padx=3)
        refresh()

    def item_form(self,refresh,data=None):
        win=tk.Toplevel(self.root); win.title("Form Barang"); win.configure(bg=PANEL); win.geometry("440x570"); win.transient(self.root); win.grab_set()
        tk.Label(win,text="Form Data Barang",bg=PANEL,fg=TEXT,font=("Segoe UI",16,"bold")).pack(pady=18)
        fields=[("Kode Barang",data[0] if data else ""),("Nama Barang",data[1] if data else ""),
                ("Kategori",data[2] if data else ""),("Ruangan",data[3] if data else ""),
                ("Jumlah",data[4] if data else "1"),("Kondisi",data[5] if data else "Baik"),
                ("Keterangan",data[6] if data else "")]
        inputs={}
        for name,val in fields:
            tk.Label(win,text=name,bg=PANEL,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=30,pady=(5,2))
            if name=="Kondisi":
                x=ttk.Combobox(win,values=["Baik","Perlu Perbaikan","Rusak"],state="readonly")
                x.set(val or "Baik")
            elif name=="Kategori":
                x=ttk.Combobox(win,values=self.db.get_names("kategori")); x.set(val)
            elif name=="Ruangan":
                x=ttk.Combobox(win,values=self.db.get_names("ruangan")); x.set(val)
            else:
                x=self.entry(win); x.insert(0,str(val))
            x.pack(fill="x",padx=30,ipady=5); inputs[name]=x
        def save():
            try:
                vals={k:v.get().strip() for k,v in inputs.items()}
                if not vals["Kode Barang"] or not vals["Nama Barang"]: raise ValueError("Kode dan nama barang wajib diisi.")
                if not vals["Jumlah"].isdigit() or int(vals["Jumlah"])<0: raise ValueError("Jumlah harus berupa angka 0 atau lebih.")
                self.db.save_item(vals,data[0] if data else None)
                win.destroy(); refresh()
            except Exception as e: messagebox.showerror("Tidak dapat menyimpan",str(e),parent=win)
        self.button(win,"Simpan Data",save).pack(fill="x",padx=30,pady=18)

    def simple_master(self,kind,title):
        self.heading(title,f"Kelola daftar {title.lower()} yang digunakan pada data inventaris")
        top=tk.Frame(self.content,bg=BG); top.pack(fill="x",padx=28,pady=(0,12))
        ent=self.entry(top); ent.pack(side="left",fill="x",expand=True,ipady=8,padx=(0,8))
        tree=self.make_tree(self.content,("nama",),[(x,) for x in self.db.get_names(kind)],("Nama",))
        def refresh():
            for i in tree.get_children():tree.delete(i)
            for x in self.db.get_names(kind):tree.insert("","end",values=(x,))
        def add():
            v=ent.get().strip()
            if not v:return
            try:self.db.add_name(kind,v);ent.delete(0,"end");refresh()
            except Exception as e:messagebox.showerror("Gagal",str(e))
        def delete():
            s=tree.selection()
            if not s:return
            v=tree.item(s[0],"values")[0]
            if messagebox.askyesno("Hapus",f"Hapus {v}?"):
                try:self.db.delete_name(kind,v);refresh()
                except Exception as e:messagebox.showerror("Gagal",str(e))
        self.button(top,"Tambah",add).pack(side="left",padx=3); self.button(top,"Hapus",delete,RED).pack(side="left",padx=3)

    def page_kategori(self): self.simple_master("kategori","Kategori Barang")
    def page_ruangan(self): self.simple_master("ruangan","Data Ruangan")

    def page_mutasi(self):
        self.heading("Barang Masuk & Keluar","Catat perubahan jumlah stok barang")
        form=tk.Frame(self.content,bg=PANEL,padx=20,pady=18); form.pack(fill="x",padx=28,pady=(0,15))
        tk.Label(form,text="Kode barang",bg=PANEL,fg=MUTED).grid(row=0,column=0,sticky="w")
        code=ttk.Combobox(form,values=[r[0] for r in self.db.get_items()],width=22);code.grid(row=1,column=0,padx=(0,12),pady=7)
        tk.Label(form,text="Jenis transaksi",bg=PANEL,fg=MUTED).grid(row=0,column=1,sticky="w")
        typ=ttk.Combobox(form,values=["Masuk","Keluar"],state="readonly",width=18);typ.set("Masuk");typ.grid(row=1,column=1,padx=12)
        tk.Label(form,text="Jumlah",bg=PANEL,fg=MUTED).grid(row=0,column=2,sticky="w")
        qty=self.entry(form);qty.grid(row=1,column=2,ipady=6,padx=12)
        tk.Label(form,text="Catatan",bg=PANEL,fg=MUTED).grid(row=0,column=3,sticky="w")
        note=self.entry(form);note.grid(row=1,column=3,ipady=6,padx=12)
        def save():
            try:
                if not qty.get().isdigit() or int(qty.get())<1: raise ValueError("Jumlah harus lebih dari 0.")
                self.db.mutate(code.get(),typ.get(),int(qty.get()),note.get(),self.user)
                messagebox.showinfo("Berhasil","Transaksi berhasil disimpan.");qty.delete(0,"end");note.delete(0,"end");refresh()
            except Exception as e:messagebox.showerror("Gagal",str(e))
        self.button(form,"Simpan Transaksi",save).grid(row=1,column=4,padx=10)
        tree=self.make_tree(self.content,("tanggal","kode","jenis","jumlah","catatan","petugas"),
            self.db.get_mutations(),("Tanggal","Kode Barang","Jenis","Jumlah","Catatan","Petugas"))
        def refresh():
            for i in tree.get_children():tree.delete(i)
            for r in self.db.get_mutations():tree.insert("","end",values=r)
        refresh()

    def page_laporan(self):
        self.heading("Laporan Inventaris","Unduh laporan data barang dalam format Excel atau PDF")
        panel=tk.Frame(self.content,bg=PANEL,padx=25,pady=25);panel.pack(fill="x",padx=28)
        tk.Label(panel,text="Ekspor Data Inventaris",bg=PANEL,fg=TEXT,font=("Segoe UI",15,"bold")).pack(anchor="w")
        tk.Label(panel,text="Pilih format file. Laporan berisi kode, nama, kategori, ruangan, jumlah, kondisi, dan keterangan.",
                 bg=PANEL,fg=MUTED,wraplength=750,justify="left").pack(anchor="w",pady=10)
        self.button(panel,"⬇  Ekspor Excel (.xlsx)",self.export_xlsx,GREEN).pack(side="left",padx=(0,10),pady=10)
        self.button(panel,"⬇  Ekspor PDF",self.export_pdf,RED).pack(side="left",pady=10)
        self.button(panel,"Cetak / Simpan PDF",self.export_pdf,"#64748b").pack(side="left",padx=10,pady=10)
    def export_xlsx(self):
        p=filedialog.asksaveasfilename(defaultextension=".xlsx",filetypes=[("Excel Workbook","*.xlsx")],initialfile="laporan_inventaris.xlsx")
        if p:
            try:export_excel(p,self.db.get_items());messagebox.showinfo("Sukses","File Excel berhasil dibuat.")
            except Exception as e:messagebox.showerror("Ekspor gagal",str(e))
    def export_pdf(self):
        p=filedialog.asksaveasfilename(defaultextension=".pdf",filetypes=[("PDF","*.pdf")],initialfile="laporan_inventaris.pdf")
        if p:
            try:export_pdf(p,self.db.get_items());messagebox.showinfo("Sukses","File PDF berhasil dibuat.")
            except Exception as e:messagebox.showerror("Ekspor gagal",str(e))

if __name__=="__main__":
    root=tk.Tk()
    try: app=InventoryApp(root); root.mainloop()
    except Exception as e:
        messagebox.showerror("Kesalahan aplikasi",f"Aplikasi tidak dapat dijalankan:\n{e}")
