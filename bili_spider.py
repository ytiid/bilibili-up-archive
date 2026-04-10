import os
import asyncio
import requests
import json
import csv
import random
from datetime import datetime
from bilibili_api import user, video, Credential, sync

# ================= 1. 配置区域 =================
# 从 config.py 读取配置（如果不存在，使用示例配置）
try:
    from config import UP_UID, YOUR_SESSDATA, YOUR_BILI_JCT, YOUR_BUVID3
except ImportError:
    print("警告: 未找到 config.py 文件，使用默认示例配置")
    print("请复制 config.example.py 为 config.py 并填入你的真实 Cookie 信息")
    UP_UID = 123456789
    YOUR_SESSDATA = "your_sessdata_here"
    YOUR_BILI_JCT = "your_bili_jct_here"
    YOUR_BUVID3 = "your_buvid3_here"

def clean_cookie(text):
    return text.encode('ascii', 'ignore').decode('ascii').strip()

YOUR_SESSDATA = clean_cookie(YOUR_SESSDATA)
YOUR_BILI_JCT = clean_cookie(YOUR_BILI_JCT)
YOUR_BUVID3 = clean_cookie(YOUR_BUVID3)

# ===============================================

credential = Credential(sessdata=YOUR_SESSDATA, bili_jct=YOUR_BILI_JCT, buvid3=YOUR_BUVID3)
target_up = user.User(uid=UP_UID, credential=credential)

os.makedirs("UP主视频字幕", exist_ok=True)

async def download_dynamics():
    # 动态抓取速度极快，每次运行直接获取最新并覆盖更新表格即可，保证数据最全
    print(">>> 开始获取UP主动态并更新表格...")
    offset = 0 
    dynamic_count = 1
    
    with open("UP主动态汇总.csv", mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["序号", "动态ID", "发布时间", "动态内容"]) 
        
        while True:
            try:
                dynamics = await target_up.get_dynamics(offset)
            except Exception as e:
                print(f"获取动态失败: {e}")
                break
                
            if 'cards' not in dynamics or not dynamics['cards']:
                break
                
            for card in dynamics['cards']:
                dynamic_id = card.get('desc', {}).get('dynamic_id', '未知')
                timestamp = card.get('desc', {}).get('timestamp', 0)
                
                if timestamp:
                    publish_time = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
                else:
                    publish_time = "未知时间"
                
                safe_dynamic_id = f"{dynamic_id}\t"
                
                card_str = card.get('card', '{}')
                try:
                    card_dict = json.loads(card_str)
                    texts = [] 
                    
                    if 'item' in card_dict:
                        if 'description' in card_dict['item']:
                            texts.append(str(card_dict['item']['description']))
                        if 'content' in card_dict['item']:
                            texts.append(str(card_dict['item']['content']))
                            
                    if 'dynamic' in card_dict and card_dict['dynamic']:
                        texts.append(str(card_dict['dynamic']))
                        
                    if 'title' in card_dict and card_dict['title']:
                        texts.append(str(card_dict['title']))
                        
                    if 'desc' in card_dict and isinstance(card_dict['desc'], str):
                        texts.append(str(card_dict['desc']))
                        
                    text_content = " | ".join(texts).replace('\n', ' ').replace('\r', '')
                    
                    if not text_content.strip():
                        text_content = f"【未识别分类，原始数据】：{card_str}"
                        text_content = text_content.replace('\n', ' ').replace('\r', '')
                        
                except Exception:
                    text_content = f"【解析报错，原始数据】：{card_str}"
                    text_content = text_content.replace('\n', ' ').replace('\r', '')
                    
                writer.writerow([dynamic_count, safe_dynamic_id, publish_time, text_content])
                dynamic_count += 1
                
            if dynamics.get('has_more') == 1:
                offset = dynamics.get('next_offset')
                sleep_time = random.uniform(3.0, 6.0)
                await asyncio.sleep(sleep_time) 
            else:
                break
                
    print(f"✅ 动态处理完成！最新共提取 {dynamic_count - 1} 条。")

async def download_subtitles():
    # ================= 核心修改区 =================
    print(">>> 正在扫描本地已下载的字幕文件...")
    existing_bvids = set()
    for filename in os.listdir("UP主视频字幕"):
        if filename.endswith(".txt"):
            # 我们的文件名格式是：[时间]_标题_BVID.txt
            # 通过 "_" 分割，取最后一部分，去掉 ".txt"，就能精准提取到 BVID
            bvid_part = filename.replace(".txt", "").split("_")[-1]
            existing_bvids.add(bvid_part)
            
    print(f"📁 本地已存在 {len(existing_bvids)} 个视频字幕。")
    # ===============================================

    print(">>> 开始获取UP主视频列表...")
    pn = 1 
    bvid_list = []
    
    while True:
        try:
            video_page = await target_up.get_videos(pn=pn)
            v_list = video_page.get('list', {}).get('vlist', [])
            if not v_list:
                break
            for v in v_list:
                created_timestamp = v.get('created', 0)
                if created_timestamp:
                    date_str = datetime.fromtimestamp(created_timestamp).strftime('%Y%m%d')
                else:
                    date_str = "00000000" 
                bvid_list.append((v['bvid'], v['title'], date_str))
            
            print(f"已获取第 {pn} 页视频列表...")
            pn += 1
            await asyncio.sleep(random.uniform(1.5, 3.0)) 
        except Exception as e:
            print(f"获取视频列表出错: {e}")
            break

    print(f"✅ 线上共找到 {len(bvid_list)} 个视频，准备开始比对并下载...")

    for bvid, title, date_str in bvid_list:
        # 【关键判断】：如果这个视频的 BVID 已经在我们的文件夹里了，直接跳过！
        if bvid in existing_bvids:
            print(f"⏩ 已存在，跳过: [{date_str}] {title}")
            continue # 直接进入下一轮循环，不执行后面的下载代码
            
        try:
            v = video.Video(bvid=bvid, credential=credential)
            info = await v.get_info()
            cid = info['cid']
            sub_info = await v.get_subtitle(cid)
            subtitles = sub_info.get('subtitles', [])
            
            if subtitles:
                sub_url = subtitles[0]['subtitle_url']
                if not sub_url.startswith("http"):
                    sub_url = "https:" + sub_url
                res = requests.get(sub_url)
                res.encoding = 'utf-8' 
                sub_data = res.json()
                text_content = ""
                for body in sub_data.get('body', []):
                    text_content += body.get('content', '') + "\n"
                
                safe_title = "".join([c for c in title if c.isalnum() or c in [' ', '-', '_', '【', '】', '（', '）', '《', '》']]).rstrip()
                if not safe_title:
                    safe_title = "未命名视频"
                    
                file_path = f"UP主视频字幕/[{date_str}]_{safe_title}_{bvid}.txt"
                
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text_content)
                print(f"⬇️ 成功补扫/下载字幕: [{date_str}] {title}")
            else:
                print(f"⚠️ 视频无字幕: [{date_str}] {title}")
                
        except Exception as e:
            print(f"❌ 处理视频 {bvid} 失败: {e}")
            
        # 下载了新文件才需要休眠防封，跳过的文件不耗时
        await asyncio.sleep(random.uniform(3.0, 6.0)) 
        
    print("✅ 所有查漏补缺和新字幕下载任务已完成！")

async def main():
    await download_dynamics()
    print("-" * 30)
    await download_subtitles()

if __name__ == '__main__':
    sync(main())