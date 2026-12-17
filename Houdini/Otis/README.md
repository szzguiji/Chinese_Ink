# Otis 肌肉与软组织

[InkMuscleTissue.hda](InkMuscleTissue.hda) 是可单独安装的 SOP 数字资产。已在 Houdini 22.0.429 商业版验证，运行环境需提供 Otis 节点。内含两级原生 Otis Solver、四面体生成器和引导线示例。无需旧项目、磁盘缓存或外部 Python 包。

## 直接试用

1. 在 Houdini 中用 File → Import → Houdini Digital Asset 安装文件，或将 HDA 放入用户 Houdini 配置的 otls 目录。
2. 进入 Geometry，在 Tab 菜单创建 **Ink Muscle & Tissue (Otis)**。不接输入时显示两组会收缩的肌束。
3. 从 Start Frame 顺序播放。Output 可选 Both layers、Muscle、Tissue。红色为肌肉，浅色为覆在肌肉一侧的组织。更改拓扑、起始帧或材料后请回到起始帧重算。

## 连接自己的骨骼

把骨骼上的起止点转为两点折线，每条线对应一组肌束，接入第一个输入。求解期间保持图元数量、顺序及端点方向稳定。每根线必须有非零长度。可选控制量都写在 **Primitive** 上。

| 属性 | 类型 | 作用 |
| --- | --- | --- |
| restlength | float | 原长，默认取起始帧线长 |
| tension | float | 主动激活基值，默认 0.12。收缩时增强，拉长时减弱，最终限制在 0–1 |
| up | vector | 指向软组织的一侧，默认沿 Y。旋转或接近竖直时建议传入骨骼局部上向量，避免与线平行 |
| radius | float | 起始帧肌腹显示半径，默认约为原长的 12.65% |
| inertia | vector | 局部惯性位移，默认零。X 沿纤维，Y 朝软组织，Z 为侧向。各分量限于 ±0.025，再乘 Inertia Gain |

每束使用两层各 81 个点、192 个四面体。第一层以纤维激活和端点伸缩驱动，第二层跟随肌肉表面。Longitudinal Transfer 控制沿肌纤维方向的位移传递比例。Warm-up 控制渐入时间。Fiber Stiffness、Tissue Shape Stiffness 和两层的速度阻尼可单独调整。

求解在标准化局部空间内进行，轴向应变限制在 −17% 至 +15%。输出按引导线定位和缩放。Display Thickness 只影响映射后的粗细。每束独立，采用单向传递，不处理束间碰撞、骨碰撞或组织对肌肉的反作用。

输出带 muscle 和 tissue 图元组，以及 cell、layer、tpose 和 ot_disp 点属性。ot_disp 是局部求解位移，组织层已扣除整体惯性偏移。若要驱动其他角色的表皮，可将 Tissue 输出作为 Point Deform 的变形晶格，用对应静止帧作为静止晶格，按角色调整捕捉半径和权重。下方龙模的表皮绑定仅适配仓库内的龙。

## Python 调用与龙模

下载整个 Houdini 目录，在 Python Shell 中执行。下列入口可单独使用。脚本只在当前会话加载 HDA。跨会话打开场景前请确保新环境已安装同一 HDA。

```python
import sys
sys.path.insert(0, r"/path/to/Chinese_Ink/Houdini")
import ink_otis

demo = ink_otis.create(start=1)
# custom = ink_otis.create(hou.node("/obj/geo1/OUT_GUIDES"), start=1)
# skin = ink_otis.dragon(start=1, speed=1.0)
```

龙模入口生成 24 组躯干肌束和 4 组肢体肌束，默认动作 14 秒，沿用场景帧率。Motion 控制起始帧与速度。Attachments 提供动态附着线，Otis 保持 Both layers。显示 Motion 查看纯骨骼驱动，显示 OtisSkin 后切换 Skin Driver 比较肌肉或肌肉加组织。Deformation Gain 控制皮肤隆起和纵向滑移的幅度，设为 0 可回到骨骼形态。

验证时用三条外部引导线比较激活与关闭激活的结果，另在 24 fps 下逐帧检查龙模 336 帧的局部四面体体积。10,752 个四面体均未翻转。验证范围仅限这些测试动作。
