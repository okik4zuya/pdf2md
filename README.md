Pdf2md is gui application based on python to convert any pdf (text-based or image-based) to markdown file.


## Project structure
📁 PDFtoMD/
├── pdf2md.py
├── poppler/
│   └── Library/bin/*.exe
├── tesseract/
│   ├── tesseract.exe
│   └── tessdata/
└── build & dist (created by PyInstaller)

## Install poppler and tesseract
👉 Download Poppler:
https://github.com/oschwartz10612/poppler-windows/releases/

Download the Windows installer:
https://github.com/UB-Mannheim/tesseract/wiki


## Run or Build
Run the app: 

```
python py2md.py
```

Build the app using the following command:
```
pyinstaller --onefile --noconsole ^
--add-data "poppler;poppler" ^
--add-data "tesseract;tesseract" ^
pdf2md.py
```