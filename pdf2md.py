import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from pdfminer.high_level import extract_text
from pdf2image import convert_from_path
from PIL import Image
import pytesseract


def get_base_dir():
    """Return base directory (handles PyInstaller _MEIPASS)."""
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


# Paths for bundled binaries
BASE_DIR = get_base_dir()
POPPLER_PATH = os.path.join(BASE_DIR, "poppler", "Library", "bin")
TESSERACT_PATH = os.path.join(BASE_DIR, "tesseract", "tesseract.exe")

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def extract_text_to_markdown(pdf_path, output_md, progress_var, progress_bar):
    """Extract text from a PDF (normal or scanned) and save to Markdown."""
    try:
        progress_var.set(10)
        progress_bar.update()

        # Step 1: try normal text extraction
        text = extract_text(pdf_path)

        # If no text found → try OCR
        if not text.strip():
            progress_var.set(20)
            progress_bar.update()

            pages = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
            num_pages = len(pages)
            text_list = []

            for i, page in enumerate(pages):
                ocr_text = pytesseract.image_to_string(page)
                text_list.append(ocr_text)
                # Update progress bar
                progress_var.set(20 + int((i + 1) / num_pages * 80))
                progress_bar.update()

            text = "\n".join(text_list)
        else:
            progress_var.set(80)
            progress_bar.update()

        # Step 2: write Markdown file
        md_content = "# Extracted PDF Content\n\n" + text

        with open(output_md, "w", encoding="utf-8") as f:
            f.write(md_content)

        progress_var.set(100)
        progress_bar.update()

        messagebox.showinfo("✅ Success", f"Text extracted and saved to:\n{output_md}")
    except Exception as e:
        messagebox.showerror("❌ Error", f"Failed to process PDF:\n{e}")
        progress_var.set(0)
        progress_bar.update()


def select_pdf():
    pdf_path = filedialog.askopenfilename(
        title="Select PDF File",
        filetypes=[("PDF files", "*.pdf")]
    )
    if pdf_path:
        entry_pdf.delete(0, tk.END)
        entry_pdf.insert(0, pdf_path)


def convert_pdf():
    pdf_path = entry_pdf.get()
    if not pdf_path or not os.path.exists(pdf_path):
        messagebox.showwarning("⚠️ Warning", "Please select a valid PDF file.")
        return

    output_md = os.path.splitext(pdf_path)[0] + ".md"

    progress_var.set(0)
    progress_bar.update()

    root.after(100, extract_text_to_markdown, pdf_path, output_md, progress_var, progress_bar)


# ---------- GUI ----------
root = tk.Tk()
root.title("PDF → Markdown Converter")
root.geometry("500x220")
root.resizable(False, False)

frame = ttk.Frame(root, padding=20)
frame.pack(fill=tk.BOTH, expand=True)

# Input field
ttk.Label(frame, text="Select PDF File:").pack(anchor="w")
entry_pdf = ttk.Entry(frame, width=60)
entry_pdf.pack(fill=tk.X, pady=5)

ttk.Button(frame, text="Browse", command=select_pdf).pack(pady=5)

# Progress bar
progress_var = tk.IntVar()
progress_bar = ttk.Progressbar(frame, maximum=100, variable=progress_var)
progress_bar.pack(fill=tk.X, pady=10)

# Convert button
ttk.Button(frame, text="Convert to Markdown", command=convert_pdf).pack(pady=10)

# Info label
ttk.Label(frame, text="Supports both text and scanned PDFs").pack(pady=5)

root.mainloop()
