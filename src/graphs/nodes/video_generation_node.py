"""
视频生成节点 - 将选定的图片转化为高质量视频
"""
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.video import VideoGenerationClient, TextContent, ImageURLContent, ImageURL
from utils.file.file import File
from graphs.state import VideoGenInput, VideoGenOutput


def video_generation_node(
    state: VideoGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VideoGenOutput:
    """
    title: 视频生成
    desc: 将选定的关键帧图片通过运镜提示词生成高质量视频
    integrations: 视频生成
    """
    ctx = runtime.context

    # 读取视频生成配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata'].get('video_gen_cfg', 'config/video_gen_cfg.json'))
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)

    # 初始化视频生成客户端
    client = VideoGenerationClient(ctx=ctx)

    # 构建视频生成内容
    content_items = []

    # 添加运镜提示词
    if state.video_motion_prompt:
        content_items.append(TextContent(text=state.video_motion_prompt))

    # 添加首帧图片
    content_items.append(
        ImageURLContent(
            image_url=ImageURL(url=state.selected_image.url),
            role="first_frame"
        )
    )

    # 调用视频生成
    video_url, response, last_frame_url = client.video_generation(
        content_items=content_items,
        model=_cfg.get("model", "doubao-seedance-1-5-pro-251215"),
        resolution=_cfg.get("resolution", "720p"),
        ratio=_cfg.get("ratio", "16:9"),
        duration=_cfg.get("duration", 5),
        watermark=_cfg.get("watermark", False),
        camerafixed=_cfg.get("camerafixed", False),
        generate_audio=_cfg.get("generate_audio", True)
    )

    # 创建视频文件对象
    generated_video = None
    if video_url:
        generated_video = File(
            url=video_url,
            file_type="video"
        )

    return VideoGenOutput(generated_video=generated_video)
