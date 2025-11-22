import os

def test_zzzz_filename_generation():
    # 模拟文件夹路径
    folder_path = "."
    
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
    
    print(f"生成的文件名将是: {icon_filename}")
    print(f"完整路径: {icon_path}")
    
    # 创建一个空文件来测试重复逻辑
    with open(icon_path, 'w') as f:
        f.write("test")
    print(f"已创建测试文件: {icon_filename}")
    
    # 再次生成文件名，应该得到带数字的版本
    counter = 1
    icon_filename = f"{base_name}.ico"
    icon_path = os.path.join(folder_path, icon_filename)
    
    while os.path.exists(icon_path):
        icon_filename = f"{base_name}{counter}.ico"
        icon_path = os.path.join(folder_path, icon_filename)
        counter += 1
    
    print(f"第二次生成的文件名将是: {icon_filename}")
    print(f"第二次完整路径: {icon_path}")

if __name__ == "__main__":
    test_zzzz_filename_generation()