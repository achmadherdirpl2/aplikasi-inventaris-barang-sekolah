import sqlite3, os, hashlib, secrets
from datetime import datetime

DB_FILE=os.path.join(os.path.dirname(__file__),"inventaris.db")

def hashed(password, salt=None):
    salt=salt or secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),120000).hex()
    return salt+"$"+digest

class Database:
    """SQLite lokal agar langsung berjalan; skema MySQL tersedia di database_mysql.sql."""
    def __init__(self):
        self.conn=sqlite3.connect(DB_FILE)
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.row_factory=sqlite3.Row
        self.init_db()
    def run(self,sql,args=()):
        cur=self.conn.execute(sql,args);self.conn.commit();return cur
    def init_db(self):
        self.run("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT DEFAULT 'admin')""")
        self.run("""CREATE TABLE IF NOT EXISTS kategori(id INTEGER PRIMARY KEY, nama TEXT UNIQUE NOT NULL)""")
        self.run("""CREATE TABLE IF NOT EXISTS ruangan(id INTEGER PRIMARY KEY, nama TEXT UNIQUE NOT NULL)""")
        self.run("""CREATE TABLE IF NOT EXISTS barang(kode TEXT PRIMARY KEY,nama TEXT NOT NULL,kategori TEXT,ruangan TEXT,jumlah INTEGER NOT NULL DEFAULT 0,kondisi TEXT,keterangan TEXT)""")
        self.run("""CREATE TABLE IF NOT EXISTS mutasi(id INTEGER PRIMARY KEY AUTOINCREMENT,tanggal TEXT,kode TEXT,jenis TEXT,jumlah INTEGER,catatan TEXT,petugas TEXT)""")
        if not self.run("SELECT id FROM users WHERE username='admin'").fetchone():
            self.run("INSERT INTO users(username,password) VALUES(?,?)",("admin",hashed("admin123")))
        for table, vals in [("kategori",["Elektronik","Furniture","Alat Tulis","Peralatan Kelas"]),("ruangan",["Ruang Kelas","Laboratorium","Perpustakaan","Kantor"])]:
            for v in vals:
                try:self.run(f"INSERT INTO {table}(nama) VALUES(?)",(v,))
                except sqlite3.IntegrityError:pass
    def check_login(self,u,p):
        r=self.run("SELECT password FROM users WHERE username=?",(u,)).fetchone()
        if not r:return False
        try:
            salt,digest=r["password"].split("$",1)
            return secrets.compare_digest(hashlib.pbkdf2_hmac("sha256",p.encode(),salt.encode(),120000).hex(),digest)
        except: return False
    def stats(self):
        return {"barang":self.run("SELECT COALESCE(SUM(jumlah),0) n FROM barang").fetchone()["n"],
                "kategori":self.run("SELECT COUNT(*) n FROM kategori").fetchone()["n"],
                "ruangan":self.run("SELECT COUNT(*) n FROM ruangan").fetchone()["n"],
                "rusak":self.run("SELECT COUNT(*) n FROM barang WHERE kondisi='Rusak'").fetchone()["n"]}
    def get_items(self,q=""):
        rows=self.run("""SELECT kode,nama,COALESCE(kategori,''),COALESCE(ruangan,''),jumlah,COALESCE(kondisi,''),COALESCE(keterangan,'')
            FROM barang WHERE kode LIKE ? OR nama LIKE ? ORDER BY nama""",(f"%{q}%",f"%{q}%")).fetchall()
        return [tuple(x) for x in rows]
    def save_item(self,v,old=None):
        args=(v["Kode Barang"],v["Nama Barang"],v["Kategori"],v["Ruangan"],int(v["Jumlah"]),v["Kondisi"],v["Keterangan"])
        if old:
            self.run("UPDATE barang SET kode=?,nama=?,kategori=?,ruangan=?,jumlah=?,kondisi=?,keterangan=? WHERE kode=?",args+(old,))
        else:self.run("INSERT INTO barang VALUES(?,?,?,?,?,?,?)",args)
    def delete_item(self,k):self.run("DELETE FROM barang WHERE kode=?",(k,))
    def get_names(self,table):
        if table not in ("kategori","ruangan"):raise ValueError("Tabel tidak valid")
        return [r["nama"] for r in self.run(f"SELECT nama FROM {table} ORDER BY nama").fetchall()]
    def add_name(self,t,n):
        if t not in ("kategori","ruangan"):raise ValueError("Tabel tidak valid")
        self.run(f"INSERT INTO {t}(nama) VALUES(?)",(n,))
    def delete_name(self,t,n):
        if t not in ("kategori","ruangan"):raise ValueError("Tabel tidak valid")
        self.run(f"DELETE FROM {t} WHERE nama=?",(n,))
    def mutate(self,k,typ,qty,note,user):
        r=self.run("SELECT jumlah FROM barang WHERE kode=?",(k,)).fetchone()
        if not r:raise ValueError("Kode barang tidak ditemukan.")
        new=r["jumlah"]+qty if typ=="Masuk" else r["jumlah"]-qty
        if new<0:raise ValueError("Stok tidak mencukupi.")
        self.run("UPDATE barang SET jumlah=? WHERE kode=?",(new,k))
        self.run("INSERT INTO mutasi(tanggal,kode,jenis,jumlah,catatan,petugas) VALUES(?,?,?,?,?,?)",
                 (datetime.now().strftime("%Y-%m-%d %H:%M"),k,typ,qty,note,user))
    def get_mutations(self):
        return [tuple(r) for r in self.run("SELECT tanggal,kode,jenis,jumlah,catatan,petugas FROM mutasi ORDER BY id DESC").fetchall()]
