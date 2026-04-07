"""
生图节点 - 使用扩写后的提示词生成高质量图片
"""
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import ImageGenerationClient
from utils.file.file import File
from graphs.state import ImageGenInput, ImageGenOutput


def image_generation_node(
    state: ImageGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ImageGenOutput:
    """
    title: 生图节点
    desc: 使用专业提示词生成多张高质量图片
    integrations: 图片生成
    """
    ctx = runtime.context

    # 读取生图配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata'].get('image_gen_cfg', 'config/image_gen_cfg.json'))
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)

    # 初始化图片生成客户端
    client = ImageGenerationClient(ctx=ctx)

    # 批量生成图片
    generated_files = []
    image_count = state.image_count

    for i in range(image_count):
        try:
            # 调用图片生成
            response = client.generate(
                prompt=state.expanded_prompt,
                size=_cfg.get("size", "2K"),
                watermark=_cfg.get("watermark", False),
                response_format="url"
            )

            if response.success and response.image_urls:
                # 创建File对象
                img_file = File(
                    url=response.image_urls[0],
                    file_type="image"
                )
                generated_files.append(img_file)

        except Exception as e:
            # 单张图片生成失败不影响其他图片
            continue

    return ImageGenOutput(generated_images=generated_files)
