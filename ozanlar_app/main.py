# -*- coding: utf-8 -*-
"""Ozanlar Odası – Kültür Arşivi 1.0"""
import os, sys, json, csv, sqlite3, shutil, calendar, hashlib
from pathlib import Path
from datetime import date, datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog

APP_NAME = "Ozanlar Odası – Kültür Arşivi"
APP_VERSION = "1.0"
BURGUNDY = "#760018"
BURGUNDY_DARK = "#4D0010"
BURGUNDY_LIGHT = "#A52A3A"
BG = "#F4F6FA"
TEXT = "#172033"
MUTED = "#68758A"
WHITE = "#FFFFFF"

def resource_path(relative):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative

def data_dir():
    p = Path(os.getenv("APPDATA", Path.home())) / "OzanlarOdasi"
    p.mkdir(parents=True, exist_ok=True)
    return p

DATA = data_dir()
DB_PATH = DATA / "ozanlar.db"
SETTINGS_PATH = DATA / "ayarlar.json"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS people(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        birth TEXT, death TEXT, birthplace TEXT, bio TEXT, works TEXT,
        notes TEXT, photo TEXT, source TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS links(
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, url TEXT NOT NULL)""")
    con.commit()
    return con

def load_settings():
    defaults = {
        "notify_days":[7,3,1,0], "notified":[], "about_title":"Ozanlar Odası Hakkında",
        "about_text":"Ozanlar Odası; Anadolu'nun sözlü kültürünü, ozanlarını, eserlerini ve belleğini yaşatmak amacıyla oluşturulmuş bağımsız bir kültür arşividir.",
        "banner_path":"", "admin_password_hash":"", "autostart_reminder":True
    }
    try:
        if SETTINGS_PATH.exists():
            defaults.update(json.loads(SETTINGS_PATH.read_text(encoding="utf-8")))
    except Exception:
        pass
    return defaults

def save_settings(settings):
    SETTINGS_PATH.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")

def parse_date(value):
    value = (value or "").strip()
    if not value: return None
    for fmt in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try: return datetime.strptime(value, fmt).date()
        except ValueError: pass
    raise ValueError("Tarih GG.AA.YYYY biçiminde olmalıdır. Örnek: 15.06.1935")

def next_anniversary(raw):
    d = parse_date(raw)
    if not d: return None
    today = date.today()
    try: candidate = date(today.year, d.month, d.day)
    except ValueError: candidate = date(today.year, 2, 28)
    if candidate < today:
        try: candidate = date(today.year+1, d.month, d.day)
        except ValueError: candidate = date(today.year+1, 2, 28)
    return candidate

def get_events(limit=365):
    today = date.today()
    with connect() as con: people = con.execute("SELECT * FROM people").fetchall()
    events = []
    for p in people:
        for col, label in (("birth","Doğum yıl dönümü"),("death","Ölüm yıl dönümü")):
            try: nxt = next_anniversary(p[col])
            except ValueError: nxt = None
            if nxt and (nxt-today).days <= limit:
                events.append({"date":nxt,"name":p["name"],"type":label,"id":p["id"],
                               "days":(nxt-today).days,"year":parse_date(p[col]).year})
    return sorted(events, key=lambda e:e["date"])

class App:
    def __init__(self, root):
        self.root=root
        self.root.title(f"{APP_NAME}  |  Sürüm {APP_VERSION}")
        self.root.geometry("1320x820"); self.root.minsize(1080,700)
        self.root.configure(bg=BG)
        self.settings=load_settings()
        self.current_page="Ana Sayfa"
        self._banner_img=None
        self.style()
        self.shell()
        self.show_dashboard()
        self.root.after(1800,self.check_notifications)
        self.root.protocol("WM_DELETE_WINDOW",self.close)

    def style(self):
        s=ttk.Style()
        try: s.theme_use("clam")
        except Exception: pass
        s.configure("Treeview",background=WHITE,fieldbackground=WHITE,foreground=TEXT,
                    rowheight=31,font=("Segoe UI",10),borderwidth=0)
        s.configure("Treeview.Heading",background="#E9EDF4",foreground="#344054",
                    font=("Segoe UI",9,"bold"),relief="flat")
        s.map("Treeview",background=[("selected","#F5DDE2")],foreground=[("selected",BURGUNDY_DARK)])
        s.configure("TCombobox",padding=6)

    def shell(self):
        top=tk.Frame(self.root,bg="#14243A",height=34); top.pack(fill="x"); top.pack_propagate(False)
        tk.Label(top,text="◉  Ozanlar Odası – Kültür Arşivi",bg="#14243A",fg="white",
                 font=("Segoe UI",10,"bold")).pack(side="left",padx=12,pady=5)
        body=tk.Frame(self.root,bg=BG); body.pack(fill="both",expand=True)
        self.sidebar=tk.Frame(body,bg=BURGUNDY_DARK,width=250); self.sidebar.pack(side="left",fill="y"); self.sidebar.pack_propagate(False)
        brand=tk.Frame(self.sidebar,bg=BURGUNDY_DARK,height=160); brand.pack(fill="x"); brand.pack_propagate(False)
        tk.Label(brand,text="Ozanlar Odası",bg=BURGUNDY_DARK,fg="white",
                 font=("Segoe UI",23,"italic")).pack(pady=(36,3))
        tk.Frame(brand,bg="#D33B4B",height=2,width=150).pack()
        tk.Label(brand,text="Kültür Arşivi",bg=BURGUNDY_DARK,fg="#F3DDE1",
                 font=("Segoe UI",11)).pack(pady=8)
        self.nav=tk.Frame(self.sidebar,bg=BURGUNDY_DARK); self.nav.pack(fill="x",pady=10)
        items=[
            ("⌂","Ana Sayfa",self.show_dashboard),("♫","Ozan Arşivi",self.show_people),
            ("＋","Ozan Ekle",lambda:self.person_form()),("▦","Anma Takvimi",self.show_calendar),
            ("♧","Doğum Yıl Dönümleri",lambda:self.show_event_type("Doğum yıl dönümü")),
            ("♜","Ölüm Yıl Dönümleri",lambda:self.show_event_type("Ölüm yıl dönümü")),
            ("♧","Yaklaşan Anmalar",self.show_upcoming),("✎","Paylaşım Hazırlama",self.show_share),
            ("⚙","Yönetim Paneli",self.show_admin),("▤","Veri Yedekleme",self.show_backup),
            ("⇩","Dışa Aktar (Excel)",self.export_csv),("ⓘ","Hakkımızda",self.show_about)]
        for icon,label,cmd in items:
            b=tk.Button(self.nav,text=f"{icon}   {label}",command=cmd,anchor="w",relief="flat",
                        bg=BURGUNDY_DARK,fg="white",activebackground=BURGUNDY_LIGHT,
                        activeforeground="white",font=("Segoe UI",10),padx=18,pady=10,cursor="hand2")
            b.pack(fill="x",padx=12,pady=2)
        tk.Label(self.sidebar,text="Sürüm 1.0",bg=BURGUNDY_DARK,fg="#D8AEB6",
                 font=("Segoe UI",8)).pack(side="bottom",anchor="w",padx=20,pady=16)
        self.main=tk.Frame(body,bg=BG); self.main.pack(side="left",fill="both",expand=True)
        self.header=tk.Frame(self.main,bg=WHITE,height=150); self.header.pack(fill="x"); self.header.pack_propagate(False)
        self.banner_label=tk.Label(self.header,bg="#F5EDE2")
        self.banner_label.place(x=0,y=0,relwidth=1,relheight=1)
        self.search_var=tk.StringVar()
        search=tk.Entry(self.header,textvariable=self.search_var,font=("Segoe UI",10),relief="solid",bd=1)
        search.insert(0,"Ozan, eser veya yer ara...")
        search.place(relx=.73,rely=.32,relwidth=.24,height=38)
        search.bind("<Return>",lambda e:self.show_people(self.search_var.get()))
        self.content=tk.Frame(self.main,bg=BG); self.content.pack(fill="both",expand=True,padx=22,pady=20)
        self.load_banner()

    def load_banner(self):
        path=self.settings.get("banner_path") or str(resource_path("assets/banner.webp"))
        try:
            from PIL import Image, ImageTk
            im=Image.open(path).convert("RGB")
            w=max(self.header.winfo_width(),900); h=150
            ratio=max(w/im.width,h/im.height)
            im=im.resize((int(im.width*ratio),int(im.height*ratio)))
            left=max(0,(im.width-w)//2); top=max(0,(im.height-h)//2)
            im=im.crop((left,top,left+w,top+h))
            self._banner_img=ImageTk.PhotoImage(im)
            self.banner_label.configure(image=self._banner_img)
        except Exception:
            self.banner_label.configure(bg="#F4EBDD")

    def clear(self):
        for w in self.content.winfo_children(): w.destroy()

    def title(self,t,sub=""):
        tk.Label(self.content,text=t,bg=BG,fg=TEXT,font=("Segoe UI",21,"bold")).pack(anchor="w")
        if sub: tk.Label(self.content,text=sub,bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",pady=(3,16))
        else: tk.Frame(self.content,bg=BG,height=15).pack()

    def card(self,parent,label,value,accent):
        f=tk.Frame(parent,bg=WHITE,highlightbackground="#E1E6EF",highlightthickness=1)
        tk.Frame(f,bg=accent,width=5).pack(side="left",fill="y")
        inner=tk.Frame(f,bg=WHITE); inner.pack(side="left",padx=15,pady=12)
        tk.Label(inner,text=label,bg=WHITE,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w")
        tk.Label(inner,text=str(value),bg=WHITE,fg=TEXT,font=("Segoe UI",21,"bold")).pack(anchor="w")
        return f

    def show_dashboard(self):
        self.clear(); self.title("Ana Sayfa","Ozanlar Odası kültür arşivinin genel görünümü")
        with connect() as con: count=con.execute("SELECT COUNT(*) FROM people").fetchone()[0]
        events=get_events(365); today=[e for e in events if e["days"]==0]; upcoming=[e for e in events if 0<e["days"]<=7]
        cards=tk.Frame(self.content,bg=BG); cards.pack(fill="x",pady=(0,18))
        for l,v,c in [("Arşivdeki kişi",count,"#3B82D0"),("Bugünkü anmalar",len(today),"#D59A35"),
                      ("7 gün içindeki anmalar",len(upcoming),"#249B7A")]:
            self.card(cards,l,v,c).pack(side="left",fill="x",expand=True,padx=(0,10))
        tk.Label(self.content,text="Bugünün Anmaları",bg=BG,fg=TEXT,font=("Segoe UI",14,"bold")).pack(anchor="w",pady=(0,8))
        if today:
            for e in today: self.event_card(e)
        else:
            tk.Label(self.content,text="Bugün için kayıtlı bir yıl dönümü bulunmuyor.",bg=WHITE,fg=MUTED,
                     padx=16,pady=18).pack(fill="x")
        tk.Label(self.content,text="Yaklaşan Anmalar",bg=BG,fg=TEXT,font=("Segoe UI",14,"bold")).pack(anchor="w",pady=(18,8))
        for e in upcoming[:8]: self.event_row(e)
        if not upcoming: tk.Label(self.content,text="Önümüzdeki 7 gün için anma kaydı yok.",bg=WHITE,fg=MUTED,padx=16,pady=14).pack(fill="x")

    def event_card(self,e):
        f=tk.Frame(self.content,bg=WHITE,highlightbackground="#E1E6EF",highlightthickness=1); f.pack(fill="x",pady=4)
        tk.Label(f,text=e["name"],bg=WHITE,fg=TEXT,font=("Segoe UI",13,"bold")).pack(anchor="w",padx=15,pady=(12,2))
        tk.Label(f,text=f'{e["type"]}  •  {e["date"].strftime("%d.%m.%Y")}  •  {e["year"]} yılı',bg=WHITE,fg=MUTED).pack(anchor="w",padx=15,pady=(0,12))

    def event_row(self,e):
        f=tk.Frame(self.content,bg=WHITE,highlightbackground="#E8ECF2",highlightthickness=1); f.pack(fill="x",pady=2)
        tk.Label(f,text=e["date"].strftime("%d.%m"),bg=WHITE,fg=BURGUNDY,font=("Segoe UI",10,"bold"),width=8).pack(side="left",padx=8,pady=9)
        tk.Label(f,text=e["name"],bg=WHITE,fg=TEXT,font=("Segoe UI",10,"bold"),width=26,anchor="w").pack(side="left")
        tk.Label(f,text=e["type"],bg=WHITE,fg=MUTED,anchor="w").pack(side="left",fill="x",expand=True)
        tk.Label(f,text="Bugün" if e["days"]==0 else f'{e["days"]} gün sonra',bg="#E5EEFF",fg="#28568E",
                 padx=12,pady=5).pack(side="right",padx=12,pady=5)

    def show_upcoming(self):
        self.clear(); self.title("Yaklaşan Anmalar","Önümüzdeki 365 gün içindeki doğum ve ölüm yıl dönümleri")
        for e in get_events(365): self.event_row(e)

    def show_event_type(self,typ):
        self.clear(); self.title(typ+"leri" if typ.startswith("Doğum") else typ+"leri","Tarih sırasına göre arşiv kayıtları")
        for e in get_events(365):
            if e["type"]==typ: self.event_row(e)

    def show_people(self,query=""):
        self.clear(); self.title("Ozan Arşivi","Kişi kayıtlarını ekleyin, arayın ve düzenleyin")
        bar=tk.Frame(self.content,bg=BG); bar.pack(fill="x",pady=(0,10))
        q=tk.StringVar(value=query)
        ent=tk.Entry(bar,textvariable=q,font=("Segoe UI",10),relief="solid",bd=1); ent.pack(side="left",fill="x",expand=True,ipady=7)
        tk.Button(bar,text="+ Yeni Kayıt",command=self.person_form,bg=BURGUNDY,fg="white",relief="flat",padx=16,pady=9).pack(side="left",padx=8)
        tree=ttk.Treeview(self.content,columns=("name","birth","death","place"),show="headings")
        for col,head,width in [("name","Adı Soyadı",270),("birth","Doğum Tarihi",140),("death","Ölüm Tarihi",140),("place","Doğum Yeri",230)]:
            tree.heading(col,text=head); tree.column(col,width=width,anchor="w")
        tree.pack(fill="both",expand=True)
        def populate(*_):
            tree.delete(*tree.get_children())
            with connect() as con: rows=con.execute("SELECT * FROM people WHERE name LIKE ? ORDER BY name",(f"%{q.get()}%",)).fetchall()
            for r in rows: tree.insert("","end",iid=str(r["id"]),values=(r["name"],r["birth"] or "—",r["death"] or "—",r["birthplace"] or "—"))
        def edit(_=None):
            sel=tree.selection()
            if sel: self.person_form(int(sel[0]))
        tree.bind("<Double-1>",edit); q.trace_add("write",populate); populate()

    def person_form(self,pid=None):
        data={}
        if pid:
            with connect() as con:
                r=con.execute("SELECT * FROM people WHERE id=?",(pid,)).fetchone()
                if r: data=dict(r)
        win=tk.Toplevel(self.root); win.title("Arşiv Kaydı"); win.geometry("700x760"); win.configure(bg=BG); win.transient(self.root); win.grab_set()
        tk.Label(win,text="Kişi Bilgileri",bg=BG,fg=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=22,pady=(18,4))
        tk.Label(win,text="Tarihleri GG.AA.YYYY biçiminde girin. Bilmediğiniz alanları boş bırakabilirsiniz.",bg=BG,fg=MUTED).pack(anchor="w",padx=22,pady=(0,10))
        frm=tk.Frame(win,bg=BG); frm.pack(fill="both",expand=True,padx=22)
        fields=[("Adı ve soyadı","name"),("Doğum tarihi","birth"),("Ölüm tarihi","death"),("Doğum yeri","birthplace"),("Fotoğraf dosyası","photo"),("Bilgi kaynağı / bağlantı","source")]
        entries={}
        for label,key in fields:
            tk.Label(frm,text=label,bg=BG,fg=TEXT,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(5,2))
            row=tk.Frame(frm,bg=BG); row.pack(fill="x")
            e=tk.Entry(row,font=("Segoe UI",10),relief="solid",bd=1); e.pack(side="left",fill="x",expand=True,ipady=5); e.insert(0,data.get(key) or "")
            entries[key]=e
            if key=="photo":
                tk.Button(row,text="Gözat",command=lambda x=e:self.pick_image(x),relief="flat",bg="#E7EAF0").pack(side="left",padx=5)
        boxes={}
        for label,key in [("Kısa yaşam öyküsü","bio"),("Eserleri","works"),("Arşiv notları","notes")]:
            tk.Label(frm,text=label,bg=BG,fg=TEXT,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(6,2))
            t=tk.Text(frm,height=3,font=("Segoe UI",9),wrap="word"); t.pack(fill="x"); t.insert("1.0",data.get(key) or ""); boxes[key]=t
        buttons=tk.Frame(win,bg=BG); buttons.pack(fill="x",padx=22,pady=14)
        def save():
            vals={k:v.get().strip() for k,v in entries.items()}
            if not vals["name"]: messagebox.showwarning("Eksik bilgi","Ad ve soyad girilmelidir.",parent=win); return
            try:
                for k in ("birth","death"):
                    if vals[k]: parse_date(vals[k])
            except ValueError as ex: messagebox.showerror("Tarih biçimi",str(ex),parent=win); return
            vals.update({k:v.get("1.0","end").strip() for k,v in boxes.items()})
            cols=["name","birth","death","birthplace","bio","works","notes","photo","source"]
            with connect() as con:
                if pid: con.execute("UPDATE people SET "+",".join(f"{c}=?" for c in cols)+" WHERE id=?", [vals[c] for c in cols]+[pid])
                else: con.execute("INSERT INTO people("+",".join(cols)+") VALUES("+",".join("?" for _ in cols)+")",[vals[c] for c in cols])
            win.destroy(); self.show_people()
        tk.Button(buttons,text="Kaydet",command=save,bg=BURGUNDY,fg="white",relief="flat",padx=22,pady=9).pack(side="right")
        if pid:
            def delete():
                if messagebox.askyesno("Kaydı Sil","Bu arşiv kaydını silmek istiyor musunuz?",parent=win):
                    with connect() as con: con.execute("DELETE FROM people WHERE id=?",(pid,))
                    win.destroy(); self.show_people()
            tk.Button(buttons,text="Kaydı Sil",command=delete,bg="#FBE5E8",fg=BURGUNDY,relief="flat",padx=15,pady=9).pack(side="left")

    def pick_image(self,entry):
        p=filedialog.askopenfilename(title="Fotoğraf seç",filetypes=[("Görsel dosyaları","*.png *.jpg *.jpeg *.webp"),("Tüm dosyalar","*.*")])
        if p: entry.delete(0,"end"); entry.insert(0,p)

    def show_calendar(self):
        self.clear(); self.title("Anma Takvimi","Önümüzdeki bir yılın doğum ve ölüm yıl dönümleri")
        tree=ttk.Treeview(self.content,columns=("date","name","type","remaining"),show="headings")
        for c,h,w in [("date","Yaklaşan Tarih",140),("name","Ozan / Sanatçı",280),("type","Yıl Dönümü",220),("remaining","Kalan Süre",130)]:
            tree.heading(c,text=h); tree.column(c,width=w,anchor="w")
        tree.pack(fill="both",expand=True)
        for e in get_events(365): tree.insert("","end",values=(e["date"].strftime("%d.%m.%Y"),e["name"],e["type"],"Bugün" if not e["days"] else f'{e["days"]} gün'))
        if not tree.get_children(): tree.insert("","end",values=("-","Henüz kayıt bulunmuyor","-","-"))

    def show_admin(self):
        saved_hash=self.settings.get("admin_password_hash","")
        if saved_hash:
            entered=simpledialog.askstring("Yönetici Girişi","Yönetim paneli şifresini girin:",show="*",parent=self.root)
            if entered is None or hashlib.sha256(entered.encode("utf-8")).hexdigest()!=saved_hash:
                messagebox.showerror("Erişim engellendi","Yönetici şifresi doğru değil.")
                return
        self.clear(); self.title("Yönetim Paneli","Program içeriğini ve sosyal medya bağlantılarını buradan düzenleyin")
        tabs=ttk.Notebook(self.content); tabs.pack(fill="both",expand=True)
        about=tk.Frame(tabs,bg=WHITE); links=tk.Frame(tabs,bg=WHITE); visuals=tk.Frame(tabs,bg=WHITE); security=tk.Frame(tabs,bg=WHITE)
        tabs.add(about,text="Hakkımızda"); tabs.add(links,text="Bağlantılar"); tabs.add(visuals,text="Görseller"); tabs.add(security,text="Yönetici Güvenliği")
        tk.Label(about,text="Başlık",bg=WHITE,fg=TEXT).pack(anchor="w",padx=16,pady=(16,4))
        titlev=tk.StringVar(value=self.settings.get("about_title","Ozanlar Odası Hakkında"))
        tk.Entry(about,textvariable=titlev,font=("Segoe UI",10)).pack(fill="x",padx=16)
        tk.Label(about,text="Açıklama / Hakkımızda metni",bg=WHITE,fg=TEXT).pack(anchor="w",padx=16,pady=(12,4))
        body=tk.Text(about,height=12,wrap="word",font=("Segoe UI",10)); body.pack(fill="both",expand=True,padx=16); body.insert("1.0",self.settings.get("about_text",""))
        def save_about():
            self.settings["about_title"]=titlev.get().strip() or "Ozanlar Odası Hakkında"
            self.settings["about_text"]=body.get("1.0","end").strip(); save_settings(self.settings)
            messagebox.showinfo("Kaydedildi","Hakkımızda bilgileri kaydedildi.")
        tk.Button(about,text="Hakkımızda Bilgilerini Kaydet",command=save_about,bg=BURGUNDY,fg="white",relief="flat",padx=14,pady=8).pack(anchor="e",padx=16,pady=12)
        tk.Label(links,text="Sosyal medya ve internet sitesi bağlantıları",bg=WHITE,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=12)
        lt=ttk.Treeview(links,columns=("title","url"),show="headings",height=8)
        lt.heading("title",text="Bağlantı Adı"); lt.heading("url",text="Adres"); lt.column("title",width=180); lt.column("url",width=600); lt.pack(fill="both",expand=True,padx=16)
        def refresh_links():
            lt.delete(*lt.get_children())
            with connect() as con:
                for r in con.execute("SELECT * FROM links ORDER BY title"): lt.insert("","end",iid=str(r["id"]),values=(r["title"],r["url"]))
        def add_link():
            t=simpledialog.askstring("Bağlantı Ekle","Bağlantı adı (ör. Instagram):",parent=self.root)
            if not t:return
            u=simpledialog.askstring("Bağlantı Adresi","Tam internet adresini girin (https:// ile):",parent=self.root)
            if not u:return
            if not u.startswith(("https://","http://")): messagebox.showerror("Adres hatası","Bağlantı http:// veya https:// ile başlamalı."); return
            with connect() as con: con.execute("INSERT INTO links(title,url) VALUES(?,?)",(t.strip(),u.strip()))
            refresh_links()
        def remove_link():
            sel=lt.selection()
            if sel and messagebox.askyesno("Bağlantıyı Sil","Seçili bağlantı silinsin mi?"):
                with connect() as con: con.execute("DELETE FROM links WHERE id=?",(int(sel[0]),))
                refresh_links()
        btn=tk.Frame(links,bg=WHITE); btn.pack(anchor="e",padx=16,pady=12)
        tk.Button(btn,text="Bağlantı Ekle",command=add_link,bg=BURGUNDY,fg="white",relief="flat",padx=12,pady=7).pack(side="left",padx=4)
        tk.Button(btn,text="Seçili Bağlantıyı Sil",command=remove_link,bg="#FBE5E8",fg=BURGUNDY,relief="flat",padx=12,pady=7).pack(side="left",padx=4)
        refresh_links()
        tk.Label(visuals,text="Üst banner görseli",bg=WHITE,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=14)
        tk.Label(visuals,text="İlk açılışta gönderdiğiniz Eda Tanseş çizimi kullanılır. İsterseniz başka bir görsel seçebilirsiniz.",bg=WHITE,fg=MUTED,wraplength=750).pack(anchor="w",padx=16)
        def choose_banner():
            p=filedialog.askopenfilename(title="Banner görseli seç",filetypes=[("Görseller","*.png *.jpg *.jpeg *.webp")])
            if p: self.settings["banner_path"]=p; save_settings(self.settings); self.load_banner(); messagebox.showinfo("Banner","Banner yolu kaydedildi. Yeni görsel hemen uygulandıysa görünür.")
        tk.Button(visuals,text="Banner Görselini Değiştir",command=choose_banner,bg=BURGUNDY,fg="white",relief="flat",padx=14,pady=9).pack(anchor="w",padx=16,pady=18)
        tk.Label(security,text="Yönetici şifresi (isteğe bağlı)",bg=WHITE,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=14)
        tk.Label(security,text="Şifre belirlenirse Yönetim Paneli her açıldığında sorulur. Boş bırakırsanız şifre kullanılmaz.",bg=WHITE,fg=MUTED,wraplength=760).pack(anchor="w",padx=16)
        def set_password():
            pw=simpledialog.askstring("Yönetici Şifresi","Yeni şifreyi girin (boş bırakırsanız şifre kaldırılır):",show="*",parent=self.root)
            if pw is None:return
            self.settings["admin_password_hash"]=hashlib.sha256(pw.encode("utf-8")).hexdigest() if pw else ""
            save_settings(self.settings); messagebox.showinfo("Güvenlik","Yönetici şifresi ayarı kaydedildi.")
        tk.Button(security,text="Yönetici Şifresini Değiştir",command=set_password,bg=BURGUNDY,fg="white",relief="flat",padx=14,pady=9).pack(anchor="w",padx=16,pady=18)

    def show_about(self):
        self.clear(); self.title(self.settings.get("about_title","Ozanlar Odası Hakkında"))
        tk.Label(self.content,text=self.settings.get("about_text",""),bg=WHITE,fg=TEXT,justify="left",
                 anchor="nw",wraplength=900,font=("Segoe UI",11),padx=22,pady=22).pack(fill="x")
        tk.Label(self.content,text="Sosyal Medya ve İnternet Bağlantıları",bg=BG,fg=TEXT,font=("Segoe UI",14,"bold")).pack(anchor="w",pady=(18,8))
        with connect() as con: rows=con.execute("SELECT * FROM links ORDER BY title").fetchall()
        for r in rows:
            row=tk.Frame(self.content,bg=WHITE); row.pack(fill="x",pady=2)
            tk.Label(row,text=r["title"],bg=WHITE,fg=TEXT,width=22,anchor="w",padx=12,pady=9).pack(side="left")
            link=tk.Label(row,text=r["url"],bg=WHITE,fg="#2466A5",cursor="hand2",anchor="w")
            link.pack(side="left",fill="x",expand=True)
            link.bind("<Button-1>",lambda e,u=r["url"]: self.open_url(u))

    def open_url(self,url):
        import webbrowser
        webbrowser.open(url)

    def show_share(self):
        self.clear(); self.title("Paylaşım Hazırlama","Arşiv kaydından sosyal medya paylaşım metni oluşturun")
        with connect() as con: rows=con.execute("SELECT id,name,birth,death,bio,works FROM people ORDER BY name").fetchall()
        names=[r["name"] for r in rows]
        if not names:
            tk.Label(self.content,text="Önce Ozan Arşivi bölümünden kişi kaydı ekleyin.",bg=WHITE,fg=MUTED,padx=18,pady=18).pack(fill="x"); return
        selected=tk.StringVar(value=names[0])
        tk.Label(self.content,text="Kişi seçin",bg=BG,fg=TEXT).pack(anchor="w")
        combo=ttk.Combobox(self.content,textvariable=selected,values=names,state="readonly"); combo.pack(anchor="w",fill="x",pady=6)
        txt=tk.Text(self.content,height=14,font=("Segoe UI",11),wrap="word"); txt.pack(fill="both",expand=True,pady=8)
        def make():
            person=next(r for r in rows if r["name"]==selected.get())
            date_line=""
            for raw,label in ((person["birth"],"doğum"),(person["death"],"aramızdan ayrılış")):
                if raw:
                    try:
                        d=parse_date(raw); date_line+=f"{d.strftime('%d.%m.%Y')} tarihli {label} yıl dönümünde "
                    except: pass
            bio=(person["bio"] or "").strip()
            txt.delete("1.0","end")
            txt.insert("1.0",f"{person['name']}\\n\\n{date_line}kendilerini saygı ve özlemle anıyoruz.\\n\\n{bio}\\n\\nOzanlar Odası")
        def copy():
            self.root.clipboard_clear(); self.root.clipboard_append(txt.get("1.0","end").strip())
            messagebox.showinfo("Kopyalandı","Paylaşım metni panoya kopyalandı.")
        tk.Button(self.content,text="Paylaşım Metni Oluştur",command=make,bg=BURGUNDY,fg="white",relief="flat",padx=14,pady=8).pack(side="left")
        tk.Button(self.content,text="Metni Kopyala",command=copy,bg="#E5EAF1",fg=TEXT,relief="flat",padx=14,pady=8).pack(side="left",padx=8)
        make()

    def show_backup(self):
        self.clear(); self.title("Veri Yedekleme","Arşiv kayıtlarınızı güvenli bir yere yedekleyin")
        panel=tk.Frame(self.content,bg=WHITE); panel.pack(fill="x",pady=8)
        tk.Label(panel,text="Arşiv verileri bilgisayarınızda saklanır. Düzenli yedek almanız önerilir.",bg=WHITE,fg=MUTED).pack(anchor="w",padx=18,pady=16)
        def backup():
            dest=filedialog.asksaveasfilename(defaultextension=".db",initialfile=f"ozanlar_arsivi_yedek_{date.today().strftime('%Y%m%d')}.db",filetypes=[("Arşiv yedeği","*.db")])
            if dest:
                shutil.copy2(DB_PATH,dest); messagebox.showinfo("Yedekleme","Arşiv yedeği oluşturuldu.")
        def restore():
            src=filedialog.askopenfilename(filetypes=[("Arşiv yedeği","*.db")])
            if src and messagebox.askyesno("Yedeği Geri Yükle","Mevcut arşiv, seçilen yedekle değiştirilecek. Devam edilsin mi?"):
                shutil.copy2(src,DB_PATH); messagebox.showinfo("Geri Yükleme","Yedek geri yüklendi."); self.show_dashboard()
        tk.Button(panel,text="Arşiv Yedeği Oluştur",command=backup,bg=BURGUNDY,fg="white",relief="flat",padx=14,pady=9).pack(anchor="w",padx=18,pady=(0,10))
        tk.Button(panel,text="Yedekten Geri Yükle",command=restore,bg="#E5EAF1",fg=TEXT,relief="flat",padx=14,pady=9).pack(anchor="w",padx=18,pady=(0,16))

    def export_csv(self):
        dest=filedialog.asksaveasfilename(defaultextension=".csv",initialfile="ozanlar_arsivi.csv",filetypes=[("Excel uyumlu liste","*.csv")])
        if not dest:return
        with connect() as con: rows=con.execute("SELECT name,birth,death,birthplace,bio,works,notes,source FROM people ORDER BY name").fetchall()
        with open(dest,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f,delimiter=";"); w.writerow(["Adı Soyadı","Doğum Tarihi","Ölüm Tarihi","Doğum Yeri","Yaşam Öyküsü","Eserleri","Arşiv Notları","Kaynak"])
            w.writerows([list(r) for r in rows])
        messagebox.showinfo("Dışa Aktarma","Arşiv listesi Excel uyumlu dosyaya aktarıldı.")

    def check_notifications(self):
        today=date.today()
        if self.settings.get("autostart_reminder",True):
            for e in get_events(365):
                if e["days"] in set(self.settings.get("notify_days",[7,3,1,0])):
                    key=f'{today.isoformat()}_{e["id"]}_{e["type"]}_{e["days"]}'
                    if key not in self.settings.get("notified",[]):
                        self.settings.setdefault("notified",[]).append(key); save_settings(self.settings)
                        try:
                            from winotify import Notification
                            Notification(app_id="Ozanlar Odası",title=e["type"],msg=f'{e["name"]} için anma tarihi: {e["date"].strftime("%d.%m.%Y")}',duration="long").show()
                        except Exception:
                            self.root.after(0,lambda n=e["name"]: messagebox.showinfo("Ozanlar Odası",f"{n} için anma hatırlatması."))
        self.root.after(60000,self.check_notifications)

    def close(self): self.root.destroy()

def main():
    root=tk.Tk(); App(root); root.mainloop()

if __name__=="__main__": main()
