import time
import pandas as pd
from pyncm.apis.track import GetTrackComments

# --- 配置区 ---
# 请将这里的 ID 替换为你想爬取的歌曲 ID
# 如何获取 Song ID? 参见 README.md
SONG_ID = 30612793  # ID
# --- 配置区 ---

def fetch_all_comments(song_id):
    """
    爬取一首歌曲的全部最新评论
    """
    all_comments_list = []
    offset = 0
    limit = 100  # 每次请求获取100条评论
    total_comments = -1 # -1 表示未知总数

    print(f"开始爬取歌曲 ID: {song_id} 的评论...")

    while True:
        try:
            print(f"正在爬取第 {offset} 条到 {offset + limit} 条评论...")
            
            # 调用 pyncm API
            # pyncm 会自动处理加密和分页逻辑
            response = GetTrackComments(song_id, offset=offset, limit=limit)
            
            # 第一次请求时，获取评论总数
            if total_comments == -1:
                total_comments = response.get('total', 0)
                print(f"歌曲评论总数: {total_comments}")

            comments = response.get('comments', [])
            if not comments:
                print("没有更多评论了。")
                break

            # 解析当前页的评论
            for item in comments:
                user_info = item.get('user', {})
                comment_data = {
                    'commentId': item.get('commentId'),
                    'userId': user_info.get('userId'),
                    'nickname': user_info.get('nickname'),
                    'content': item.get('content', '').replace('\n', ' '), # 替换换行符
                    'likedCount': item.get('likedCount'),
                    'timeStr': item.get('timeStr'),
                }
                all_comments_list.append(comment_data)

            # 更新偏移量，准备下次请求
            offset += limit

            # 如果已经爬取的数量超过或等于总数，则退出
            if offset >= total_comments:
                print(f"已爬取完全部 {total_comments} 条评论。")
                break
            
            # 友好爬虫：暂停1秒，避免请求过于频繁
            time.sleep(1)

        except Exception as e:
            print(f"爬取过程中发生错误: {e}")
            print("5秒后尝试继续...")
            time.sleep(5)
            
    return all_comments_list

def save_to_csv(comments_list, song_id):
    """
    将评论列表保存为 CSV 文件
    """
    if not comments_list:
        print("没有评论数据，不生成 CSV 文件。")
        return

    filename = f"song_comments_{song_id}.csv"
    try:
        # 使用 pandas 转换为 DataFrame
        df = pd.DataFrame(comments_list)
        
        # 保存为 CSV，encoding='utf-8-sig' 确保 Excel 打开中文不乱码
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"数据已成功保存到: {filename}")
        print(f"共保存 {len(df)} 条评论。")
    except Exception as e:
        print(f"保存到 CSV 文件时出错: {e}")

if __name__ == "__main__":
    # 1. 爬取所有评论
    all_comments = fetch_all_comments(SONG_ID)
    
    # 2. 保存到 CSV 文件
    save_to_csv(all_comments, SONG_ID)
