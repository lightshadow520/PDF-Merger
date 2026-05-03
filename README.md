# PDF Merger - 跨平台 PDF 合并工具

一个简单的跨平台 GUI 工具，用于合并多个 PDF 文件。支持 **Windows**、**macOS** 和 **Linux**。

## 功能

- 选择单个或多个 PDF 文件
- 选择一个文件夹，自动扫描其中所有 PDF
- **拖放** PDF 文件到窗口即可添加
- 上下调整合并顺序
- 一键合并为单个 PDF

## 安装

```bash
git clone https://github.com/你的用户名/PDF-Merger.git
cd PDF-Merger
pip install -r requirements.txt
```

## 使用

```bash
python main.py
```

## 打包为可执行文件

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "PDF合并工具" main.py
```

打包后，`dist/` 目录下会生成可直接运行的程序。

## 许可证

MIT
