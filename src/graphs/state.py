# 工作流状态定义
from typing import List, Optional
from pydantic import BaseModel, Field
from utils.file.file import File


class GlobalState(BaseModel):
    """全局状态定义"""
    # 用户输入
    user_prompt: str = Field(default="", description="用户输入的原始描述")
    # Prompt扩写结果
    expanded_prompt: str = Field(default="", description="扩写后的专业影视提示词")
    # 生图结果
    generated_images: List[File] = Field(default=[], description="生成的图片列表")
    # 用户选择的图片
    selected_image: Optional[File] = Field(default=None, description="用户选定的图片")
    # 视频生成结果
    generated_video: Optional[File] = Field(default=None, description="生成的视频")
    # 视频运镜提示词
    video_motion_prompt: str = Field(default="", description="视频运镜提示词")


class GraphInput(BaseModel):
    """工作流输入"""
    user_prompt: str = Field(..., description="用户输入的简单描述句子")
    video_motion_prompt: str = Field(default="推镜头，缓慢推进", description="视频运镜提示词")


class GraphOutput(BaseModel):
    """工作流输出"""
    expanded_prompt: str = Field(default="", description="扩写后的专业影视提示词")
    generated_images: List[File] = Field(default=[], description="生成的图片列表")
    selected_image: Optional[File] = Field(default=None, description="用户选定的图片")
    generated_video: Optional[File] = Field(default=None, description="生成的视频")


# ==================== 节点出入参定义 ====================

class PromptExpandInput(BaseModel):
    """Prompt扩写节点输入"""
    user_prompt: str = Field(..., description="用户输入的原始描述")


class PromptExpandOutput(BaseModel):
    """Prompt扩写节点输出"""
    expanded_prompt: str = Field(..., description="扩写后的专业影视提示词")
    video_motion_prompt: str = Field(default="", description="视频运镜提示词")


class ImageGenInput(BaseModel):
    """生图节点输入"""
    expanded_prompt: str = Field(..., description="扩写后的专业影视提示词")
    image_count: int = Field(default=4, description="生成图片数量")


class ImageGenOutput(BaseModel):
    """生图节点输出"""
    generated_images: List[File] = Field(default=[], description="生成的图片列表")
    selected_image: Optional[File] = Field(default=None, description="用户选定的图片")


class VideoGenInput(BaseModel):
    """视频生成节点输入"""
    selected_image: Optional[File] = Field(default=None, description="用户选定的图片")
    video_motion_prompt: str = Field(default="", description="视频运镜提示词")


class VideoGenOutput(BaseModel):
    """视频生成节点输出"""
    generated_video: File = Field(default=None, description="生成的视频")
