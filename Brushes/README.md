# 笔墨生成器

Python 脚本依赖 NumPy、OpenCV 和 SciPy。以 Brushes 为当前目录运行下列示例。输出是灰度墨量，白色表示浓墨，可接入仓库的 XuanInk 节点。

## 山水

```python
import cv2
from landscape import landscape

for name, mask in landscape(seed=473, scale=2).items():
    cv2.imwrite(name + ".png", mask)
```

scale 取整数 1–4，输出尺寸为 1600 × 900 的对应倍数。seed 改变山石皴纹、边缘、点苔和小树分布。要改变构图，修改 landscape.py 各层的 hill 控制点。三层分别为远山 far、中景 mid 和近岸 near。

## 群鸟、松枝与松针

在 Houdini 的 Python Shell 中将仓库 Houdini 目录加入 sys.path，然后执行下段代码。将目标目录改成已有的可写路径。若已有 Flock 和 Pine 的 Motion 节点，可直接传给 strokes。

```python
import hou, ink_assets, ink_strokes
import numpy as np
from pathlib import Path
out = Path("/path/to/output")
birds = ink_assets.create("Flock")
tree = ink_assets.create("Pine")
hou.setFrame(1 + round(3.125 * hou.fps()))
np.save(out / "wing.npy", ink_strokes.strokes(birds, "Flock"))
np.save(out / "tree.npy", ink_strokes.strokes(tree, "Pine"))
print(birds.evalParm("seconds"))
```

用带 OpenCV 的 Python 运行下段代码。seconds 应与导出时的局部秒数一致。群鸟按时间逐帧采样，松树只需导出一次。

```python
from pathlib import Path
import numpy as np
import cv2
from flock import flight
from pine import pine

out = Path("/path/to/output")
birds = flight(np.load(out / "wing.npy"), seconds=3.125, width=3840)
ink, timing = pine(np.load(out / "tree.npy"), seed=7103)
for name, image in [("birds", birds), ("pine", ink), ("timing", timing)]:
    cv2.imwrite(str(out / (name + ".png")), image)
```

群鸟使用 15 对翼线，每翼 23 点。飞白、翼尖分叉和身体笔触随姿态变化。松树使用 Pine 的 35 笔枝干顺序生成树皮和针叶，输出 5400 × 4440。timing 像素值除以 18 即相对起笔的秒数，以 ink 限制有效区域。

## 浓墨扩散

bloom.cu 是独立 CUDA 核函数，在本机以 NVRTC 编译验证。输出为连续的 float32 单通道墨量，范围 0–1。时间从触纸起算，中心用归一化坐标，原点在左上角，半径以像素计。可在 CUDA 项目中直接调用，也可按下例使用 CuPy。

```python
from pathlib import Path
import cupy as cp
import numpy as np

kernel = cp.RawKernel(Path("bloom.cu").read_text(), "bloom")
w, h = 1920, 1080
mask = cp.empty((h, w), cp.float32)
args = (mask, np.int32(w), np.int32(h), np.float32(2.0),
        np.float32(.5), np.float32(.5), np.float32(400))
kernel(((w+15)//16, (h+15)//16), (16,16), args)
image = mask.get()
```
