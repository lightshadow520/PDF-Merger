# PDF Merger - PDF 合并工具

跨平台 PDF 合并工具，支持 Windows / macOS / Linux。

## 功能

- 选择单个或多个 PDF 文件
- 选择文件夹，自动扫描所有 PDF
- 勾选/取消勾选需要合并的文件
- 一键合并为单个 PDF

## 快速开始

### 方式一：直接运行

1. 下载 `dist/PDFMerger.exe`
2. 双击运行

### 方式二：Python 源码运行

```bash
pip install PyPDF2
python main.py
```

### 方式三：自行打包

```bash
pip install PyPDF2 pyinstaller
pyinstaller --onefile --windowed --name PDFMerger --add-data icon.ico:. --hidden-import PyPDF2 --hidden-import tkinter main.py
```

或直接双击 `build.bat` 自动打包。

## 项目结构

```
PDF-Merger/
├── main.py           # 主程序
├── build.bat         # Windows 打包脚本
├── requirements.txt  # Python 依赖
├── icon.ico          # 程序图标
└── dist/             # 打包输出
```

## 许可证

MIT
