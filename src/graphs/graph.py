"""
主图编排 - 文生视频工作流
text --> image --> video
"""
from typing import Optional, List
from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from langchain_core.runnables import RunnableConfig
from coze_coding_utils.runtime_ctx.context import Context
from utils.file.file import File
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    PromptExpandInput,
    PromptExpandOutput,
    ImageGenInput,
    ImageGenOutput,
    VideoGenInput,
    VideoGenOutput
)
from graphs.nodes.prompt_expand_node import prompt_expand_node
from graphs.nodes.image_generation_node import image_generation_node
from graphs.nodes.video_generation_node import video_generation_node


def expand_prompt_node(
    state: PromptExpandInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PromptExpandOutput:
    """
    title: Prompt扩写
    desc: 将用户输入的简单描述转化为符合影视规范的专业生图提示词
    integrations: 大语言模型
    """
    # 调用Prompt扩写节点
    node_input = PromptExpandInput(user_prompt=state.user_prompt)
    node_output = prompt_expand_node(node_input, config, runtime)

    # 从config中获取运镜提示词（通过metadata传递）
    motion_prompt = ""
    if config and 'metadata' in config:
        motion_prompt = config['metadata'].get('video_motion_prompt', '')

    return PromptExpandOutput(
        expanded_prompt=node_output.expanded_prompt,
        video_motion_prompt=motion_prompt
    )


def generate_images_node(
    state: ImageGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ImageGenOutput:
    """
    title: 生图节点
    desc: 使用专业提示词生成多张高质量图片
    integrations: 图片生成
    """
    if not state.expanded_prompt:
        return ImageGenOutput(generated_images=[], selected_image=None)

    # 调用生图节点
    node_input = ImageGenInput(
        expanded_prompt=state.expanded_prompt,
        image_count=state.image_count
    )
    node_output = image_generation_node(node_input, config, runtime)

    # 自动选择第一张图片
    selected = node_output.generated_images[0] if node_output.generated_images else None

    return ImageGenOutput(
        generated_images=node_output.generated_images,
        selected_image=selected
    )


def create_video_node(
    state: VideoGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VideoGenOutput:
    """
    title: 视频生成
    desc: 将选定的关键帧图片通过运镜提示词生成高质量视频
    integrations: 视频生成
    """
    if not state.selected_image:
        return VideoGenOutput(generated_video=None)

    # 调用视频生成节点
    node_input = VideoGenInput(
        selected_image=state.selected_image,
        video_motion_prompt=state.video_motion_prompt
    )
    node_output = video_generation_node(node_input, config, runtime)

    return VideoGenOutput(generated_video=node_output.generated_video)


# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)


# 注册节点
# Prompt扩写节点 - Agent类型
builder.add_node(
    "prompt_expand",
    expand_prompt_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/prompt_expand_llm_cfg.json",
        "video_motion_prompt": ""  # 从GraphInput中获取
    }
)

# 生图节点
builder.add_node(
    "image_generation",
    generate_images_node,
    metadata={
        "type": "task",
        "image_gen_cfg": "config/image_gen_cfg.json"
    }
)

# 视频生成节点
builder.add_node(
    "video_generation",
    create_video_node,
    metadata={
        "type": "task",
        "video_gen_cfg": "config/video_gen_cfg.json"
    }
)


# 编排边
# 设置入口点
builder.set_entry_point("prompt_expand")

# 添加边：Prompt扩写 -> 生图 -> 视频生成 -> 结束
builder.add_edge("prompt_expand", "image_generation")
builder.add_edge("image_generation", "video_generation")
builder.add_edge("video_generation", END)


# 编译图
main_graph = builder.compile()
