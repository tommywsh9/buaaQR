import tkinter as tk
from tkinter import ttk
import time
import qrcode
from PIL import Image, ImageTk
# 导入 URL 解析模块
import urllib.parse

# --- 核心逻辑函数 (已更新) ---
def generate_and_display_qr():
    """
    当点击“生成”按钮时调用的函数
    (自动查找和替换 'timestamp' 参数)
    """
    try:
        # 1. 获取输入框中的完整 URL
        original_url = url_entry.get()
        
        if not original_url:
            status_var.set("错误：请输入完整的网址")
            return

        # 2. 解析 URL
        parsed_url = urllib.parse.urlparse(original_url)
        
        # 3. 解析查询参数 (query)
        query_params = urllib.parse.parse_qs(parsed_url.query)

        # 4. 检查 'timestamp' 参数是否存在
        if 'timestamp' not in query_params:
            status_var.set("错误：URL中未找到 'timestamp=' 参数")
            # 清理旧结果
            qr_label.config(image=None)
            qr_label.image = None
            result_url_entry.config(state='normal')
            result_url_entry.delete(0, tk.END)
            result_url_entry.config(state='readonly')
            return

        # -----------------------------------------------------
        # 5. 【重要改动】获取当前 13 位毫秒时间戳，并增加 2000 毫秒 (2秒)
        current_timestamp_ms = int(time.time() * 1000) + 2000
        # -----------------------------------------------------

        # 6. 更新字典中的时间戳值
        query_params['timestamp'] = [str(current_timestamp_ms)]

        # 7. 将字典重新编码为查询字符串
        new_query_string = urllib.parse.urlencode(query_params, doseq=True)

        # 8. 使用新查询字符串重新组装完整的 URL
        modified_url = urllib.parse.urlunparse((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            parsed_url.params,
            new_query_string,  # <-- 替换为新的查询字符串
            parsed_url.fragment
        ))

        # --- 以下部分与之前相同 ---

        # 9. 更新“生成的URL”文本框
        result_url_entry.config(state='normal')
        result_url_entry.delete(0, tk.END)
        result_url_entry.insert(0, modified_url)
        result_url_entry.config(state='readonly')

        # 10. 在内存中生成二维码图像
        img = qrcode.make(modified_url)
        img = img.resize((300, 300), Image.Resampling.LANCZOS)

        # 11. 将 PIL 图像转换为 Tkinter 兼容的图像
        tk_image = ImageTk.PhotoImage(img)

        # 12. 在 Label 控件中显示图像
        qr_label.config(image=tk_image)
        qr_label.image = tk_image

        # 13. 更新状态栏
        status_var.set("生成成功！(已增加 2s 延迟)")

    except Exception as e:
        status_var.set(f"发生错误: {e}")
        qr_label.config(image=None)
        qr_label.image = None


# --- 1. 创建主窗口 ---
root = tk.Tk()
root.title("动态时间戳二维码生成器 (buaaQR - 自动版)")
root.geometry("450x600")
root.resizable(False, False)

# --- 2. 使用 ttk.Frame 创建一个主容器 ---
main_frame = ttk.Frame(root, padding="15 15 15 15")
main_frame.pack(fill=tk.BOTH, expand=True)

# --- 3. 创建界面控件 (已更新提示文本) ---

# 提示标签 (已修改)
instruction_label = ttk.Label(main_frame, text="请粘贴包含 'timestamp=' 参数的完整网址:")
instruction_label.pack(pady=5, anchor='w')

# URL 输入框 (已修改示例)
url_entry = ttk.Entry(main_frame, width=50, font=("Arial", 11))
url_entry.pack(fill=tk.X, pady=5)
# 插入一个示例
url_entry.insert(0, "http://iclass.buaa.edu.cn/...&timestamp=1760594650097")

# “生成”按钮
generate_button = ttk.Button(main_frame, text="生成二维码", command=generate_and_display_qr)
generate_button.pack(pady=10)

# “生成的URL” 标签
result_url_label = ttk.Label(main_frame, text="生成的 URL (可复制):")
result_url_label.pack(pady=5, anchor='w')

# “生成的URL” 显示框
result_url_entry = ttk.Entry(main_frame, width=50, state='readonly', font=("Courier", 10))
result_url_entry.pack(fill=tk.X, pady=5)

# 用于显示二维码图像的 Label
qr_label = ttk.Label(main_frame)
qr_label.pack(pady=20)

# 状态栏标签
status_var = tk.StringVar()
status_label = ttk.Label(main_frame, textvariable=status_var, foreground="gray")
status_label.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
status_var.set("准备就绪...")

# --- 4. 启动 Tkinter 事件循环 ---
root.mainloop()