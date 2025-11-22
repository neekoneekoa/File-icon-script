import os
import sys
import random
import winreg
import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import uuid
import ctypes
import platform
import subprocess  # 添加subprocess导入

# 获取Windows版本信息
def get_windows_version():
    """获取当前Windows版本信息"""
    try:
        # 获取系统信息
        version = platform.version()
        build = platform.win32_ver()[1] if hasattr(platform, 'win32_ver') else "未知"
        is_64bit = platform.machine().endswith('64')
        
        # 尝试识别Windows版本名称
        if int(build) >= 22000:
            version_name = "Windows 11"
        elif int(build) >= 10240:
            version_name = "Windows 10"
        elif int(build) >= 9600:
            version_name = "Windows 8.1"
        elif int(build) >= 9200:
            version_name = "Windows 8"
        elif int(build) >= 6000:
            version_name = "Windows Vista/7"
        else:
            version_name = "Windows XP或更早"
        
        return {
            "version": version,
            "build": build,
            "version_name": version_name,
            "is_64bit": is_64bit
        }
    except:
        return {"version_name": "未知Windows版本"}

# 规范化路径
def normalize_path(path):
    """规范化Windows路径，确保使用正确的分隔符"""
    if not path:
        return path
    # 处理UNC路径
    if path.startswith('\\'):
        return path
    # 替换斜杠并确保使用双反斜杠
    path = path.replace('/', '\\')
    # 移除多余的反斜杠
    while '\\\\' in path:
        path = path.replace('\\\\', '\\')
    return path

def generate_random_color():
    """生成随机颜色"""
    return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))

def generate_glow_text_image(text, size=(256, 256)):
    """生成带光晕效果的文字图像"""
    try:
        # 文字自动分行处理
        contains_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)
        
        lines = []
        if contains_chinese:
            # 中文文本自动分行，两个字的文本不换行
            if len(text) > 2:  # 只有3个或更多字才换行
                first_line_length = (len(text) + 1) // 2  # 向上取整，确保分配合理
                lines = [text[:first_line_length], text[first_line_length:]]
            else:
                lines = [text]
        else:
            if len(text) >= 3:  # 三个字母开始换行
                first_line_length = len(text) // 2
                lines = [text[:first_line_length], text[first_line_length:]]
            else:
                lines = [text]
        
        # 创建透明背景图像
        image = Image.new('RGBA', size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(image)
        
        # 尝试加载字体
        font_path = None
        font_paths = [
            r"C:\Windows\Fonts\simhei.ttf",      # 黑体
            r"C:\Windows\Fonts\msyh.ttc",       # 微软雅黑
            r"C:\Windows\Fonts\simsun.ttc",     # 宋体
            r"C:\Windows\Fonts\simkai.ttf",     # 楷体
            r"C:\Windows\Fonts\arial.ttf"       # Arial作为后备
        ]
        
        for path in font_paths:
            if os.path.exists(path):
                font_path = path
                break
        
        # 根据行数调整字体大小，增大比例使文字更清晰
        if font_path:
            # 基础字体大小计算
            base_font_size = min(size[0], size[1])
            
            # 根据行数和文本长度动态调整字体大小
            total_chars = len(''.join(lines))
            line_count = len(lines)
            # 重新检查是否包含中文，确保变量在使用前已定义
            contains_chinese = any('\u4e00' <= char <= '\u9fff' for char in text)
            
            # 动态调整系数，文本越长，系数越小，保证文字能完整显示
            if line_count > 1:
                # 多行文本，确保文字能完全显示
                # 对于中文多行文本，使用更合适的系数
                if contains_chinese:
                    # 中文多行文本，使用更保守的系数确保完全显示
                    if len(lines) == 2:
                        # 特殊处理多行中文文本
                        first_line_length = len(lines[0])
                        second_line_length = len(lines[1])
                        
                        # 根据每行的字数设置不同的字体大小
                        # 对于6字情况（两行各3字），保持字体大小相同
                        if total_chars == 6 and first_line_length == 3 and second_line_length == 3:
                            # 6字情况，两行各3字，字体大小相同
                            first_line_font_size = base_font_size // 3.2
                            second_line_font_size = first_line_font_size
                        else:
                            # 其他情况
                            # 第一行字体可以略大一些
                            if first_line_length >= 3:  # 第一行有3个或更多字
                                first_line_font_size = base_font_size // 3.2  # 略大的字体
                            else:
                                first_line_font_size = base_font_size // 2.3
                            
                            # 第二行根据字数调整
                            if second_line_length <= 2:
                                second_line_font_size = base_font_size // 2.2
                            else:
                                second_line_font_size = base_font_size // 2.8
                        
                        # 设置一个默认字体大小
                        font_size = second_line_font_size
                    else:
                        # 多行但不是两行的情况，使用更保守的系数
                        dynamic_factor = 3.0  # 增大系数，减小字体大小
                        font_size = base_font_size // dynamic_factor
                else:
                    # 英文文本增大字体大小，使其刚好到达边缘但不超过
                    # 使用更小的系数来增大字体
                    dynamic_factor = 1.8 - min(0.4, total_chars * 0.01)
                    font_size = base_font_size // dynamic_factor
            else:
                  # 单行文本，根据字符数和语言类型动态调整
                  if contains_chinese:
                      # 中文单行文本保留原有逻辑
                      if total_chars <= 2:
                          font_size = base_font_size // 2.2
                      elif total_chars <= 4:
                          font_size = base_font_size // 1.8
                      else:
                          font_size = base_font_size // 2.0
                  else:
                      # 英文单行文本增大字体，使其刚好到达边缘
                      # 根据字符数微调，但整体使用较小的系数
                      if total_chars <= 2:
                          font_size = base_font_size // 1.2  # 非常小的系数，字体更大
                      elif total_chars <= 4:
                          font_size = base_font_size // 1.3
                      else:
                          font_size = base_font_size // 1.4
            
            # 确保字体大小在合理范围内
            if 'first_line_font_size' in locals() and 'second_line_font_size' in locals():
                # 处理五个字的特殊情况，为每行单独设置字体
                first_line_font_size = max(int(first_line_font_size), 15)  # 最小15像素
                first_line_font_size = min(first_line_font_size, int(base_font_size * 0.7))  # 最大不超过图标大小的70%
                second_line_font_size = max(int(second_line_font_size), 15)  # 最小15像素
                second_line_font_size = min(second_line_font_size, int(base_font_size * 0.7))  # 最大不超过图标大小的70%
                # 为每行创建不同的字体
                try:
                    first_line_font = ImageFont.truetype(font_path, first_line_font_size)
                    second_line_font = ImageFont.truetype(font_path, second_line_font_size)
                    # 暂时使用第二行字体作为默认字体
                    font = second_line_font
                except:
                    # 如果出错，回退到默认字体设置
                    font = ImageFont.truetype(font_path)
                    first_line_font = font
                    second_line_font = font
            else:
                # 普通情况，使用统一字体大小
                font_size = max(int(font_size), 15)  # 最小15像素
                font_size = min(font_size, int(base_font_size * 0.7))  # 最大不超过图标大小的70%
                try:
                    font = ImageFont.truetype(font_path, font_size)
                except:
                    font = ImageFont.truetype(font_path)
        else:
            font = ImageFont.load_default()
        
        # 生成随机文字颜色，但确保亮度较高，使文字更清晰
        text_color = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))
        
        # 生成另一个随机颜色作为渐变目标，确保与文字颜色有足够对比度
        gradient_color = (random.randint(50, 200), random.randint(50, 200), random.randint(50, 200))
        # 确保两种颜色有明显区别
        while abs(text_color[0] - gradient_color[0]) + abs(text_color[1] - gradient_color[1]) + abs(text_color[2] - gradient_color[2]) < 150:
            gradient_color = (random.randint(50, 200), random.randint(50, 200), random.randint(50, 200))
        
        # 计算文字尺寸和位置
        line_heights = []
        total_text_width = 0
        line_bboxes = []
        line_fonts = []  # 存储每行使用的字体
        
        for i, line in enumerate(lines):
            # 确定当前行使用的字体
            if 'first_line_font' in locals() and 'second_line_font' in locals():
                if i == 0:
                    current_font = first_line_font
                else:
                    current_font = second_line_font
            else:
                current_font = font
            
            line_fonts.append(current_font)
            
            try:
                bbox = draw.textbbox((0, 0), line, font=current_font)
                line_width = bbox[2] - bbox[0]
                line_height = bbox[3] - bbox[1]
                line_bboxes.append(bbox)
            except AttributeError:
                line_width, line_height = draw.textsize(line, font=current_font)
                line_bboxes.append((0, 0, line_width, line_height))
            line_heights.append(line_height)
            total_text_width = max(total_text_width, line_width)
        
        # 减少行间距，让文字更紧凑
        total_text_height = sum(line_heights) + (len(lines) - 1) * 5
        
        # 计算起始位置，减少边距，让文字几乎铺满图标，并向上移动一点
        margin = 10  # 设置小边距
        start_x = max(margin, (size[0] - total_text_width) // 2)
        # 向上移动15%，使文字更居中
        vertical_offset = int(size[1] * 0.15)
        start_y = max(margin, (size[1] - total_text_height) // 2 - vertical_offset)
        
        # 创建临时图像用于生成文字轮廓和渐变背景
        temp_image = Image.new('RGBA', size, (255, 255, 255, 0))
        temp_draw = ImageDraw.Draw(temp_image)
        
        # 绘制多行文字到临时图像（用于后续的渐变效果）
        current_y = start_y
        text_positions = []
        
        for i, line in enumerate(lines):
            bbox = line_bboxes[i]
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            line_x = (size[0] - line_width) // 2
            
            # 保存文字位置
            text_positions.append((line_x, current_y))
            
            # 确定当前行使用的字体
            current_font = line_fonts[i] if i < len(line_fonts) else font
            
            # 在临时图像上绘制白色文字（用于生成光晕）
            temp_draw.text((line_x, current_y), line, font=current_font, fill=(255, 255, 255, 255))
            
            current_y += line_height + 10
        
        # 添加高斯模糊以创建光晕效果，增加模糊半径使光晕更明显
        blurred_image = temp_image.filter(ImageFilter.GaussianBlur(radius=15))
        
        # 在模糊图像上创建渐变色效果
        gradient_draw = ImageDraw.Draw(blurred_image)
        
        # 计算模糊区域的边界
        bbox = blurred_image.getbbox()
        if bbox:
            # 扩展边界以创建更好的渐变效果
            expand_size = 20
            x1 = max(0, bbox[0] - expand_size)
            y1 = max(0, bbox[1] - expand_size)
            x2 = min(size[0], bbox[2] + expand_size)
            y2 = min(size[1], bbox[3] + expand_size)
            
            # 计算渐变区域的尺寸
            width = x2 - x1
            height = y2 - y1
            
            # 创建渐变背景
            for i in range(width):
                for j in range(height):
                    # 计算到中心的距离作为渐变因子
                    center_x = x1 + width // 2
                    center_y = y1 + height // 2
                    distance = ((i - width // 2) ** 2 + (j - height // 2) ** 2) ** 0.5
                    max_distance = (width ** 2 + height ** 2) ** 0.5 / 2
                    opacity = int(255 * (1 - min(distance / max_distance, 1)))
                    
                    # 计算当前位置的颜色（文字颜色到渐变颜色的过渡）
                    # 调整渐变比例，使光晕效果更明显
                    gradient_ratio = min(distance / max_distance, 1)
                    r = int(text_color[0] * (1 - gradient_ratio) + gradient_color[0] * gradient_ratio)
                    g = int(text_color[1] * (1 - gradient_ratio) + gradient_color[1] * gradient_ratio)
                    b = int(text_color[2] * (1 - gradient_ratio) + gradient_color[2] * gradient_ratio)
                    
                    # 增强透明度变化，使渐变更明显
                    # 靠近中心的光晕保持较高透明度，外围逐渐降低
                    enhanced_opacity = int(255 * (1 - min(gradient_ratio ** 0.8, 1)))  # 使用幂函数调整透明度曲线
                    
                    # 更新模糊图像的像素颜色
                    try:
                        # 只在原模糊区域有颜色的地方应用渐变
                        pixel = blurred_image.getpixel((x1 + i, y1 + j))
                        if pixel[3] > 0:
                            # 使用更高的透明度值，使光晕更明显
                            gradient_draw.point((x1 + i, y1 + j), fill=(r, g, b, min(pixel[3], enhanced_opacity)))
                    except IndexError:
                        pass
        
        # 将渐变光晕背景复制到主图像
        image.paste(blurred_image, (0, 0), blurred_image)
        
        # 在主图像上绘制文字（使用随机颜色）
        final_draw = ImageDraw.Draw(image)
        
        # 添加文字阴影以增强可读性
        shadow_offset = (2, 2)
        shadow_color = (0, 0, 0, 150)  # 半透明黑色阴影
        
        # 重新计算文字位置并绘制，使用紧凑布局
        current_y = start_y
        for i, line in enumerate(lines):
            bbox = line_bboxes[i]
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            # 使用与前面相同的位置计算，确保文字居中且边距小
            line_x = max(margin, (size[0] - line_width) // 2)
            
            # 确定当前行使用的字体
            current_font = line_fonts[i] if i < len(line_fonts) else font
            
            # 绘制阴影
            final_draw.text((line_x + shadow_offset[0], current_y + shadow_offset[1]), 
                          line, font=current_font, fill=shadow_color)
            
            # 绘制文字（使用随机颜色）
            final_draw.text((line_x, current_y), line, font=current_font, fill=text_color)
            
            # 使用更小的行间距
            current_y += line_height + 5
        
        # 确保背景是透明的，只保留文字和渐变光晕
        return image
    except Exception as e:
        print(f"生成图像失败: {e}")
        # 返回一个简单的备用图像
        fallback_image = Image.new('RGBA', size, (255, 0, 0, 255))  # 红色背景
        fallback_draw = ImageDraw.Draw(fallback_image)
        try:
            fallback_draw.text((10, 10), "Error", fill=(255, 255, 255))
        except:
            pass
        return fallback_image

def set_folder_icon(folder_path, icon_path):
    """设置文件夹图标"""
    try:
        # 规范化路径
        folder_path = normalize_path(folder_path)
        icon_path = normalize_path(icon_path)
        
        # 验证路径存在
        if not os.path.isdir(folder_path):
            print(f"错误：文件夹不存在 - {folder_path}")
            return False
        
        if not os.path.isfile(icon_path):
            print(f"错误：图标文件不存在 - {icon_path}")
            return False
        
        # 获取Windows版本
        win_version = get_windows_version()
        print(f"在 {win_version} 上设置文件夹图标")
        
        # 计算相对路径
        icon_filename = os.path.basename(icon_path)
        rel_icon_path = f".\\{icon_filename}"
        
        # 确保我们使用ctypes
        import ctypes  # 确保在函数内重新导入，避免作用域问题
        
        # 删除现有的desktop.ini文件（如果存在），避免冲突
        desktop_ini_path = os.path.join(folder_path, "desktop.ini")
        if os.path.exists(desktop_ini_path):
            try:
                os.remove(desktop_ini_path)
                print(f"已删除现有的desktop.ini文件")
            except Exception as e:
                print(f"删除现有desktop.ini失败: {e}")
        
        # 创建desktop.ini文件，使用多种编码尝试
        encoding_success = False
        for encoding in ['utf-16', 'utf-8', 'gbk', 'cp1252']:
            try:
                with open(desktop_ini_path, 'w', encoding=encoding) as f:
                    f.write("[.ShellClassInfo]\n")
                    f.write(f"IconResource={rel_icon_path},0\n")
                    f.write(f"IconFile={rel_icon_path}\n")
                    f.write("IconIndex=0\n")
                    
                    # 添加额外配置以提高兼容性
                    f.write("[ViewState]\n")
                    f.write("Mode=\n")
                    f.write("Vid=\n")
                    f.write("FolderType=Generic\n")
                print(f"成功使用{encoding}编码创建desktop.ini文件: {desktop_ini_path}")
                encoding_success = True
                break
            except Exception as e:
                print(f"使用{encoding}编码创建desktop.ini失败: {e}")
                continue
        
        if not encoding_success:
            print("所有编码尝试都失败了")
            return False
        
        # 使用attrib命令设置文件属性（第一种方法）
        try:
            cmd = f"attrib +s +h " + f'"{desktop_ini_path}"'
            subprocess.run(cmd, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(f"成功使用attrib命令设置desktop.ini为系统隐藏文件")
        except Exception as e:
            print(f"使用attrib命令设置desktop.ini属性失败: {e}")
        
        # 使用ctypes设置文件属性（第二种方法作为回退）
        try:
            FILE_ATTRIBUTE_HIDDEN = 0x02
            FILE_ATTRIBUTE_SYSTEM = 0x04
            ctypes.windll.kernel32.SetFileAttributesW(desktop_ini_path, FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM)
            print("成功使用ctypes设置desktop.ini为系统隐藏文件")
        except Exception as e:
            print(f"使用ctypes设置desktop.ini属性失败: {e}")
        
        # 设置文件夹为系统文件夹
        try:
            cmd = f"attrib +s " + f'"{folder_path}"'
            subprocess.run(cmd, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(f"成功使用attrib命令设置文件夹为系统文件夹")
        except Exception as e:
            print(f"使用attrib命令设置文件夹属性失败: {e}")
        
        # 使用ctypes设置文件夹属性
        try:
            FILE_ATTRIBUTE_SYSTEM = 0x04
            ctypes.windll.kernel32.SetFileAttributesW(folder_path, FILE_ATTRIBUTE_SYSTEM)
            print("成功使用ctypes设置文件夹为系统文件夹")
        except Exception as e:
            print(f"使用ctypes设置文件夹属性失败: {e}")
        
        # 刷新资源管理器（多阶段尝试）
        refresh_success = False
        
        # 尝试方法1：SHChangeNotify (Windows 10/11 有效)
        try:
            import ctypes  # 再次确保在函数内可用
            SHCNE_ASSOCCHANGED = 0x8000000
            SHCNF_IDLIST = 0
            ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, SHCNF_IDLIST, None, None)
            print("成功使用SHChangeNotify刷新资源管理器")
            refresh_success = True
        except Exception as e:
            print(f"使用SHChangeNotify刷新失败: {e}")
        
        # 如果方法1失败，尝试方法2：发送广播消息
        if not refresh_success:
            try:
                import ctypes  # 再次确保在函数内可用
                HWND_BROADCAST = 0xFFFF
                WM_SETTINGCHANGE = 0x001A
                SMTO_ABORTIFHUNG = 0x0002
                ctypes.windll.user32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", SMTO_ABORTIFHUNG, 5000, None)
                print("成功发送广播消息刷新资源管理器")
                refresh_success = True
            except Exception as e:
                print(f"发送广播消息失败: {e}")
        
        # 如果在Windows 10/11上，尝试重启explorer.exe作为最后的手段
        if not refresh_success and ("10" in win_version or "11" in win_version):
            try:
                # 先终止explorer.exe
                subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], check=True)
                # 然后重启explorer.exe
                subprocess.Popen("explorer.exe")
                print("成功重启explorer.exe以刷新资源管理器")
                refresh_success = True
            except Exception as e:
                print(f"重启explorer.exe失败: {e}")
        
        if not refresh_success:
            print("警告：所有刷新方法都失败了，您可能需要手动刷新文件资源管理器")
        
        return True
    except Exception as e:
        print(f"设置文件夹图标失败: {type(e).__name__}: {e}")
        return False

def process_folder(folder_path):
    """处理文件夹，生成并设置图标"""
    # 创建Tkinter根窗口但隐藏它
    root = tk.Tk()
    root.withdraw()
    
    try:
        # 使用规范化的路径
        folder_path = normalize_path(folder_path)
        
        # 获取Windows版本信息
        win_info = get_windows_version()
        
        # 根据Windows版本调整UI字体和风格
        if win_info['version_name'] in ['Windows 11', 'Windows 10']:
            # Windows 10/11使用更现代的UI设置
            root.option_add("*Font", "微软雅黑 10")
        else:
            # 旧版本Windows使用更兼容的设置
            root.option_add("*Font", "宋体 9")
        
        # 验证文件夹路径
        if not os.path.isdir(folder_path):
            messagebox.showerror("错误", f"无效的文件夹路径: {folder_path}")
            return
        
        # 检查文件夹是否可写
        test_file = os.path.join(folder_path, "__test_write_access.tmp")
        try:
            with open(test_file, "w") as f:
                f.write("test")
            os.remove(test_file)
        except Exception as e:
            messagebox.showerror("权限错误", f"无法写入到文件夹: {e}\n\n请检查您是否有足够的权限访问此文件夹。")
            return
        
        # 获取用户输入的文字
        text = simpledialog.askstring(
            "输入文字", 
            "请输入要显示在图标上的文字（几个字母或中文）:\n提示：建议输入1-4个字符以获得最佳效果",
            parent=root
        )
        
        if text is None:  # 用户点击了取消
            return
        
        if not text or not text.strip():
            messagebox.showinfo("提示", "请输入有效的文字！")
            return
        
        text = text.strip()
        
        # 限制文字长度
        max_length = 10
        if len(text) > max_length:
            text = text[:max_length]
            messagebox.showinfo("提示", f"文字过长，已自动截断为 {max_length} 个字符。")
        
        # 显示处理中的提示
        processing_window = tk.Toplevel(root)
        processing_window.title("处理中")
        
        # 适配不同分辨率
        try:
            # 获取屏幕分辨率
            screen_width = root.winfo_screenwidth()
            screen_height = root.winfo_screenheight()
            
            # 根据屏幕分辨率调整窗口大小和位置
            window_width = min(350, screen_width // 3)
            window_height = min(120, screen_height // 8)
            x_pos = (screen_width - window_width) // 2
            y_pos = (screen_height - window_height) // 2
            
            processing_window.geometry(f"{window_width}x{window_height}+{x_pos}+{y_pos}")
        except:
            # 回退到默认大小
            processing_window.geometry("300x100")
        
        processing_window.transient(root)
        processing_window.grab_set()
        
        # 根据Windows版本设置不同的提示文本
        if win_info['version_name'] in ['Windows 11', 'Windows 10']:
            status_text = "正在生成图标...请稍候"
        else:
            status_text = "正在生成图标...这可能需要几秒钟"
        
        label = tk.Label(processing_window, text=status_text)
        label.pack(pady=20)
        
        # 强制更新界面
        processing_window.update()
        
        try:
            # 生成图标
            print(f"开始为文字 '{text}' 生成图标")
            image = generate_glow_text_image(text)
            
            # 保存图标到文件夹，使用ZZZZZZ开头，如果有重复则追加数字
            base_name = "ZZZZZZ"
            counter = 1
            icon_filename = f"{base_name}.ico"
            icon_path = os.path.join(folder_path, icon_filename)
            
            # 检查文件是否存在，如果存在则追加数字
            while os.path.exists(icon_path):
                icon_filename = f"{base_name}{counter}.ico"
                icon_path = os.path.join(folder_path, icon_filename)
                counter += 1
            
            # 保存为PNG然后转换为ICO
            temp_png = icon_path + '.png'
            image.save(temp_png, format='PNG')
            print(f"保存临时PNG文件: {temp_png}")
            
            # 使用PIL的ICO保存功能，适配不同PIL版本
            img = Image.open(temp_png)
            
            # 尝试不同的保存方式，适配不同PIL版本
            try:
                # 尝试保存多尺寸ICO
                img.save(icon_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
                print(f"保存多尺寸ICO文件: {icon_path}")
            except Exception as e:
                print(f"保存多尺寸ICO失败: {e}")
                # 回退到保存单尺寸ICO
                img.save(icon_path, format='ICO')
                print(f"保存单尺寸ICO文件: {icon_path}")
            
            # 删除临时PNG文件
            try:
                os.remove(temp_png)
                print("删除临时PNG文件")
            except Exception as e:
                print(f"无法删除临时PNG文件: {e}，但不影响功能")
            
            # 设置文件夹图标
            set_folder_icon(folder_path, icon_path)
            
            # 销毁处理窗口
            processing_window.destroy()
            
            # 显示成功信息，包含Windows版本特定的提示
            success_message = f"文件夹图标已成功设置！\n\n"
            success_message += f"图标文件保存在:\n{icon_path}\n\n"
            success_message += f"提示：\n"
            
            # 根据Windows版本添加不同的提示
            if win_info['version_name'] == 'Windows 11':
                success_message += f"1. Windows 11可能需要稍等片刻才能显示新图标\n"
                success_message += f"2. 您可以右键点击文件夹，选择'查看'，然后切换'小图标'到'中等图标'来强制刷新\n"
            elif win_info['version_name'] == 'Windows 10':
                success_message += f"1. 如果图标没有立即显示，请按F5刷新资源管理器\n"
            else:
                success_message += f"1. 在较旧的Windows版本上，可能需要重启资源管理器才能看到图标\n"
                success_message += f"2. 您可以尝试注销并重新登录来刷新图标缓存\n"
            
            success_message += f"3. 如需恢复默认图标，删除文件夹中的desktop.ini和图标文件\n"
            success_message += f"4. 更改文件夹的内容可以刷新图标"
            
            messagebox.showinfo("成功", success_message)
            
        except Exception as e:
            processing_window.destroy()
            error_msg = f"设置图标时出错:\n\n错误类型: {type(e).__name__}\n\n详细信息: {str(e)}"
            print(error_msg)
            messagebox.showerror("错误", f"设置图标时出错:\n\n{str(e)}")
            
    except Exception as e:
        print(f"处理文件夹时发生意外错误: {e}")
        messagebox.showerror("错误", f"发生意外错误:\n{str(e)}")
    finally:
        root.destroy()

def add_context_menu():
    """添加右键菜单"""
    try:
        # 获取当前脚本路径
        script_path = os.path.abspath(sys.argv[0])
        
        # 获取Python解释器的完整路径
        python_exe = os.path.abspath(sys.executable)
        
        # 添加到文件夹右键菜单
        key_path = r"Software\Classes\Directory\shell\FolderIconChanger"  # 使用原始字符串避免转义问题
        command_path = key_path + r"\command"  # 使用原始字符串
        
        # 先尝试删除已存在的项，避免冲突
        try:
            command_path = key_path + r"\command"  # 使用原始字符串避免转义问题
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, command_path)
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, key_path)
        except:
            pass
        
        # 创建新的菜单项
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, key_path) as key:
            # 设置菜单名称，添加(&Q)来指定快捷键为Q
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "切换文件夹图标(&Q)")
            # 添加图标（可选）
            try:
                # 可以添加一个简单的图标，使用系统默认图标
                winreg.SetValueEx(key, "Icon", 0, winreg.REG_SZ, f'"{python_exe}",0')
            except:
                pass
            # 添加Position值以确保菜单位置合理（可选）
            try:
                winreg.SetValueEx(key, "Position", 0, winreg.REG_SZ, "Top")
            except:
                pass
        
        # 设置命令，使用完整的Python解释器路径
        command_path = key_path + r"\command"  # 使用原始字符串避免转义问题
        with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, command_path) as key:
            # 使用""%V""确保路径中的空格被正确处理
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, f'"{python_exe}" "{script_path}" ""%V""')
        
        return True
    except Exception as e:
        print(f"添加右键菜单失败: {type(e).__name__}: {e}")
        return False

def remove_context_menu():
    """移除右键菜单"""
    try:
        # 按顺序删除注册表项
        success = False
        
        # 删除命令项
        command_path = r"Software\Classes\Directory\shell\FolderIconChanger\command"  # 与add_context_menu保持一致
        try:
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, command_path)
            success = True
        except Exception as e:
            print(f"删除命令项失败: {e}")
        
        # 删除菜单项
        menu_path = r"Software\Classes\Directory\shell\FolderIconChanger"  # 与add_context_menu保持一致
        try:
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, menu_path)
            success = True
        except Exception as e:
            print(f"删除菜单项失败: {e}")
        
        return success
    except Exception as e:
        print(f"移除右键菜单失败: {type(e).__name__}: {e}")
        return False

def is_admin():
    """检查当前进程是否以管理员权限运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False

def run_as_admin():
    """以管理员权限重新运行当前脚本"""
    script_path = os.path.abspath(sys.argv[0])
    # 使用ShellExecute以管理员权限重新启动
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, f'"{script_path}"', None, 1
    )
    sys.exit()

if __name__ == "__main__":
    # 检查是否有参数传入（右键点击的文件夹路径）
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
        if os.path.isdir(folder_path):
            process_folder(folder_path)
        else:
            print(f"错误：{folder_path} 不是一个有效的文件夹")
    else:
        # 如果没有参数，显示操作菜单
        root = tk.Tk()
        root.withdraw()
        
        # 检查是否安装了PIL
        try:
            import PIL
        except ImportError:
            response = messagebox.askyesno("提示", "检测到缺少必要的依赖库PIL。是否需要安装？")
            if response:
                # 安装PIL不需要管理员权限
                import subprocess
                subprocess.run([sys.executable, '-m', 'pip', 'install', 'pillow'])
                messagebox.showinfo("成功", "PIL库已成功安装！请重新运行脚本。")
                root.destroy()
                sys.exit()
        
        # 询问用户操作
        response = messagebox.askyesnocancel("操作选择", "请选择操作：\n是 - 安装右键菜单\n否 - 卸载右键菜单\n取消 - 退出")
        
        if response is True:
            # 安装右键菜单需要管理员权限
            if not is_admin():
                # 询问用户是否以管理员身份重新运行
                if messagebox.askyesno("需要管理员权限", "安装右键菜单需要管理员权限。\n是否以管理员身份重新运行脚本？"):
                    run_as_admin()
                root.destroy()
                sys.exit()
            
            # 有管理员权限，执行安装
            if add_context_menu():
                messagebox.showinfo("成功", "右键菜单已成功安装！\n现在您可以右键点击任何文件夹，选择'切换文件夹图标'选项。\n\n注意：可能需要刷新文件资源管理器才能看到新的菜单项。")
            else:
                messagebox.showerror("失败", "安装右键菜单失败！\n请检查是否有足够的权限，或者尝试手动以管理员身份运行。")
        elif response is False:
            # 卸载右键菜单也需要管理员权限
            if not is_admin():
                # 询问用户是否以管理员身份重新运行
                if messagebox.askyesno("需要管理员权限", "卸载右键菜单需要管理员权限。\n是否以管理员身份重新运行脚本？"):
                    run_as_admin()
                root.destroy()
                sys.exit()
            
            # 有管理员权限，执行卸载
            if remove_context_menu():
                messagebox.showinfo("成功", "右键菜单已成功卸载！\n\n注意：可能需要刷新文件资源管理器才能看到菜单项消失。")
            else:
                messagebox.showerror("失败", "卸载右键菜单失败！\n请检查是否有足够的权限，或者尝试手动以管理员身份运行。")
        
        root.destroy()