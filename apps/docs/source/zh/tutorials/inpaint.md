# 教程：局部重绘

用 `inpaint` 工具重绘图像中的指定区域。适用场景：修正人体结构、移除物体、
更换背景、替换面部。

## 前置条件

- 一个 `*-inpainting` 模型。标准的 V4.5 局部重绘模型是
  `nai-diffusion-4-5-full-inpainting`。
- 一张与输入图像尺寸相同的**蒙版**。在透明 PNG 上用不透明笔画标记重绘区域。
  V3 会原样转发蒙版，请让选区外保持透明。不透明的黑色背景可能导致整张图被重绘。

V4 及以上模型也支持白色重绘、黑色保留。蒙版的 Base64 文本上限为 16 MiB，含空白字符。
至少有 64 个像素的 Alpha 值小于或等于 155 时，整张蒙版才按 Alpha 采样；否则按亮度采样。
这样可以避免单个半透明像素让整张不透明蒙版切换到 Alpha 模式。采样值大于 155 的格子会被选中。
细于 8 像素的笔画可能错过全部采样点。遇到空蒙版提示时，请扩大选区。

## 1. 制作蒙版

蒙版必须与输入图像尺寸相同。你可以用任何图像编辑器（例如 Photoshop、GIMP、
Krita）制作，也可以用代码生成：

```python
from PIL import Image, ImageDraw

# Open the source image to get its dimensions
src = Image.open("input.png")
mask = Image.new("RGBA", src.size, (0, 0, 0, 0))  # fully transparent

# Draw a region to redraw (e.g. the face area)
draw = ImageDraw.Draw(mask)
draw.ellipse(
    (src.width // 3, src.height // 4, src.width * 2 // 3, src.height // 2),
    fill=(255, 255, 255, 255),  # opaque white = redraw
)
mask.save("mask.png")
```

## 2. 运行局部重绘

```python
import base64
from pathlib import Path

image_b64 = base64.b64encode(Path("input.png").read_bytes()).decode("ascii")
mask_b64 = base64.b64encode(Path("mask.png").read_bytes()).decode("ascii")

result = await ctx.session.call_tool("inpaint", {
    "prompt": "1girl, masterpiece, smiling",
    "image": image_b64,
    "mask": mask_b64,
    "model": "nai-diffusion-4-5-full-inpainting",
    "strength": 0.5,
    "seed": 42,
})
```

## 3. 调 `strength`

V3 支持 0.01–0.99，默认为 0.3。V4 及以上支持 0.01–1，默认为 1。
数值越大，选区内的变化越大。

- `0.2–0.3` —— 保留身份特征，修补小问题
- `0.5` —— 均衡，通常是最佳点
- `0.7+` —— 大幅改动，有与周围像素接缝的风险

## 4. 工作流：迭代细化

局部重绘最适合迭代进行。生成、查看、修蒙版、重复：

```python
# Step 1: coarse redraw with high strength
result = await ctx.session.call_tool("inpaint", {
    "prompt": "1girl, smiling",
    "image": image_b64,
    "mask": coarse_mask_b64,
    "strength": 0.7,
})

# Step 2: refine with a tighter mask and lower strength
result = await ctx.session.call_tool("inpaint", {
    "prompt": "1girl, smiling, perfect teeth",
    "image": result_image_b64,  # use the previous result
    "mask": fine_mask_b64,
    "strength": 0.3,
})
```

## 5. 使用 Python API

如果要在没有 MCP 宿主的情况下写脚本，可以直接调用底层客户端：

:::{note}
这些直连 API 的例子使用 `create_http_client()` —— **不要**自己手搓
`httpx.AsyncClient()`。NovelAI 的 Cloudflare WAF 会对 TLS 栈做指纹识别
（JA3/JA4）并静默重置非浏览器连接；`create_http_client()` 模拟 Chrome，是
`image.novelai.net` 唯一受支持的传输方式。
:::

```python
import asyncio
import base64
from pathlib import Path

from novelai_image_mcp.nai import (
    Action, GenerationRequest, Model, create_novelai_client,
)
from novelai_image_mcp.nai.http import create_http_client
from novelai_image_mcp.settings import NovelAISettings

async def main():
    settings = NovelAISettings(token="pst-...")
    image_b64 = base64.b64encode(Path("input.png").read_bytes()).decode("ascii")
    mask_b64 = base64.b64encode(Path("mask.png").read_bytes()).decode("ascii")
    async with create_http_client(timeout=settings.timeout) as http_client:
        client = create_novelai_client(settings, http_client=http_client)
        try:
            request = GenerationRequest(
                prompt="1girl, masterpiece, smiling",
                action=Action.INPAINT,
                model=Model.V4_5_INPAINT,
                image=image_b64, mask=mask_b64,
                strength=0.5, seed=42,
            )
            images = await client.generate(request)
        finally:
            await client.aclose()

asyncio.run(main())
```

## 常见坑

:::{warning}
**模型不匹配。** 局部重绘需要 inpaint 模型。用非 inpaint 模型调用 `inpaint`
会抛出 `NovelAIValidationError`。可以这样检查：

```python
from novelai_image_mcp.nai import is_inpaint_model, Model
is_inpaint_model(Model.V4_5_INPAINT)  # True
is_inpaint_model(Model.V4_5)           # False
```
:::

:::{warning}
**蒙版尺寸。** 蒙版必须与输入图像尺寸*完全*一致。832×1216 的图像需要
832×1216 的蒙版。尺寸不匹配的蒙版会抛出 `NovelAIValidationError`。
:::

:::{tip}
**检查选区边缘。** V4 及以上模型会将每个 8×8 像素格转为纯黑或纯白。
羽化可能改变选区边界的位置，提交的蒙版不会保留渐变效果。
:::

## 下一步

- [图生图](img2img.md) —— 整图变换
- [放大](upscale.md) —— 以更高分辨率收尾
- [`inpaint` 参考](../tools/generate.md#inpaint)
