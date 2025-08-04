import sys
import os
import subprocess
import shutil
from tkinter import Toplevel, Listbox, Button
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import pandas as pd
from plot_generator import generate_plot
from model_fitting import perform_linear_regression, perform_multivariate_regression
from PIL import Image, ImageTk


class SmartFitApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("©回归大师--智能数据拟合分析与趋势预测工具")
        self.geometry("1300x700")  # 固定初始窗口大小
        self.minsize(1100, 600)
        self.data = None
        self.columns = []
        self.result = None
        self.x_checkbuttons = []
        self.x_vars = []
        self.image_ref = None
        self.create_widgets()

    def create_widgets(self):
        # 顶部按钮区域
        top_frame = ttk.Frame(self)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        self.import_button = ttk.Button(top_frame, text="导入数据", command=self.import_data)
        self.import_button.pack(side=tk.LEFT, padx=5)

        self.model_type = ttk.Combobox(top_frame, values=["一元线性回归", "多元线性回归"], state="readonly", width=18)
        self.model_type.set("选择模型")
        self.model_type.pack(side=tk.LEFT, padx=5)
        self.model_type.bind("<<ComboboxSelected>>", self.enable_axis_selection)

        self.x_frame = ttk.Labelframe(top_frame, text="X列选择")
        self.x_frame.pack(side=tk.LEFT, padx=5)
        self.x_selector = ttk.Combobox(self.x_frame, state="disabled", width=20)
        self.x_selector.pack()
        self.x_selector.bind("<Button-1>", self.open_multi_selector)

        self.y_frame = ttk.Labelframe(top_frame, text="Y列选择")
        self.y_frame.pack(side=tk.LEFT, padx=5)
        self.y_selector = ttk.Combobox(self.y_frame, state="disabled", width=20)
        self.y_selector.pack()

        self.analyze_button = ttk.Button(top_frame, text="确认分析", command=self.run_analysis)
        self.analyze_button.pack(side=tk.LEFT, padx=5)

        self.model_info_btn = ttk.Button(top_frame, text="一元/多元线性回归模型介绍", command=self.show_model_info)
        self.model_info_btn.pack(side=tk.LEFT, padx=5)

        self.export_btn = ttk.Button(top_frame, text="导出数据（图像、回归方程）", command=self.export_outputs)
        self.export_btn.pack(side=tk.LEFT, padx=5)

        # 主体区域：左右均分
        main_frame = tk.PanedWindow(self, orient=tk.HORIZONTAL, sashrelief=tk.RAISED)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧区域
        left_frame = ttk.Frame(main_frame)
        self.table = ttk.Treeview(left_frame, show="headings")
        scroll_y = ttk.Scrollbar(left_frame, orient="vertical", command=self.table.yview)
        scroll_x = ttk.Scrollbar(left_frame, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.table.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        main_frame.add(left_frame)

        # 右侧区域：图像 + 方程（上下均分）
        right_frame = tk.PanedWindow(main_frame, orient=tk.VERTICAL, sashrelief=tk.RAISED)

        # 图像展示区
        self.graph_area = ttk.Label(right_frame, text="生成的线性回归图", background="lightgray", anchor="center")
        self.graph_area.pack(fill=tk.BOTH, expand=True)
        right_frame.add(self.graph_area)

        # 回归方程展示区
        self.formula_display = ScrolledText(right_frame, height=8)
        self.formula_display.insert(tk.END, "请先执行回归分析，结果与建议将在此显示")
        right_frame.add(self.formula_display)

        main_frame.add(right_frame)

        # ✅ 延迟执行上下均分设置
        def adjust_vertical_sash():
            right_height = right_frame.winfo_height()
            if right_height > 1:
                right_frame.sash_place(0, 0, right_height // 2)

        # 延迟 100ms 设置（保证 UI 完全渲染）
        self.after(100, adjust_vertical_sash)

        # ---- 设置左右均分 ----
        self.update_idletasks()
        total_width = self.winfo_width()
        main_frame.sash_place(0, total_width // 2, 0)

        # 底部验证区域
        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=5)

        self.formula_label = ttk.Label(bottom_frame, text="方程: y = aX + b")
        self.formula_label.pack(side=tk.LEFT, padx=10)

        self.x_input = ttk.Entry(bottom_frame, width=15)
        self.x_input.pack(side=tk.LEFT)
        self.x_input.insert(0, "请输入X值")

        self.verify_btn = ttk.Button(bottom_frame, text="验证方程", command=self.verify_equation)
        self.verify_btn.pack(side=tk.LEFT, padx=10)

        self.verify_result = ttk.Label(bottom_frame, text="提示验证是否正确：是/否")
        self.verify_result.pack(side=tk.RIGHT, padx=10)

    def import_data(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx"), ("Text", "*.txt")])
        if not file_path:
            return
        try:
            if file_path.endswith(".csv") or file_path.endswith(".txt"):
                try:
                    self.data = pd.read_csv(file_path, encoding="utf-8")
                except UnicodeDecodeError:
                    self.data = pd.read_csv(file_path, encoding="gbk")
            else:
                self.data = pd.read_excel(file_path)

            self.columns = list(self.data.columns)
            self.display_table()
            self.model_type.set("选择模型")
            self.x_selector.set("")
            self.x_selector.config(state="disabled")  # 等待选择模型后启用
            self.y_selector.set("")
            self.y_selector.config(state="disabled")

        except Exception as e:
            messagebox.showerror("导入失败", str(e))

    def display_table(self):
        self.table.delete(*self.table.get_children())
        self.table["columns"] = self.columns
        for col in self.columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=120, anchor="center")
        for _, row in self.data.iterrows():
            self.table.insert("", tk.END, values=list(row))

    def clear_x_checkbuttons(self):
        for cb in self.x_checkbuttons:
            cb.destroy()
        self.x_checkbuttons.clear()
        self.x_vars.clear()

    def enable_axis_selection(self, event=None):
        if not self.columns:
            return

        self.x_selector.set("")
        self.x_selector.config(state="readonly", values=self.columns)

        if self.model_type.get() == "一元线性回归":
            # 一元回归使用普通下拉
            self.x_selector.unbind("<Button-1>")
        else:
            # 多元回归弹窗选择
            self.x_selector.bind("<Button-1>", self.open_multi_selector)

        self.y_selector.set("")
        self.y_selector.config(state="readonly", values=self.columns)

    def open_multi_selector(self, event=None):
        # 仅当多元线性回归时启用多选弹窗
        if self.model_type.get() != "多元线性回归" or not self.columns:
            return

        popup = tk.Toplevel(self)
        popup.title("多选X列（多元回归）")
        popup.geometry("250x300")
        popup.grab_set()

        listbox = tk.Listbox(popup, selectmode=tk.MULTIPLE, exportselection=False)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        for col in self.columns:
            listbox.insert(tk.END, col)

        def confirm_selection():
            selections = [listbox.get(i) for i in listbox.curselection()]
            self.x_selector.set(",".join(selections))
            popup.destroy()

        ttk.Button(popup, text="确认", command=confirm_selection).pack(pady=5)

    def run_analysis(self):
        if self.model_type.get() not in ["一元线性回归", "多元线性回归"]:
            messagebox.showwarning("模型未选", "请先选择模型类型")
            return

        y_col = self.y_selector.get()
        if not y_col:
            messagebox.showwarning("列未选", "请选择 Y 列")
            return

        try:
            y_col = self.y_selector.get()
            if not y_col:
                messagebox.showwarning("错误", "请选择 Y 列（因变量）")
                return

            if self.model_type.get() == "一元线性回归":
                x_col = self.x_selector.get()
                if not x_col:
                    messagebox.showwarning("错误", "请在下拉菜单中选择一个 X 列")
                    return
                self.result = perform_linear_regression(self.data, x_col, y_col)
                img_path = generate_plot(self.data, x_col, y_col, self.result["model"])
                self.img_path = img_path  # 保存图片路径
                img = Image.open(img_path).resize((600, 400))
                photo = ImageTk.PhotoImage(img)
                self.graph_area.config(image=photo, text="")
                self.image_ref = photo  # 防止图片被垃圾回收

            else:
                selected_cols = [col.strip() for col in self.x_selector.get().split(",") if col.strip()]
                if len(selected_cols) < 1:
                    messagebox.showwarning("错误", "请至少选择一个 X 列")
                    return
                self.result = perform_multivariate_regression(self.data, selected_cols, y_col)
                self.graph_area.config(image="", text="多元回归分析已完成（多元回归分析图像不支持绘制）")

            # 更新右侧文本框显示回归方程和智能分析建议# ✅ 插入公式和智能建议
            self.formula_display.delete("1.0", tk.END)
            self.formula_display.insert(
                tk.END,
                self.result["formula"] + "\n\n【智能分析建议】\n" + self.result.get("analysis", "暂无分析建议")
            )
            # ✅ 同步更新底部公式标签
            self.formula_label.config(text="方程：" + self.result["formula"])


        except Exception as e:
            messagebox.showerror("分析失败", str(e))

    def show_model_info(self):
        popup = tk.Toplevel(self)
        popup.title("选择阅读的说明文档")
        popup.geometry("350x200")
        popup.grab_set()

        # 项目根目录
        base_dir = os.path.dirname(os.path.abspath(__file__))

        # PDF相对路径字典（推荐使用 \\ 或 /）
        pdf_files = {
            "一元线性回归方程说明.pdf": os.path.join(base_dir,"Model Introduction",
                                                     "一元线性回归方程说明.pdf"),
            "多元线性回归方程说明.pdf": os.path.join(base_dir,"Model Introduction",
                                                     "多元线性回归方程说明.pdf"),
            "线性回归分析方法说明.pdf": os.path.join(base_dir,"Model Introduction",
                                                     "线性回归分析方法说明.pdf"),
        }

        listbox = tk.Listbox(popup, height=6)
        for key in pdf_files.keys():
            listbox.insert("end", key)
        listbox.pack(padx=10, pady=10, fill="both", expand=True)

        def open_selected_pdf():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("未选择", "请选择一个文档进行阅读")
                return
            selected_name = listbox.get(selection[0])
            file_path = pdf_files[selected_name]

            try:
                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"文件不存在: {file_path}")

                # 打开PDF
                if os.name == 'nt':
                    os.startfile(file_path)
                elif sys.platform == 'darwin':
                    subprocess.run(['open', file_path])
                else:
                    subprocess.run(['xdg-open', file_path])
            except Exception as e:
                messagebox.showerror("打开失败", f"无法打开文件: {file_path}\n\n错误信息: {e}")
            popup.destroy()

        tk.Button(popup, text="打开文档", command=open_selected_pdf).pack(pady=5)

    def export_outputs(self):
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            export_dir = os.path.join(base_dir, "export")
            os.makedirs(export_dir, exist_ok=True)
            # 导出回归方程
            formula_path = os.path.join(export_dir, "回归方程.txt")
            with open(formula_path, "w", encoding="utf-8") as f:
                f.write(self.formula_display.get("1.0", tk.END))
            # 如果有生成图像则导出
            if hasattr(self, 'img_path') and os.path.exists(self.img_path):
                shutil.copy(self.img_path, os.path.join(export_dir, "回归图.png"))

            messagebox.showinfo("导出成功", f"图片和回归方程已导出至：\n{export_dir}")
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    def verify_equation(self):
        if not self.result:
            self.verify_result.config(text="提示验证：未分析")
            return

        x_str = self.x_input.get().strip()
        try:
            x_val = float(x_str)
            if "a" in self.result and "b" in self.result:
                a, b = self.result["a"], self.result["b"]
                y_pred = a * x_val + b
                self.verify_result.config(text=f"提示验证：y = {a:.2f}x + {b:.2f}，x={x_val} 得 y={y_pred:.2f}")
            else:
                self.verify_result.config(text="多元回归暂不支持公式验证")
        except:
            self.verify_result.config(text="提示验证：输入X值无效")
