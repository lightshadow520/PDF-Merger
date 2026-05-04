#!/usr/bin/env python3
"""
PDF Merger - cross-platform PDF merging tool
Features: select/deselect PDFs, reorder, merge with checkboxes
"""

import os, sys, tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path


class App:
    def __init__(self, root):
        self.root = root
        root.title("PDF Merger")
        root.geometry("800x560")
        root.minsize(500, 350)
        self._paths = []
        self._vars = []

        # --- Top toolbar ---
        bar = ttk.Frame(root, padding=10)
        bar.pack(fill=tk.X)
        ttk.Button(bar, text="Add Files", command=self.add_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Add Folder", command=self.add_folder).pack(side=tk.LEFT, padx=2)
        ttk.Label(bar, text="  ").pack(side=tk.LEFT)
        ttk.Button(bar, text="Select All", command=self.sel_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Deselect All", command=self.sel_none).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Clear", command=self.clear).pack(side=tk.LEFT, padx=2)

        # --- Scrollable checkbox list ---
        body = ttk.Frame(root, padding=(10, 0))
        body.pack(fill=tk.BOTH, expand=True)
        self.cv = tk.Canvas(body, highlightthickness=0)
        sb = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.cv.yview)
        self.inner = ttk.Frame(self.cv)
        self.inner.bind('<Configure>',
            lambda e: self.cv.configure(scrollregion=self.cv.bbox('all')))
        self.cw = self.cv.create_window((0, 0), window=self.inner, anchor='nw')
        self.cv.configure(yscrollcommand=sb.set)
        self.cv.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.cv.bind('<Configure>',
            lambda e: self.cv.itemconfig(self.cw, width=e.width))
        self.cv.bind('<Enter>',
            lambda e: self.cv.bind_all('<MouseWheel>',
                lambda ev: self.cv.yview_scroll(-ev.delta // 120, 'units')))
        self.cv.bind('<Leave>',
            lambda e: self.cv.unbind_all('<MouseWheel>'))

        # --- Bottom status + merge ---
        foot = ttk.Frame(root, padding=10)
        foot.pack(fill=tk.X)
        self._st = ttk.Label(foot, text="Ready - click Add Files or Add Folder to begin")
        self._st.pack(side=tk.LEFT, padx=4)
        self._pb = ttk.Progressbar(foot, mode='indeterminate')
        ttk.Button(foot, text="Merge Checked", command=self.merge).pack(side=tk.RIGHT, padx=4)
        self._pb.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4)

    # ---- File management ----
    def add_files(self):
        ps = filedialog.askopenfilenames(filetypes=[("PDF files", "*.pdf")])
        if ps:
            self._ingest(ps)

    def add_folder(self):
        d = filedialog.askdirectory(title="Select folder with PDFs")
        if d:
            self._ingest([str(p) for p in sorted(Path(d).glob('*.pdf'))])

    def sel_all(self):
        for v in self._vars:
            v.set(True)

    def sel_none(self):
        for v in self._vars:
            v.set(False)

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self._paths.clear()
        self._vars.clear()
        self._st.configure(text="Cleared")

    def _ingest(self, paths):
        n = 0
        for p in paths:
            if p not in self._paths:
                self._paths.append(p)
                v = tk.BooleanVar(value=True)
                self._vars.append(v)
                ttk.Checkbutton(self.inner, text=f" {os.path.basename(p)}",
                    variable=v).grid(row=len(self._vars) - 1, column=0,
                                     sticky='w', pady=1)
                n += 1
        if n:
            self._st.configure(text=f"Total {len(self._paths)} file(s)")

    # ---- Merge ----
    def merge(self):
        sel = [self._paths[i] for i, v in enumerate(self._vars) if v.get()]
        if len(sel) < 2:
            return messagebox.showwarning("Warning",
                f"Please check at least 2 PDFs (currently {len(sel)} checked)")
        out = filedialog.asksaveasfilename(defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")], initialfile="merged.pdf")
        if not out:
            return
        self._pb.start()
        self._st.configure(text=f"Merging {len(sel)} files...")
        self.root.update()
        try:
            from PyPDF2 import PdfMerger
            m = PdfMerger()
            for p in sel:
                m.append(p)
            m.write(out)
            m.close()
            sz = os.path.getsize(out) / 1024 / 1024
            self._st.configure(text=f"Done - {sz:.1f} MB")
            messagebox.showinfo("Done", f"Merged {len(sel)} PDFs\n{sz:.1f} MB")
        except Exception as e:
            self._st.configure(text="Failed")
            messagebox.showerror("Error", str(e))
        finally:
            self._pb.stop()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == '__main__':
    main()
