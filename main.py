#!/usr/bin/env python3
"""
PDF Merger - 跨平台 PDF 合并工具
支持 Windows / macOS / Linux
功能：选择文件夹扫描 PDF、拖入 PDF 文件、调整顺序、一键合并
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from PyPDF2 import PdfMerger, PdfReader


class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger - PDF 合并工具")
        self.root.geometry("720x520")
        self.root.minsize(560, 400)
        self.pdf_files = []

        # --- Top frame: buttons ---
        top = ttk.Frame(root, padding=10)
        top.pack(fill=tk.X)
        ttk.Button(top, text="选择 PDF 文件", command=self.select_files).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="选择文件夹", command=self.select_folder).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="清空列表", command=self.clear_list).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="▲ 上移", command=lambda: self.move_item(-1)).pack(side=tk.RIGHT, padx=2)
        ttk.Button(top, text="▼ 下移", command=lambda: self.move_item(1)).pack(side=tk.RIGHT, padx=2)

        # --- Listbox + scrollbar ---
        mid = ttk.Frame(root, padding=(10, 0))
        mid.pack(fill=tk.BOTH, expand=True)
        self.listbox = tk.Listbox(mid, selectmode=tk.EXTENDED, font=("Consolas", 10))
        scrollbar = ttk.Scrollbar(mid, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Drag & drop support
        self._setup_drag_drop()

        # --- Bottom frame: merge button + progress ---
        bottom = ttk.Frame(root, padding=10)
        bottom.pack(fill=tk.X)
        self.progress = ttk.Progressbar(bottom, mode='indeterminate')
        self.status = ttk.Label(bottom, text="就绪")
        self.status.pack(side=tk.LEFT, padx=4)
        ttk.Button(bottom, text="合并 PDF", command=self.merge_pdfs).pack(side=tk.RIGHT, padx=4)
        self.progress.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=4)

    def _setup_drag_drop(self):
        """Set up drag & drop. Works on Windows/Linux with tkinterdnd2."""
        try:
            from tkinterdnd2 import DND_FILES
            self.listbox.drop_target_register(DND_FILES)
            self.listbox.dnd_bind('<<Drop>>', self._on_drop)
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind('<<Drop>>', self._on_drop)
        except ImportError:
            pass  # tkinterdnd2 not installed; drag-drop disabled

    def _on_drop(self, event):
        files = self._parse_drop_data(event.data)
        pdfs = [f for f in files if f.lower().endswith('.pdf')]
        self._add_files(pdfs)
        self._update_status(f"拖入 {len(pdfs)} 个 PDF")

    def _parse_drop_data(self, data):
        """Parse dropped file paths from different OS formats."""
        files = []
        # Windows: {path1} {path2}
        # Linux/macOS: path1\npath2 or file:// URLs
        if data.startswith('{'):
            import re
            files = re.findall(r'\{(.+?)\}', data)
        elif data.startswith('file://'):
            from urllib.parse import urlparse, unquote
            for line in data.split():
                p = urlparse(line).path
                if sys.platform == 'win32':
                    p = p.lstrip('/')
                files.append(unquote(p))
        else:
            for line in data.split():
                line = line.strip().strip('"').strip("'")
                if line:
                    files.append(line)
        return files

    def select_files(self):
        paths = filedialog.askopenfilenames(
            title="选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if paths:
            self._add_files(paths)
            self._update_status(f"已添加 {len(paths)} 个文件")

    def select_folder(self):
        folder = filedialog.askdirectory(title="选择包含 PDF 的文件夹")
        if folder:
            pdfs = sorted(Path(folder).glob("*.pdf"))
            self._add_files([str(p) for p in pdfs])
            self._update_status(f"从文件夹添加 {len(pdfs)} 个 PDF")

    def clear_list(self):
        self.listbox.delete(0, tk.END)
        self.pdf_files.clear()
        self._update_status("列表已清空")

    def _add_files(self, paths):
        for p in paths:
            if p not in self.pdf_files:
                self.pdf_files.append(p)
                self.listbox.insert(tk.END, f"  {os.path.basename(p)}")

    def move_item(self, direction):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        new_idx = idx + direction
        if 0 <= new_idx < len(self.pdf_files):
            self.pdf_files[idx], self.pdf_files[new_idx] = self.pdf_files[new_idx], self.pdf_files[idx]
            self._refresh_list()

    def _refresh_list(self):
        self.listbox.delete(0, tk.END)
        for p in self.pdf_files:
            self.listbox.insert(tk.END, f"  {os.path.basename(p)}")

    def _update_status(self, msg):
        self.status.configure(text=msg)

    def merge_pdfs(self):
        if len(self.pdf_files) < 2:
            messagebox.showwarning("提示", "请至少添加 2 个 PDF 文件")
            return

        output = filedialog.asksaveasfilename(
            title="保存合并后的 PDF",
            defaultextension=".pdf",
            filetypes=[("PDF 文件", "*.pdf")],
            initialfile="合并.pdf"
        )
        if not output:
            return

        self.progress.start()
        self._update_status("正在合并...")
        self.root.update()

        try:
            merger = PdfMerger()
            for path in self.pdf_files:
                merger.append(path)
            merger.write(output)
            merger.close()
            self.progress.stop()
            size_mb = os.path.getsize(output) / 1024 / 1024
            self._update_status(f"合并完成！{size_mb:.1f} MB → {output}")
            messagebox.showinfo("完成", f"PDF 合并完成\n共 {len(self.pdf_files)} 个文件\n大小 {size_mb:.1f} MB")
        except Exception as e:
            self.progress.stop()
            self._update_status("合并失败")
            messagebox.showerror("错误", f"合并失败：{e}")


def main():
    root = tk.Tk()

    # Try to set icon (optional, ignore if fails)
    try:
        icon_path = Path(__file__).parent / "icon.png"
        if icon_path.exists():
            root.iconphoto(False, tk.PhotoImage(file=str(icon_path)))
    except Exception:
        pass

    app = PDFMergerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
