"""
Prompt扩写节点 - 将用户简单描述转化为专业影视提示词
"""
import os
import json
from jinja2 import Template
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, AIMessage
from graphs.state import PromptExpandInput, PromptExpandOutput


def prompt_expand_node(
    state: PromptExpandInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PromptExpandOutput:
    """
    title: Prompt扩写
    desc: 将用户输入的简单描述转化为符合影视规范的专业生图提示词
    integrations: 大语言模型
    """
    ctx = runtime.context

    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)

    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up_template = _cfg.get("up", "")

    # 渲染用户提示词模板
    up_content = Template(up_template).render({
        "user_prompt": state.user_prompt
    })

    # 初始化LLM客户端并调用
    client = LLMClient(ctx=ctx)
    messages = [
        HumanMessage(content=up_content)
    ]

    # 调用大模型
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 2048)
    )

    # 提取响应内容
    expanded_prompt = ""
    if isinstance(response, AIMessage):
        content = response.content
        if isinstance(content, str):
            expanded_prompt = content.strip()
        elif isinstance(content, list):
            if content and isinstance(content[0], str):
                expanded_prompt = " ".join(content).strip()
            else:
                text_parts = [item.get("text", "") for item in content
                            if isinstance(item, dict) and item.get("type") == "text"]
                expanded_prompt = " ".join(text_parts).strip()

    return PromptExpandOutput(expanded_prompt=expanded_prompt)
