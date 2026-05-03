import tkinter as tk
from tkinter import ttk, messagebox, font
import datetime
import os

#  COLOUR PALETTE

C = {
    "bg":        "#0D0D1A",   # deep navy background
    "surface":   "#13132B",   # card surface
    "card":      "#1A1A35",   # raised card
    "border":    "#2A2A50",   # borders
    "accent":    "#7C6AF7",   # purple accent
    "accent2":   "#F7C16A",   # golden
    "accent3":   "#6AF7B8",   # mint green
    "danger":    "#F76A6A",   # red
    "warning":   "#F7A06A",   # orange
    "text":      "#E8E8F8",   # primary text
    "muted":     "#7070A0",   # secondary text
    "white":     "#FFFFFF",
    # menu button colours (one per option)
    "m1": "#7C6AF7",  # Add Product      – purple
    "m2": "#F7C16A",  # Update Stock     – gold
    "m3": "#6AF7B8",  # View Inventory   – mint
    "m4": "#F76A6A",  # Total Value      – red
    "m5": "#6AC8F7",  # Search           – cyan
    "m6": "#F76AF7",  # Delete Product   – pink
    "m7": "#F7A06A",  # Backup           – orange
    "m8": "#A0F76A",  # Exit             – lime
}

DATA_FILE = "products.txt"
BACKUP_FILE = "backup.txt"

#  DATA LAYER  (your original classes, unchanged)

class Product:
    def __init__(self, name, price, quantity):
        self.name = name
        self.price = float(price)
        self.quantity = int(quantity)

    def update_stock(self, qty):
        self.quantity += int(qty)
        if self.quantity < 0:
            self.quantity = 0


class Inventory:
    def __init__(self):
        self.products = []
        self.load_from_file()

    def add_product(self, product):
        for p in self.products:
            if p.name.lower() == product.name.lower():
                return False, "Product already exists!"
        self.products.append(product)
        with open(DATA_FILE, "a") as f:
            f.write(f"{product.name},{product.price},{product.quantity}\n")
        return True, "Product added successfully!"

    def update_product(self, name, qty):
        for p in self.products:
            if p.name.lower() == name.lower():
                p.update_stock(qty)
                self.save_to_file()
                return True, f"Stock updated!  New quantity: {p.quantity}"
        return False, "Product not found!"

    def delete_product(self, name):
        for p in self.products:
            if p.name.lower() == name.lower():
                self.products.remove(p)
                self.save_to_file()
                return True, "Product deleted successfully!"
        return False, "Product not found!"

    def search_product(self, name):
        return [p for p in self.products if name.lower() in p.name.lower()]

    def get_all(self):
        return self.products

    def total_value(self):
        return round(sum(p.price * p.quantity for p in self.products), 2)

    def save_to_file(self):
        with open(DATA_FILE, "w") as f:
            for p in self.products:
                f.write(f"{p.name},{p.price},{p.quantity}\n")

    def load_from_file(self):
        try:
            with open(DATA_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split(",")
                        if len(parts) == 3:
                            self.products.append(Product(parts[0], parts[1], parts[2]))
        except FileNotFoundError:
            pass

    def backup_file(self):
        try:
            with open(DATA_FILE, "r") as f:
                data = f.read()
            with open(BACKUP_FILE, "w") as b:
                b.write(data)
            return True, f"Backup created at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        except FileNotFoundError:
            return False, "No data file found to backup!"



#  MAIN APPLICATION

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.inventory = Inventory()
        self.title("  Inventory Pro")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=C["bg"])
        self.resizable(True, True)

        # fonts
        self.f_title  = ("Helvetica", 22, "bold")
        self.f_head   = ("Helvetica", 14, "bold")
        self.f_label  = ("Helvetica", 11)
        self.f_mono   = ("Courier", 11)
        self.f_big    = ("Helvetica", 28, "bold")
        self.f_small  = ("Helvetica", 9)

        self._build_layout()
        self.show_dashboard()

    # ── SKELETON ──────────────────────────────
    def _build_layout(self):
        # left sidebar
        self.sidebar = tk.Frame(self, bg=C["surface"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # right content area
        self.content = tk.Frame(self, bg=C["bg"])
        self.content.pack(side="left", fill="both", expand=True)

        self._build_sidebar()

    def _build_sidebar(self):
        # logo
        logo_frame = tk.Frame(self.sidebar, bg=C["surface"], pady=20)
        logo_frame.pack(fill="x")
        tk.Label(logo_frame, text="📦", font=("Helvetica", 32),
                 bg=C["surface"], fg=C["accent"]).pack()
        tk.Label(logo_frame, text="Inventory Pro",
                 font=("Helvetica", 13, "bold"), bg=C["surface"], fg=C["white"]).pack()
        tk.Label(logo_frame, text="Management System",
                 font=("Helvetica", 8), bg=C["surface"], fg=C["muted"]).pack()

        # separator
        tk.Frame(self.sidebar, bg=C["border"], height=1).pack(fill="x", padx=16, pady=4)

        # nav buttons
        nav_items = [
            ("  Dashboard",      self.show_dashboard,     C["accent"]),
            (" Add Product",    self.show_add,           C["m1"]),
            (" Update Stock",   self.show_update,        C["m2"]),
            ("  View Inventory", self.show_view,          C["m3"]),
            ("  Total Value",    self.show_total,         C["m4"]),
            ("  Search Product", self.show_search,        C["m5"]),
            ("  Delete Product", self.show_delete,        C["m6"]),
            (" Backup File",    self.show_backup,        C["m7"]),
        ]

        self.nav_buttons = []
        for label, cmd, color in nav_items:
            btn = self._nav_btn(label, cmd, color)
            self.nav_buttons.append(btn)

        # spacer then exit
        tk.Frame(self.sidebar, bg=C["surface"]).pack(fill="both", expand=True)
        tk.Frame(self.sidebar, bg=C["border"], height=1).pack(fill="x", padx=16, pady=4)
        self._nav_btn("  Exit", self._exit, C["m8"])

        # clock
        self.clock_var = tk.StringVar()
        tk.Label(self.sidebar, textvariable=self.clock_var,
                 font=("Courier", 9), bg=C["surface"], fg=C["muted"]).pack(pady=10)
        self._tick()

    def _nav_btn(self, text, cmd, color):
        f = tk.Frame(self.sidebar, bg=C["surface"], cursor="hand2")
        f.pack(fill="x", padx=10, pady=3)

        bar = tk.Frame(f, bg=color, width=4)
        bar.pack(side="left", fill="y")

        btn = tk.Label(f, text=text, font=("Helvetica", 10, "bold"),
                       bg=C["card"], fg=C["text"],
                       padx=14, pady=10, anchor="w", cursor="hand2")
        btn.pack(side="left", fill="x", expand=True)

        for w in (f, bar, btn):
            w.bind("<Button-1>", lambda e, c=cmd: c())
            w.bind("<Enter>", lambda e, b=btn, col=color: b.configure(bg=col, fg=C["bg"]))
            w.bind("<Leave>", lambda e, b=btn: b.configure(bg=C["card"], fg=C["text"]))
        return btn

    def _tick(self):
        self.clock_var.set(datetime.datetime.now().strftime("%H:%M:%S  %d %b %Y"))
        self.after(1000, self._tick)

    # ── CLEAR CONTENT ─────────────────────────
    def _clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ── HEADER BAR ────────────────────────────
    def _page_header(self, title, subtitle, color):
        hdr = tk.Frame(self.content, bg=color, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=title, font=self.f_title,
                 bg=color, fg=C["bg"]).pack(side="left", padx=30, pady=10)
        tk.Label(hdr, text=subtitle, font=("Helvetica", 10),
                 bg=color, fg=C["bg"]).pack(side="left", padx=0, pady=10)

    # ── CARD WIDGET ───────────────────────────
    def _card(self, parent, **kwargs):
        c = tk.Frame(parent, bg=C["card"],
                     highlightbackground=C["border"], highlightthickness=1, **kwargs)
        return c

    # ── STYLED ENTRY ──────────────────────────
    def _entry(self, parent, placeholder="", width=30):
        var = tk.StringVar()
        e = tk.Entry(parent, textvariable=var, font=self.f_label,
                     bg=C["surface"], fg=C["text"], insertbackground=C["text"],
                     relief="flat", width=width,
                     highlightbackground=C["border"],
                     highlightthickness=1, highlightcolor=C["accent"])
        # placeholder
        if placeholder:
            e.insert(0, placeholder)
            e.configure(fg=C["muted"])
            def on_focus_in(ev, entry=e, ph=placeholder, sv=var):
                if entry.get() == ph:
                    entry.delete(0, "end")
                    entry.configure(fg=C["text"])
            def on_focus_out(ev, entry=e, ph=placeholder):
                if not entry.get():
                    entry.insert(0, ph)
                    entry.configure(fg=C["muted"])
            e.bind("<FocusIn>", on_focus_in)
            e.bind("<FocusOut>", on_focus_out)
        return e, var

    # ── ACTION BUTTON ─────────────────────────
    def _action_btn(self, parent, text, cmd, color, width=18):
        btn = tk.Button(parent, text=text, command=cmd,
                        font=("Helvetica", 11, "bold"),
                        bg=color, fg=C["bg"],
                        activebackground=C["white"], activeforeground=C["bg"],
                        relief="flat", width=width, pady=10, cursor="hand2",
                        bd=0)
        btn.bind("<Enter>", lambda e: btn.configure(bg=C["white"]))
        btn.bind("<Leave>", lambda e: btn.configure(bg=color))
        return btn

    # ── TOAST MESSAGE ─────────────────────────
    def _toast(self, msg, kind="ok"):
        color = C["accent3"] if kind == "ok" else C["danger"] if kind == "err" else C["accent2"]
        icon  = "✓" if kind == "ok" else "✗" if kind == "err" else "⚠"
        t = tk.Toplevel(self)
        t.overrideredirect(True)
        t.attributes("-topmost", True)
        t.configure(bg=color)
        x = self.winfo_x() + self.winfo_width() - 360
        y = self.winfo_y() + 20
        t.geometry(f"340x55+{x}+{y}")
        tk.Label(t, text=f"  {icon}  {msg}", font=("Helvetica", 11, "bold"),
                 bg=color, fg=C["bg"], anchor="w").pack(fill="both", expand=True, padx=10)
        t.after(2800, t.destroy)

   
    def show_dashboard(self):
        self._clear()
        self._page_header("  Dashboard", "  Welcome to Inventory Pro", C["accent"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=20)

        # ── STAT CARDS ──
        stats_frame = tk.Frame(body, bg=C["bg"])
        stats_frame.pack(fill="x", pady=(0, 20))

        products = self.inventory.get_all()
        low = [p for p in products if p.quantity <= 5]
        stats = [
            ("  Products",    str(len(products)),                     C["m1"]),
            ("  Total Value", f"₹{self.inventory.total_value():,.2f}", C["m4"]),
            ("  Total Units",  str(sum(p.quantity for p in products)), C["m3"]),
            ("  Low Stock",    str(len(low)),                          C["m2"]),
        ]

        for col, (label, val, color) in enumerate(stats):
            stats_frame.columnconfigure(col, weight=1)
            card = self._card(stats_frame, padx=20, pady=20)
            card.grid(row=0, column=col, padx=8, sticky="ew")
            tk.Label(card, text=label, font=("Helvetica", 9, "bold"),
                     bg=C["card"], fg=color).pack(anchor="w")
            tk.Label(card, text=val, font=("Helvetica", 22, "bold"),
                     bg=C["card"], fg=C["text"]).pack(anchor="w", pady=(6, 0))

        # ── QUICK ACTIONS ──
        tk.Label(body, text="Quick Actions", font=("Helvetica", 12, "bold"),
                 bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(0, 10))

        qa_frame = tk.Frame(body, bg=C["bg"])
        qa_frame.pack(fill="x", pady=(0, 20))

        actions = [
            (" Add Product",    self.show_add,    C["m1"]),
            (" Update Stock",   self.show_update, C["m2"]),
            (" View Inventory", self.show_view,   C["m3"]),
            (" Search",         self.show_search, C["m5"]),
        ]
        for col, (txt, cmd, col_) in enumerate(actions):
            qa_frame.columnconfigure(col, weight=1)
            b = self._action_btn(qa_frame, txt, cmd, col_, width=16)
            b.grid(row=0, column=col, padx=6, sticky="ew")

        # ── RECENT TABLE (last 5) ──
        tk.Label(body, text="Recent Products", font=("Helvetica", 12, "bold"),
                 bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(0, 8))

        tbl_card = self._card(body)
        tbl_card.pack(fill="both", expand=True)

        cols = ("Name", "Price (₹)", "Qty", "Value (₹)", "Status")
        tree = self._make_tree(tbl_card, cols, height=8)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for p in list(reversed(products))[:8]:
            status = "⚠ Low" if 0 < p.quantity <= 5 else ("✗ Empty" if p.quantity == 0 else "✓ OK")
            tag    = "low" if p.quantity <= 5 and p.quantity > 0 else ("empty" if p.quantity == 0 else "ok")
            tree.insert("", "end", values=(
                p.name, f"{p.price:,.2f}", p.quantity,
                f"{p.price*p.quantity:,.2f}", status
            ), tags=(tag,))

        tree.tag_configure("ok",    foreground=C["accent3"])
        tree.tag_configure("low",   foreground=C["accent2"])
        tree.tag_configure("empty", foreground=C["danger"])

    #  PAGE 1 — ADD PRODUCT

    def show_add(self):
        self._clear()
        self._page_header("  Add Product", "  Register a new product", C["m1"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=40, pady=30)

        card = self._card(body, padx=40, pady=30)
        card.pack(fill="x")

        tk.Label(card, text="Product Details", font=self.f_head,
                 bg=C["card"], fg=C["m1"]).grid(row=0, columnspan=2, sticky="w", pady=(0, 20))

        fields = [
            ("Product Name",  "e.g. Wireless Mouse",  "name"),
            ("Price (₹)",     "e.g. 499.00",           "price"),
            ("Quantity",      "e.g. 50",               "qty"),
        ]

        self._add_entries = {}
        for i, (lbl, ph, key) in enumerate(fields):
            tk.Label(card, text=lbl, font=("Helvetica", 10, "bold"),
                     bg=C["card"], fg=C["muted"]).grid(row=i+1, column=0, sticky="w", pady=8, padx=(0,20))
            e, var = self._entry(card, ph, width=35)
            e.grid(row=i+1, column=1, sticky="ew", pady=8, ipady=6, padx=(0,10))
            card.columnconfigure(1, weight=1)
            self._add_entries[key] = (e, var, ph)

        # feedback label
        self._add_msg = tk.StringVar()
        msg_lbl = tk.Label(card, textvariable=self._add_msg, font=("Helvetica", 10, "bold"),
                           bg=C["card"], fg=C["accent3"])
        msg_lbl.grid(row=10, columnspan=2, pady=(16, 0), sticky="w")

        btn_frame = tk.Frame(card, bg=C["card"])
        btn_frame.grid(row=11, columnspan=2, pady=(20, 0), sticky="w")

        self._action_btn(btn_frame, " Add Product", self._do_add, C["m1"]).pack(side="left", padx=(0, 12))
        self._action_btn(btn_frame, " Clear", self._clear_add_form, C["muted"], width=10).pack(side="left")

    def _do_add(self):
        vals = {}
        for key, (e, var, ph) in self._add_entries.items():
            v = e.get().strip()
            vals[key] = "" if v == ph else v

        name = vals["name"]
        try:
            price = float(vals["price"])
            qty   = int(vals["qty"])
        except ValueError:
            self._add_msg.set("✗  Price must be a number and quantity must be an integer.")
            return

        if not name:
            self._add_msg.set("✗  Product name cannot be empty.")
            return

        ok, msg = self.inventory.add_product(Product(name, price, qty))
        self._add_msg.set(("✓  " if ok else "✗  ") + msg)
        if ok:
            self._toast(msg, "ok")
            self._clear_add_form()

    def _clear_add_form(self):
        for key, (e, var, ph) in self._add_entries.items():
            e.delete(0, "end")
            e.insert(0, ph)
            e.configure(fg=C["muted"])
        self._add_msg.set("")

    #  PAGE 2 — UPDATE STOCK

    def show_update(self):
        self._clear()
        self._page_header("  Update Stock", "  Adjust product quantities", C["m2"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=30, pady=20)

        # search area
        top = self._card(body, padx=24, pady=20)
        top.pack(fill="x", pady=(0, 16))

        tk.Label(top, text="Find Product", font=self.f_head,
                 bg=C["card"], fg=C["m2"]).pack(anchor="w", pady=(0, 12))

        row = tk.Frame(top, bg=C["card"])
        row.pack(fill="x")

        self._upd_search_e, _ = self._entry(row, "Type product name...", width=30)
        self._upd_search_e.pack(side="left", ipady=6, padx=(0, 10))
        self._action_btn(row, " Find", self._upd_find, C["m2"], width=10).pack(side="left")

        # result card
        self._upd_result_frame = tk.Frame(body, bg=C["bg"])
        self._upd_result_frame.pack(fill="x")

    def _upd_find(self):
        for w in self._upd_result_frame.winfo_children():
            w.destroy()

        query = self._upd_search_e.get().strip()
        if not query or query == "Type product name...":
            return

        results = self.inventory.search_product(query)
        if not results:
            tk.Label(self._upd_result_frame, text="✗  No product found.",
                     font=self.f_label, bg=C["bg"], fg=C["danger"]).pack(anchor="w", pady=10)
            return

        for p in results:
            card = self._card(self._upd_result_frame, padx=24, pady=20)
            card.pack(fill="x", pady=6)

            info = tk.Frame(card, bg=C["card"])
            info.pack(fill="x", pady=(0, 12))

            tk.Label(info, text=p.name, font=("Helvetica", 14, "bold"),
                     bg=C["card"], fg=C["text"]).pack(side="left")
            tk.Label(info, text=f"  Current Stock: {p.quantity}",
                     font=self.f_label, bg=C["card"], fg=C["m2"]).pack(side="left", padx=20)
            tk.Label(info, text=f"Price: ₹{p.price:,.2f}",
                     font=self.f_label, bg=C["card"], fg=C["m3"]).pack(side="left")

            ctrl = tk.Frame(card, bg=C["card"])
            ctrl.pack(fill="x")

            tk.Label(ctrl, text="Change Quantity (+/-):", font=("Helvetica", 10, "bold"),
                     bg=C["card"], fg=C["muted"]).pack(side="left", padx=(0, 10))
            qty_e, qty_var = self._entry(ctrl, "e.g. +10 or -5", width=14)
            qty_e.pack(side="left", ipady=5, padx=(0, 10))

            msg_var = tk.StringVar()
            msg_lbl = tk.Label(ctrl, textvariable=msg_var, font=("Helvetica", 10, "bold"),
                               bg=C["card"], fg=C["accent3"])
            msg_lbl.pack(side="left", padx=(10, 0))

            def _do_upd(pname=p.name, e=qty_e, mv=msg_var, ph="e.g. +10 or -5"):
                v = e.get().strip()
                if v == ph:
                    v = ""
                try:
                    qty = int(v)
                except ValueError:
                    mv.set("✗ Enter a valid integer")
                    return
                ok, msg = self.inventory.update_product(pname, qty)
                mv.set(("✓  " if ok else "✗  ") + msg)
                if ok:
                    self._toast(msg, "ok")
                    self.after(600, self._upd_find)

            self._action_btn(ctrl, "✔ Update", _do_upd, C["m2"], width=10).pack(side="left")

   
    def show_view(self):
        self._clear()
        self._page_header("  View Inventory", "  All products at a glance", C["m3"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=16)

        # summary bar
        products = self.inventory.get_all()
        info = tk.Frame(body, bg=C["bg"])
        info.pack(fill="x", pady=(0, 12))
        tk.Label(info, text=f"{len(products)} products  ·  "
                            f"Total Value: ₹{self.inventory.total_value():,.2f}  ·  "
                            f"Units: {sum(p.quantity for p in products)}",
                 font=("Helvetica", 10), bg=C["bg"], fg=C["muted"]).pack(side="left")

        # refresh button
        self._action_btn(info, " Refresh", self.show_view, C["m3"], width=10).pack(side="right")

        card = self._card(body)
        card.pack(fill="both", expand=True)

        cols = ("No.", "Product Name", "Price (₹)", "Quantity", "Total Value (₹)", "Status")
        tree = self._make_tree(card, cols, height=18)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        if not products:
            tree.insert("", "end", values=("—", "No products in inventory", "—", "—", "—", "—"))
        else:
            for i, p in enumerate(products, 1):
                status = "⚠ Low" if 0 < p.quantity <= 5 else ("✗ Empty" if p.quantity == 0 else "✓ OK")
                tag    = "low" if p.quantity <= 5 and p.quantity > 0 else ("empty" if p.quantity == 0 else "ok")
                tree.insert("", "end", values=(
                    i, p.name, f"{p.price:,.2f}", p.quantity,
                    f"{p.price*p.quantity:,.2f}", status
                ), tags=(tag,))

        tree.tag_configure("ok",    foreground=C["accent3"])
        tree.tag_configure("low",   foreground=C["accent2"])
        tree.tag_configure("empty", foreground=C["danger"])

    
    def show_total(self):
        self._clear()
        self._page_header(" Total Value", "  Inventory worth summary", C["m4"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=40, pady=30)

        products = self.inventory.get_all()
        total    = self.inventory.total_value()

        # BIG total card
        big = self._card(body, padx=40, pady=30)
        big.pack(fill="x", pady=(0, 24))
        tk.Label(big, text="Total Inventory Value", font=("Helvetica", 12),
                 bg=C["card"], fg=C["muted"]).pack(anchor="center")
        tk.Label(big, text=f"₹ {total:,.2f}", font=("Helvetica", 38, "bold"),
                 bg=C["card"], fg=C["m4"]).pack(anchor="center", pady=10)
        tk.Label(big, text=f"{len(products)} products  ·  {sum(p.quantity for p in products)} total units",
                 font=("Helvetica", 10), bg=C["card"], fg=C["muted"]).pack(anchor="center")

        # breakdown table
        tk.Label(body, text="Value Breakdown", font=("Helvetica", 12, "bold"),
                 bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(0, 8))

        card = self._card(body)
        card.pack(fill="both", expand=True)

        cols = ("Product", "Price (₹)", "Qty", "Value (₹)", "% of Total")
        tree = self._make_tree(card, cols, height=14)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        sorted_p = sorted(products, key=lambda x: x.price*x.quantity, reverse=True)
        for p in sorted_p:
            val  = p.price * p.quantity
            pct  = (val / total * 100) if total else 0
            tree.insert("", "end", values=(
                p.name, f"{p.price:,.2f}", p.quantity,
                f"{val:,.2f}", f"{pct:.1f}%"
            ))

    #  PAGE 5 — SEARCH

    def show_search(self):
        self._clear()
        self._page_header("  Search Product", "  Find products by name", C["m5"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=30, pady=20)

        # search bar
        bar = self._card(body, padx=24, pady=20)
        bar.pack(fill="x", pady=(0, 16))

        row = tk.Frame(bar, bg=C["card"])
        row.pack(fill="x")

        tk.Label(row, text="Search:", font=("Helvetica", 11, "bold"),
                 bg=C["card"], fg=C["m5"]).pack(side="left", padx=(0, 10))
        self._srch_e, _ = self._entry(row, "Type product name...", width=35)
        self._srch_e.pack(side="left", ipady=6, padx=(0, 10))
        self._action_btn(row, " Search", self._do_search, C["m5"], width=10).pack(side="left")
        self._srch_e.bind("<Return>", lambda e: self._do_search())

        # results area
        self._srch_results = tk.Frame(body, bg=C["bg"])
        self._srch_results.pack(fill="both", expand=True)

    def _do_search(self):
        for w in self._srch_results.winfo_children():
            w.destroy()

        query = self._srch_e.get().strip()
        if not query or query == "Type product name...":
            return

        results = self.inventory.search_product(query)

        tk.Label(self._srch_results,
                 text=f"{'No' if not results else len(results)} result(s) for '{query}'",
                 font=("Helvetica", 10), bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(0, 10))

        if not results:
            self._card_msg(self._srch_results, "Product not found.", C["danger"])
            return

        card = self._card(self._srch_results)
        card.pack(fill="both", expand=True)

        cols = ("Product Name", "Price (₹)", "Quantity", "Total Value (₹)", "Status")
        tree = self._make_tree(card, cols, height=12)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for p in results:
            status = "⚠ Low" if 0 < p.quantity <= 5 else ("✗ Empty" if p.quantity == 0 else "✓ OK")
            tag    = "low" if p.quantity <= 5 and p.quantity > 0 else ("empty" if p.quantity == 0 else "ok")
            tree.insert("", "end", values=(
                p.name, f"{p.price:,.2f}", p.quantity,
                f"{p.price*p.quantity:,.2f}", status
            ), tags=(tag,))
        tree.tag_configure("ok",    foreground=C["accent3"])
        tree.tag_configure("low",   foreground=C["accent2"])
        tree.tag_configure("empty", foreground=C["danger"])

    #  PAGE 6 — DELETE

    def show_delete(self):
        self._clear()
        self._page_header("  Delete Product", "  Remove a product from inventory", C["m6"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=40, pady=30)

        card = self._card(body, padx=36, pady=30)
        card.pack(fill="x")

        tk.Label(card, text="   This action cannot be undone.",
                 font=("Helvetica", 10), bg=C["card"], fg=C["warning"]).pack(anchor="w", pady=(0, 20))

        row = tk.Frame(card, bg=C["card"])
        row.pack(fill="x", pady=(0, 16))

        tk.Label(row, text="Product Name:", font=("Helvetica", 11, "bold"),
                 bg=C["card"], fg=C["muted"]).pack(side="left", padx=(0, 10))
        self._del_e, _ = self._entry(row, "Enter exact product name", width=30)
        self._del_e.pack(side="left", ipady=6, padx=(0, 10))

        self._del_msg = tk.StringVar()
        tk.Label(card, textvariable=self._del_msg, font=("Helvetica", 11, "bold"),
                 bg=C["card"], fg=C["accent3"]).pack(anchor="w", pady=(0, 16))

        self._action_btn(card, "  Delete Product", self._do_delete, C["m6"]).pack(anchor="w")

        # list all for reference
        tk.Label(body, text="All Products (for reference)", font=("Helvetica", 11, "bold"),
                 bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(24, 8))

        ref = self._card(body)
        ref.pack(fill="both", expand=True)
        cols = ("Product Name", "Price (₹)", "Quantity")
        tree = self._make_tree(ref, cols, height=8)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        for p in self.inventory.get_all():
            tree.insert("", "end", values=(p.name, f"{p.price:,.2f}", p.quantity))

        def fill_from_tree(ev):
            sel = tree.selection()
            if sel:
                name = tree.item(sel[0])["values"][0]
                self._del_e.delete(0, "end")
                self._del_e.insert(0, name)
                self._del_e.configure(fg=C["text"])

        tree.bind("<ButtonRelease-1>", fill_from_tree)

    def _do_delete(self):
        name = self._del_e.get().strip()
        if not name or name == "Enter exact product name":
            self._del_msg.set("✗  Please enter a product name.")
            return
        if not messagebox.askyesno("Confirm Delete",
                                   f"Delete '{name}' permanently?"):
            return
        ok, msg = self.inventory.delete_product(name)
        col = C["accent3"] if ok else C["danger"]
        # update label colour dynamically
        for w in self._del_e.master.master.winfo_children():
            if isinstance(w, tk.Label) and w.cget("textvariable") == str(self._del_msg):
                w.configure(fg=col)
        self._del_msg.set(("✓  " if ok else "✗  ") + msg)
        if ok:
            self._toast(msg, "ok")
            self.after(500, self.show_delete)

    #  PAGE 7 — BACKUP

    def show_backup(self):
        self._clear()
        self._page_header("  Backup File", "  Save a copy of your inventory", C["m7"])

        body = tk.Frame(self.content, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=40, pady=30)

        card = self._card(body, padx=40, pady=30)
        card.pack(fill="x")

        tk.Label(card, text="Create Backup", font=self.f_head,
                 bg=C["card"], fg=C["m7"]).pack(anchor="w", pady=(0, 16))
        tk.Label(card,
                 text="A copy of products.txt will be saved as backup.txt in\n"
                      "the same folder as this application.",
                 font=self.f_label, bg=C["card"], fg=C["muted"], justify="left").pack(anchor="w", pady=(0, 20))

        self._bkp_msg = tk.StringVar()
        tk.Label(card, textvariable=self._bkp_msg, font=("Helvetica", 11, "bold"),
                 bg=C["card"], fg=C["accent3"]).pack(anchor="w", pady=(0, 16))

        self._action_btn(card, "  Create Backup Now", self._do_backup, C["m7"]).pack(anchor="w")

        # history of last backup if exists
        if os.path.exists(BACKUP_FILE):
            mtime = os.path.getmtime(BACKUP_FILE)
            dt    = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d  %H:%M:%S")
            tk.Label(body, text=f"Last backup: {dt}",
                     font=("Helvetica", 10), bg=C["bg"], fg=C["muted"]).pack(anchor="w", pady=(24, 0))

    def _do_backup(self):
        ok, msg = self.inventory.backup_file()
        self._bkp_msg.set(("✓  " if ok else "✗  ") + msg)
        self._toast(msg, "ok" if ok else "err")

    # ─────────────────────────────────────────
    #  HELPERS

    def _make_tree(self, parent, cols, height=10):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Inv.Treeview",
                        background=C["card"],
                        foreground=C["text"],
                        rowheight=30,
                        fieldbackground=C["card"],
                        font=("Helvetica", 10))
        style.configure("Inv.Treeview.Heading",
                        background=C["surface"],
                        foreground=C["muted"],
                        font=("Helvetica", 9, "bold"),
                        relief="flat")
        style.map("Inv.Treeview",
                  background=[("selected", C["accent"])],
                  foreground=[("selected", C["white"])])

        tree = ttk.Treeview(parent, columns=cols, show="headings",
                            height=height, style="Inv.Treeview")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120, minwidth=80)

        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        return tree

    def _card_msg(self, parent, text, color):
        f = self._card(parent, padx=20, pady=20)
        f.pack(fill="x")
        tk.Label(f, text=text, font=self.f_label,
                 bg=C["card"], fg=color).pack(anchor="w")

    def _exit(self):
        if messagebox.askyesno("Exit", "Exit Inventory Pro?"):
            self.destroy()

#  ENTRY POINT

if __name__ == "__main__":
    app = App()
    app.mainloop()
