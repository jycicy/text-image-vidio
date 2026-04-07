# 文生视频工作流 (Text-to-Video Workflow)

> 将简单的文本描述转化为高质量视频的完整自动化流程

---

## 📋 项目简介

本项目实现了一个**端到端的文生视频工作流**，通过三个核心阶段，将用户的简短描述自动转换为专业级视频内容：

1. **Prompt 扩写** - 智能优化提示词，适配影视级生图工具
2. **批量生图** - 生成多张高质量候选图片
3. **视频生成** - 将选定图片通过运镜提示词合成视频

✨ **特点**：全自动化流程、配置灵活、支持自定义运镜、开箱即用

---

## 🏗️ 项目结构

```
text-image-vidio/
├── src/
│   ├── graphs/
│   │   ├── graph.py              # 主图编排（三阶段流程）
│   │   └── nodes/
│   │       ├── prompt_expand_node.py    # Prompt 扩写节点
│   │       ├── image_generation_node.py # 图片生成节点
│   │       └── video_generation_node.py # 视频生成节点
│   ├── utils/                    # 工具函数
│   └── storage/                  # 存储模块（内存/数据库）
├── config/
│   ├── prompt_expand_llm_cfg.json   # LLM 配置（模型、温度等）
│   ├── image_gen_cfg.json           # 图片生成配置
│   └── video_gen_cfg.json           # 视频生成配置
├── scripts/
│   ├── local_run.sh            # 本地运行（flow/node 模式）
│   ├── http_run.sh             # 启动 HTTP 服务
│   ├── setup.sh                # 环境初始化
│   └── pack.sh                 # 打包脚本
├── assets/                      # 静态资源
├── pyproject.toml               # 项目元数据与依赖
├── requirements.txt             # 完整依赖列表
├── uv.lock                      # UV 锁定文件
├── README.md                    # 本文档
└── AGENTS.md                    # 运行说明
```

---

## 🚀 快速开始

### 环境要求

- **Python**: >= 3.12
- **包管理**: 推荐使用 [UV](https://docs.astral.sh/uv/)（加速安装）
- **依赖**: 见 `requirements.txt`（包含 langchain、langgraph、fastapi、opencv 等）

### 安装步骤

```bash
# 1. 进入项目目录
cd /path/to/text-image-vidio

# 2. 安装依赖（使用 UV，速度快）
uv sync

# 或者使用 pip
pip install -r requirements.txt
```

### 运行方式

#### 方式一：本地运行（完整流程）
```bash
# 运行整个工作流（需要输入参数）
bash scripts/local_run.sh -m flow
```

#### 方式二：运行指定节点
```bash
# 单独运行 Prompt 扩写节点
bash scripts/local_run.sh -m node -n prompt_expand

# 单独运行生图节点
bash scripts/local_run.sh -m node -n image_generation

# 单独运行视频生成节点
bash scripts/local_run.sh -m node -n video_generation
```

#### 方式三：启动 HTTP 服务
```bash
# 启动 REST API 服务（默认端口 5000）
bash scripts/http_run.sh -m http -p 5000

# 访问 http://localhost:5000/docs 查看 API 文档
```

---

## 📊 工作流详解

### 三阶段流程

```
用户输入 (text)
    ↓
┌─────────────────────────┐
│ 1. Prompt 扩写          │
│ - 使用 LLM 优化提示词   │
│ - 添加影视专业元素      │
│ - 输出英文专业提示词    │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│ 2. 批量生图              │
│ - 生成 4 张候选图片     │
│ - 自动选第一张作为关键帧│
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│ 3. 视频生成              │
│ - 图生视频              │
│ - 支持运镜提示词        │
│ - 输出视频 URL          │
└─────────────────────────┘
    ↓
输出视频
```

### 节点详情

| 节点名称 | 类型 | 功能 | 配置 |
|---------|------|------|------|
| `prompt_expand` | agent | 将简单描述转为专业生图提示词 | `config/prompt_expand_llm_cfg.json` |
| `image_generation` | task | 批量生成高质量图片 | `config/image_gen_cfg.json` |
| `video_generation` | task | 图片转视频（支持运镜） | `config/video_gen_cfg.json` |

---

## 🔧 配置说明

### LLM 配置（Prompt 扩写）

文件：`config/prompt_expand_llm_cfg.json`

```json
{
  "config": {
    "model": "doubao-seed-2-0-pro-260215",
    "temperature": 0.7,
    "top_p": 0.9,
    "max_completion_tokens": 2048
  },
  "sp": "你是一位专业的影视分镜设计师...",
  "up": "请将以下中文描述扩写成专业的影视生图提示词..."
}
```

### 图片生成配置

文件：`config/image_gen_cfg.json`

```json
{
  "config": {
    "model": "image-gen-default",
    "temperature": 0.0,
    "max_completion_tokens": 1000
  },
  "tools": ["图片生成"],
  "sp": "你是一个专业的图片生成助手。",
  "up": "根据用户提供的提示词生成图片。"
}
```

### 视频生成配置

文件：`config/video_gen_cfg.json`

```json
{
  "config": {
    "model": "video-gen-default",
    "motion_mode": "camera"
  },
  "tools": ["视频生成"],
  "sp": "你是一个专业的视频生成助手。",
  "up": "根据图片和运镜提示词生成视频。"
}
```

---

## 📥 输入输出

### 输入参数

```json
{
  "user_prompt": "一只猫在草地上玩耍",           // 必填，用户描述
  "video_motion_prompt": "推镜头，缓慢推进"       // 可选，运镜效果
}
```

### 输出结果

```json
{
  "expanded_prompt": "A fluffy orange cat playing on a lush green meadow, golden hour lighting, cinematic composition, 8K ultra-detailed...",
  "generated_images": [
    {"url": "https://...", "file_type": "image"},
    {"url": "https://...", "file_type": "image"},
    {"url": "https://...", "file_type": "image"},
    {"url": "https://...", "file_type": "image"}
  ],
  "selected_image": {"url": "https://...", "file_type": "image"},
  "generated_video": {"url": "https://...", "file_type": "video"}
}
```

---

## 🛠️ 技术栈

- **核心框架**: [LangGraph](https://langchain-ai.github.io/langgraph/) - 状态图工作流编排
- **LLM SDK**: Coze Coding Dev SDK - 大模型调用封装
- **Web 框架**: FastAPI + Uvicorn - HTTP 服务
- **图像处理**: OpenCV, Pillow - 图片处理
- **数据存储**: SQLAlchemy + PostgreSQL（可选）
- **工具链**: Jinja2（模板）, Pydantic（数据验证）
- **包管理**: UV（推荐）/ pip

---

## 📁 详细文档

- [AGENTS.md](AGENTS.md) - 节点清单与使用说明
- [pyproject.toml](pyproject.toml) - 项目配置与依赖
- [config/](config/) - 所有配置文件

---

## 🤝 贡献

欢迎提交 Issue 和 PR！本项目基于 Coze Vibe Coding 框架构建。

---

## 📄 License

MIT

---

## 👤 作者

Created by [jycicy](https://github.com/jycicy)

---

**🎬 开始创作你的第一个文生视频吧！**
