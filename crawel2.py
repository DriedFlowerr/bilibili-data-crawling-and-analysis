import requests
import pandas as pd
import time
import json

def get_bilibili_ranking():
    """
    爬取B站知识区（科技/科普）热门排行榜数据
    """
    # B站排行榜API接口 (rid=36 代表科技/知识区)
    url = "https://api.bilibili.com/x/web-interface/ranking/v2?rid=1010&type=all&web_location=333.934&w_rid=af603dd65c83f6837306725ce00c3ea9&wts=1770776015"
    my_cookie ="buvid3=75AA540F-B75C-B534-D621-AFDD73AFC81814157infoc; b_nut=1754107514; _uuid=2431A104B-66A1-51F1-2C96-B629FDFB7210914035infoc; CURRENT_QUALITY=0; buvid4=0ACE718B-5766-0AFE-761C-532EF556AA9119521-024020110-PaCI6YzmoGOmBOVEUhkOdw%3D%3D; buvid_fp=f80b92de9b8be55cd5ef9b701b01f0b9; bsource=search_bing; home_feed_column=4; browser_resolution=1200-908; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NzEwMDE5OTAsImlhdCI6MTc3MDc0MjczMCwicGx0IjotMX0.5O_fHfpbFeRaY7zTdB_BenQhDM74nmUTJyID5s12Mqs; bili_ticket_expires=1771001930; CURRENT_FNVAL=2000; sid=77lb6slc; b_lsid=27D0DBA4_19C48E56427"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        # 【关键修改】Referer 必须是知识区排行榜的页面地址，不能是首页
        'Referer': 'https://www.bilibili.com/v/popular/rank/knowledge',
        'Cookie': my_cookie,
        'Accept': 'application/json, text/plain, */*',
        'Origin': 'https://www.bilibili.com'
    }
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            video_list = data['data']['list']
            
            # 提取我们需要的信息
            extracted_data = []
            for video in video_list:
                item = {
                    'title': video['title'],                    # 标题
                    'author': video['owner']['name'],           # 作者
                    'view_count': video['stat']['view'],        # 播放量
                    'danmaku': video['stat']['danmaku'],        # 弹幕数
                    'reply': video['stat']['reply'],            # 评论数
                    'favorite': video['stat']['favorite'],      # 收藏数
                    'coin': video['stat']['coin'],              # 硬币数
                    'share': video['stat']['share'],            # 分享数
                    'like': video['stat']['like'],              # 点赞数
                    'score': video['score'],                    # 综合得分
                    'duration': video['duration']               # 视频时长(秒)
                }
                extracted_data.append(item)
            
            print(f"成功获取 {len(extracted_data)} 条视频数据")
            return pd.DataFrame(extracted_data)
        else:
            print("请求失败")
            return None
    except Exception as e:
        print(f"发生错误: {e}")
        return None

# 执行爬虫
df = get_bilibili_ranking()

# 简单的清洗：将时长转换为分钟，方便后续分析
if df is not None:
    df['duration_min'] = df['duration'] / 60
    # 保存数据，体现“清洗与存储”的步骤
    df.to_csv('bilibili_knowledge_ranking22.csv', index=False, encoding='utf-8-sig')
    print("数据已保存为 bilibili_knowledge_ranking2.csv")

