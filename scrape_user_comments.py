import time
import pandas as pd
import json
# 核心修改点 1: 从 pyncm.apis.event 导入 GetUserEvents (注意是 Events 复数)
from pyncm.apis.user import GetUserEvents

# --- 配置区 ---
# 请将这里的 ID 替换为你想爬取的用户 ID
# 如何获取 User ID? 参见 README.md
USER_ID = 1883155955  # 示例 ID: 1 (网易云音乐小秘书)
# --- 配置区 ---

def fetch_user_events(user_id):
    """
    爬取用户公开发布的“动态”（包括分享歌曲、视频、电台等时附带的评论/文字）
    
    注意: 这不是用户在所有歌曲下发布的评论，而是他们“个人主页”上的动态。
    """
    all_shared_comments = []
    lasttime = -1  # 分页参数，-1 表示从最新开始
    
    print(f"开始爬取用户 ID: {user_id} 的动态...")

    while True:
        try:
            # 核心修改点 2: 调用正确的函数 GetUserEvents
            response = GetUserEvents(user_id, limit=30, lasttime=lasttime)
            
            events = response.get('events', [])
            if not events:
                print("没有更多动态了。")
                break

            print(f"获取到 {len(events)} 条动态，正在解析...")

            for event in events:
                try:
                    # 动态的详细内容是一个 JSON 字符串，需要先解析
                    event_data = json.loads(event.get('json', '{}'))
                    
                    # 我们寻找的是用户分享时附带的文字 (msg)
                    # 这可能是对歌曲的评论，也可能是转发的评论
                    comment_msg = event_data.get('msg')
                    
                    # 尝试获取分享的资源（歌曲、歌单、视频等）
                    # 修正了资源获取逻辑，使其更健壮
                    resource_info = None
                    if 'song' in event_data:
                        resource_info = event_data['song']
                    elif 'video' in event_data:
                        resource_info = event_data['video']
                    elif 'program' in event_data:
                        resource_info = event_data['program']
                    elif 'resource' in event_data:
                        resource_info = event_data['resource']


                    if comment_msg and resource_info:
                        # 提取资源信息
                        resource_title = resource_info.get('name', '未知标题')
                        resource_id = resource_info.get('id', '未知ID')
                        
                        # 提取用户信息 (发布动态的用户)
                        user_info = event.get('user', {})
                        nickname = user_info.get('nickname', '未知用户')

                        comment_data = {
                            'userId': user_id,
                            'nickname': nickname,
                            'eventTime': event.get('eventTime'), # 动态发布时间
                            'comment_or_msg': comment_msg.replace('\n', ' '), # 动态文字/评论
                            'resource_title': resource_title,
                            'resource_id': resource_id,
                            'eventType': event.get('type') # 动态类型
                        }
                        all_shared_comments.append(comment_data)
                
                except json.JSONDecodeError:
                    print("解析动态内容(JSON)失败，跳过。")
                except Exception as e:
                    print(f"处理单条动态时出错: {e}，跳过。")

            # 准备下一次分页请求
            lasttime = response.get('lasttime', -1)
            more = response.get('more', False)

            if not more:
                print("已到达用户动态的末尾。")
                break
            
            print(f"已处理 {len(all_shared_comments)} 条相关动态... 暂停1秒...")
            time.sleep(1)

        except Exception as e:
            print(f"请求动态时发生错误: {e}")
            if "400" in str(e):
                print("发生 400 错误，可能是用户设置了隐私，无法查看动态。")
                break
            print("5秒后尝试继续...")
            time.sleep(5)
            
    return all_shared_comments

def save_to_csv(comments_list, user_id):
    """
    将动态列表保存为 CSV 文件
    """
    if not comments_list:
        print("没有找到该用户的已分享评论/动态。")
        return

    filename = f"user_events_{user_id}.csv"
    try:
        df = pd.DataFrame(comments_list)
        
        # 调整一下列的顺序，方便查看
        columns_order = [
            'userId', 'nickname', 'eventTime', 'comment_or_msg', 
            'resource_title', 'resource_id', 'eventType'
        ]
        # 确保所有列都存在
        df = df.reindex(columns=[col for col in columns_order if col in df.columns])

        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"数据已成功保存到: {filename}")
        print(f"共保存 {len(df)} 条动态。")
    except Exception as e:
        print(f"保存到 CSV 文件时出错: {e}")

if __name__ == "__main__":
    # 确保你的环境已安装必要的库
    # pip install pyncm pandas
    
    # 1. 爬取用户动态
    user_comments = fetch_user_events(USER_ID)
    
    # 2. 保存到 CSV 文件
    save_to_csv(user_comments, USER_ID)
