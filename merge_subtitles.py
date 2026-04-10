import os

# ================= 配置区域 =================
# 你存放所有独立字幕的文件夹名称
SOURCE_FOLDER = "UP主视频字幕"
# 合并后的文件存放在哪里（程序会自动创建这个文件夹）
MERGED_FOLDER = "合并后的字幕_供AI读取"
# 多少个视频字幕合并成一个文件
CHUNK_SIZE = 100
# ============================================

def merge_files():
    # 1. 检查源文件夹是否存在
    if not os.path.exists(SOURCE_FOLDER):
        print(f"❌ 找不到文件夹 '{SOURCE_FOLDER}'，请确认脚本运行的位置是否正确。")
        return

    # 2. 创建存放合并文件的文件夹
    os.makedirs(MERGED_FOLDER, exist_ok=True)

    # 3. 获取所有 txt 文件，并按名称排序
    # 因为我们之前在文件名前面加了 [YYYYMMDD] 日期，按名称排序就是按时间顺序排列！
    all_files = [f for f in os.listdir(SOURCE_FOLDER) if f.endswith('.txt')]
    all_files.sort()

    total_files = len(all_files)
    print(f">>> 共找到 {total_files} 个字幕文件，准备开始合并...")

    if total_files == 0:
        print("文件夹是空的，没有找到需要合并的文件！")
        return

    # 4. 按 CHUNK_SIZE (100) 分批处理
    for i in range(0, total_files, CHUNK_SIZE):
        # 截取当前这一批次的 100 个文件
        chunk = all_files[i : i + CHUNK_SIZE]
        
        # 计算当前是第几个到第几个文件，用于命名
        start_index = i + 1
        end_index = i + len(chunk)
        
        merged_filename = os.path.join(MERGED_FOLDER, f"合并字幕_第{start_index}到{end_index}个.txt")
        
        # 打开合并后的目标文件准备写入
        with open(merged_filename, 'w', encoding='utf-8') as outfile:
            
            # 遍历这 100 个独立文件
            for filename in chunk:
                filepath = os.path.join(SOURCE_FOLDER, filename)
                
                # 去掉 .txt 后缀，把文件名作为小标题
                clean_title = filename.replace('.txt', '')
                
                # 【关键】写入给 NotebookLM 看的明显分隔符和标题
                # 使用 Markdown 的一级标题语法 (#) 效果最好，AI 识别率极高
                outfile.write("\n\n" + "-" * 60 + "\n")
                outfile.write(f"# 视频来源: {clean_title}\n")
                outfile.write("-" * 60 + "\n\n")
                
                # 读取原始字幕内容并追加进去
                try:
                    with open(filepath, 'r', encoding='utf-8') as infile:
                        content = infile.read()
                        if not content.strip():
                            outfile.write("【该视频暂无字幕内容】\n")
                        else:
                            outfile.write(content + "\n")
                except Exception as e:
                    outfile.write(f"【读取该文件失败: {e}】\n")
                    
        print(f"✅ 成功生成合并文件: {merged_filename}")

    print("-" * 40)
    print(f"🎉 全部合并完成！请前往 '{MERGED_FOLDER}' 文件夹查看。")

if __name__ == '__main__':
    merge_files()