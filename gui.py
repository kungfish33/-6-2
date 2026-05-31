import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, scrolledtext, ttk
from PIL import Image, ImageTk

from camera import capture_receipt_image
from chart import show_monthly_charts
from classifier import classify_store
from database import add_receipt, fetch_all_receipts, fetch_monthly_summary, initialize_db
from ocr import extract_receipt_data


class ReceiptApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("智慧收據記帳系統")
        self.root.geometry("900x650")
        self.current_image_path = ""

        initialize_db()
        self._build_ui()
        self.refresh_table()

    def _build_ui(self) -> None:
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=8, pady=8)

        self.capture_button = ttk.Button(button_frame, text="拍照", command=self.capture_image)
        self.capture_button.pack(side=tk.LEFT, padx=4)

        self.ocr_button = ttk.Button(button_frame, text="OCR辨識", command=self.perform_ocr)
        self.ocr_button.pack(side=tk.LEFT, padx=4)

        self.analysis_button = ttk.Button(button_frame, text="消費分析", command=self.show_analysis)
        self.analysis_button.pack(side=tk.LEFT, padx=4)

        self.total_label = ttk.Label(button_frame, text="本月消費總額：0.00")
        self.total_label.pack(side=tk.RIGHT, padx=8)

        receipt_frame = ttk.LabelFrame(self.root, text="收據資料顯示區")
        receipt_frame.pack(fill=tk.BOTH, expand=False, padx=8, pady=8)

        self.receipt_text = scrolledtext.ScrolledText(receipt_frame, height=10)
        self.receipt_text.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        preview_frame = ttk.Frame(receipt_frame)
        preview_frame.pack(fill=tk.X, padx=4, pady=4)

        self.preview_label = ttk.Label(preview_frame, text="收據圖片預覽", anchor="center")
        self.preview_label.pack(fill=tk.BOTH, expand=True)
        self.preview_image = None

        table_frame = ttk.LabelFrame(self.root, text="消費紀錄表格")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        columns = ("id", "store_name", "date", "amount", "category")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("id", text="#")
        self.tree.heading("store_name", text="店家名稱")
        self.tree.heading("date", text="日期")
        self.tree.heading("amount", text="金額")
        self.tree.heading("category", text="分類")
        self.tree.column("id", width=40)
        self.tree.column("store_name", width=220)
        self.tree.column("date", width=120)
        self.tree.column("amount", width=100)
        self.tree.column("category", width=100)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    def capture_image(self) -> None:
        try:
            image_path = capture_receipt_image()
            self.current_image_path = image_path
            self.receipt_text.delete("1.0", tk.END)
            self.receipt_text.insert(tk.END, f"已拍攝影像：{image_path}\n")
            self.display_image_preview(image_path)
        except Exception as exc:
            messagebox.showerror("拍照失敗", str(exc))

    def display_image_preview(self, image_path: str) -> None:
        try:
            image = Image.open(image_path)
            image.thumbnail((480, 240))
            self.preview_image = ImageTk.PhotoImage(image)
            self.preview_label.config(image=self.preview_image, text="")
        except Exception:
            self.preview_label.config(text="無法顯示圖片預覽。")

    def perform_ocr(self) -> None:
        if not self.current_image_path or not os.path.exists(self.current_image_path):
            messagebox.showwarning("請先拍照", "請先使用拍照按鈕拍攝收據，再進行 OCR 辨識。")
            return

        try:
            result = extract_receipt_data(self.current_image_path)
            category = classify_store(result["store_name"])
            add_receipt(
                store_name=result["store_name"],
                date=result["date"],
                amount=result["amount"],
                category=category,
                raw_text=result["raw_text"],
                image_path=self.current_image_path,
            )
            self.receipt_text.delete("1.0", tk.END)
            self.receipt_text.insert(tk.END, f"店家名稱：{result['store_name']}\n")
            self.receipt_text.insert(tk.END, f"日期：{result['date']}\n")
            self.receipt_text.insert(tk.END, f"消費金額：{result['amount']:.2f}\n")
            self.receipt_text.insert(tk.END, f"分類：{category}\n\n")
            self.receipt_text.insert(tk.END, f"OCR 原始內容：\n{result['raw_text']}\n")
            self.refresh_table()
            self.update_monthly_total()
        except Exception as exc:
            messagebox.showerror("OCR失敗", str(exc))

    def refresh_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = fetch_all_receipts()
        for row in rows:
            self.tree.insert(
                "",
                tk.END,
                values=(row["id"], row["store_name"], row["date"], f"{row['amount']:.2f}", row["category"]),
            )

    def update_monthly_total(self) -> None:
        now = datetime.now()
        summary = fetch_monthly_summary(now.year, now.month)
        self.total_label.config(text=f"本月消費總額：{summary['total']:.2f}")

    def show_analysis(self) -> None:
        now = datetime.now()
        summary = fetch_monthly_summary(now.year, now.month)
        if summary["total"] <= 0:
            messagebox.showinfo("消費分析", "本月尚無消費資料，請先加入收據紀錄。")
            return

        show_monthly_charts(summary["total"], summary["by_category"], now.year, now.month)


def main() -> None:
    root = tk.Tk()
    app = ReceiptApp(root)
    app.update_monthly_total()
    root.mainloop()
