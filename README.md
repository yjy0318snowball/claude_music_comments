功能一：爬取指定歌曲的评论

项目思路

核心库: 本项目使用 pyncm 这个第三方 Python 库。它完整复现了网易云音乐的加密算法。

目标 API: 我们使用 pyncm.apis.track.GetTrackComments 来获取歌曲的“最新评论”。

数据处理: 解析 API 返回的 JSON 数据，提取所需字段。

数据存储: 存储为 CSV 文件。

API 限制（重要）

网易云音乐的“最新评论” API 接口并非返回一首歌的全部历史评论。服务器端通常只提供最近的 1000 ~ 2000 条评论。因此，如果脚本爬取了 1100 条评论后停止，而歌曲显示有 10 万条评论，这不是 Bug，而是说明脚本已成功爬取了 API 允许的全部数据。

如何运行

安装依赖:

pip install -r requirements.txt


获取歌曲 ID (Song ID):
在网易云音乐网页版打开歌曲页面，URL 中的 id=1330348068 就是 Song ID。

运行脚本:

打开 scrape_comments.py 文件。

修改 SONG_ID 变量。

运行：

python scrape_comments.py


查看结果:
CSV 文件会保存在 song_comments_[ID].csv。


功能二：

本脚本爬取的是用户的**“动态 (Events)”**。这包括：

用户分享歌曲、歌单、视频时，自己添加的“转发语”或“评论”。

用户发布的纯文字动态。

这是目前唯一可靠的、通过 API 爬取用户公开发言记录的方式。

项目思路

核心库: 使用 pyncm 库 (当前环境为 1.8.1 版本)。

核心 API: pyncm.apis.user.GetUserEvent。

分页逻辑: 通过 API 返回的 lasttime 参数进行循环请求，直到 more=False，以获取所有历史动态。

数据解析: 动态内容 (event.json) 是一个 JSON 字符串，需要二次解析。

数据存储: 提取分享的文字、资源标题等信息，存储为 CSV 文件。

运行前的关键准备（必读）

将 GetUserEvent 函数的代码添加到你环境的 pyncm 库文件中，否则脚本会报错 ImportError。

操作：

找到你的 pyncm 库文件，例如：
C:\Users\yanjiayi\miniconda3\envs\ncm_env\Lib\site-packages\pyncm\apis\user.py

用编辑器打开 user.py 文件。

在文件的最末尾，添加以下 GetUserEvent 函数的定义：

@WeapiCryptoRequest
def GetUserEvent(user_id: Union[str, int], limit=30, lasttime=-1):
    """网页端 - 获取用户动态
    (此函数为 1.8.1 版本手动添加)
    Args:
        user_id (str, int): 用户 ID
        limit (int, optional): 单次获取量. Defaults to 30.
        lasttime (int, optional): 用于分页. Defaults to -1.
    Returns:
        dict
    """
    return "/weapi/event/get", {
        "getcounts": "true",
        "time": str(lasttime),
        "total": "false",
        "limit": str(limit),
        "userId": str(user_id),
    }


（如果遇到 Union 未定义错误） 确保 user.py 文件的顶部有 from typing import Union 这一行。

如何运行

安装依赖:

pip install pandas


获取用户 ID (User ID):
在网易云音乐网页版打开该用户的个人主页，URL 中的 id=... 就是 User ID。

运行脚本:

打开 scrape_user_comments.py 文件。

修改 USER_ID 变量。

运行：

python scrape_user_comments.py


查看结果:
CSV 文件会保存在 user_events_pyncm_[ID].csv
