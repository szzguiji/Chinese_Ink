# 水墨动画资产

## Houdini

在 Houdini 的 Python Shell 里运行以下代码。将路径换成下载后的 Houdini 目录。每次调用只新增一个 Geometry 对象，不更改场景帧率、帧范围和相机。

```python
import sys
sys.path.insert(0, r"/path/to/Chinese_Ink/Houdini")
import ink_assets as ink
node = ink.create("Flock", start=1, speed=1.0)
```

在 Motion 节点的 Ink Motion 页调整起始帧与速度。节点创建后，代码与笔画数据已嵌入场景。已用 Houdini 22.0.429 测试。

| 名称 | 输出 | 原速参考 |
| --- | --- | --- |
| Fish | 129 点鱼身中线，eye、head、lat、pulse 控制眼位、方向与摆动。用 returning=True 切换回游 | 约 12 秒 |
| Flock | 15 只鸟、30 条翼线，width 表示笔宽，Alpha 表示着墨量 | 11 秒 |
| Drop | 墨滴下落和触纸变形网格，wet 表示含墨变化 | 约 1.7 秒 |
| Rain | 主墨滴与 34 个雨点，pscale 为半径，Alpha 为墨量，hero 标出主滴 | 约 3 秒 |
| River | 四条河岸及水路引导线，wet 表示展开程度，Alpha 控制显隐 | 约 15 秒 |
| Pine | 35 条松树枝干笔画，Pine.json 可改控制点、起笔时刻、行笔时长和墨量 | 约 11 秒 |
| Dragon | Form 为静态龙模，Motion 为脊柱、四肢、眼神、下颌与须的程序化运动。输出为驱动网格，不含 Otis 求解 | 14 秒 |

鱼、鸟、松使用纸面坐标，向右为正 X，向下为负 Y。龙头朝正 X，背朝正 Y。选中节点后在视口按 H 可查看整体。

### Otis 肌肉与软组织

[独立 HDA](Houdini/Otis/InkMuscleTissue.hda) 可用两点引导线驱动多组局部肌束。在上方 Python 环境执行 `import ink_otis`，用 `ink_otis.create()` 试用双层求解，或用 `ink_otis.dragon()` 生成带 28 组肌束和皮肤滑移的龙。详见[接线与参数说明](Houdini/Otis/README.md)。

## 遮罩与 Nuke

Masks 里的灰度 PNG 按原始数据读取，白色对应浓墨，黑色对应留白。MountainsFar、MountainsMid、Ridge、BanksNear 可独立分层。DragonHead 是独立龙首笔触。

PineTiming 与 Pine 对齐。将 PineTiming 的归一化灰度乘以 255 再除以 18，得到相对时间（秒）。用渐变阈值显露 Pine，背景以 Pine 为准。

将 Nuke/XuanInk.nk 作为节点组导入，接入灰度墨量图。节点读取红通道，默认输出暖纸墨色。打开 Output mask 可得到灰度墨量，输出的 Alpha 恒为 1。可调纸纤维扰动、渗化、留白和枯笔。已用 Nuke 17.1v3 测试。

- [SealBloom](Nuke/SealBloom.nk) 读取自备印章的红通道遮罩，输出预乘朱砂色和透明度。
- [MistLift](Nuke/MistLift.nk) 按输入画幅生成雾气散开的灰度遮罩和 Alpha。

两个节点均可设置 Start、Duration（帧）和 Texture。

## 程序化笔墨与 Blender

[笔墨生成器](Brushes/README.md) 包含分层山石、从 Houdini 曲线生成群鸟和松针、CUDA 浓墨扩散的调用示例。

在 Blender 5.3 对象模式运行 [sumi.py](Blender/sumi.py)，在游标处创建带墨色材质和形变关键帧的墨滴，从当前帧开始播放。可自行添加位移动画。保留场景的帧率、渲染器、灯光及相机。

## 独立拟音

[Foley](Foley) 下为 48 kHz、24 位立体声 WAV。InkImpact（首滴落墨）、DryBrush（枯笔）、WingPair（两次振翅）、RiverWind（水面风声）、PineWind（松风）、RainGust（风雨）、WaterReturn（回滴入水）和 SealPress（落印）取自工程内合成的效果声轨。每段单独调整了峰值与首尾淡变，混音时请重新设定音量。

## 琴箫

Instruments 下的五个 SFZ 可直接载入兼容采样器，保留 Guqin 和 Xiao 子目录。正调、黄钟调、凄凉调、泛音各七弦。箫含六个单音及三个独立气声。WAV 为单声道 48 kHz、24 位，使用原录音的单音长度，无循环。音源出处、改动和署名要求见 [Credits.txt](Instruments/Credits.txt)。
