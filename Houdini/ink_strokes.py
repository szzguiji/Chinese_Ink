"""Extract pen samples from ink_assets Motion SOPs at their current time."""
import numpy as np

def strokes(node, kind):
    geo = node.geometry()
    keys = {"Flock": ("pressure", "wet"), "Pine": ("width", "ink", "touch", "stroke", "u")}
    xyz = np.array(geo.pointFloatAttribValues("P")).reshape(-1, 3)
    if kind == "Pine":
        xyz = xyz[:, :2]
    return np.column_stack([xyz] + [geo.pointFloatAttribValues(k) for k in keys[kind]])
