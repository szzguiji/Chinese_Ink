"""Houdini Python Shell: import ink_assets as ink; ink.create('Flock')."""
from pathlib import Path
import json
import hou

BASE = Path(__file__).resolve().parent
KINDS = ("Dragon", "Fish", "Flock", "Drop", "Pine", "Rain", "River")


def source(name):
    return (BASE / name).read_text(encoding="utf-8-sig")


def form(kind):
    if kind == "Dragon":
        return source("Dragon/form.py")
    header = """import hou
g = hou.pwd().geometry()
def stroke(points):
    curve = g.createPolygon()
    curve.setIsClosed(False)
    for pt in g.createPoints(points):
        curve.addVertex(pt)
"""
    if kind == "Fish":
        return header + "stroke([(j/128, 0, 0) for j in range(129)])"
    if kind == "Flock":
        return header + """
for i in range(15):
    for side in (-1, 1):
        stroke([(j/22, side, i) for j in range(23)])
"""
    if kind == "Drop":
        return header + """
from math import sin, cos, pi
n = 96
g.createPoints([(cos(j*2*pi/n), sin(i*pi/256), sin(j*2*pi/n))
                for i in range(-128, 129) for j in range(n)])
g.createPolygons([(i*n+j, (i+1)*n+j, (i+1)*n+(j+1)%n, i*n+(j+1)%n)
                  for i in range(256) for j in range(n)])
"""
    if kind == "Rain":
        return header + "g.createPoints([(i, 0, 0) for i in range(35)])"
    if kind == "River":
        return header + "for i in range(4): stroke([(x*10., i, 0.) for x in range(161)])"
    paths = json.loads(source("Pine.json"))
    return header + "paths = " + repr(paths) + """
import numpy as np
names = ['u', 'radius', 'start', 'duration', 'strength', 'stroke']
for name in names:
    g.addAttrib(hou.attribType.Point, name, 0.)
for k, (start, duration, load, path) in enumerate(paths):
    a = np.array(path, float)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:,:2], axis=0), axis=1))]
    u = np.linspace(0, 1, round(length[-1]*1.6)+1)
    xyz = np.array([np.interp(u*length[-1], length, r) for r in a.T]).T
    for _ in range(8):
        xyz[1:-1] = .24*xyz[:-2]+.52*xyz[1:-1]+.24*xyz[2:]
    line = g.createPolygon()
    line.setIsClosed(False)
    pts = g.createPoints([(float(x), -float(y), 0.) for x,y,w in xyz])
    for pt, (_, _, width), q in zip(pts, xyz, u):
        line.addVertex(pt)
        for name, value in zip(names, [q, width/2, start, duration, load/255., k]):
            pt.setAttribValue(name, float(value))
"""


def create(kind, start=1, speed=1.0, returning=False):
    """Add one independent Geometry object and return its Motion SOP."""
    if kind not in KINDS:
        raise ValueError(KINDS)
    body = form(kind)
    dragon = kind == "Dragon"
    code = ("\n".join(source("Dragon/" + name + ".py")
                      for name in ("drive", "limbs", "deform"))
            if dragon else source(kind + ".vfl"))
    obj = hou.node("/obj").createNode("geo", "Ink_" + kind)
    base = obj.createNode("python", "Form")
    base.parm("python").set(body)
    anim = obj.createNode("python" if dragon else "attribwrangle", "Motion")
    anim.setInput(0, base)
    group = anim.parmTemplateGroup()
    folder = hou.FolderParmTemplate("playback", "Ink Motion")
    for key, label, val in (("startframe", "Start frame", start),
                            ("playspeed", "Speed", speed),
                            ("seconds", "Local seconds", 0)):
        folder.addParmTemplate(hou.FloatParmTemplate(key, label, 1, default_value=(float(val),)))
    if kind == "Fish":
        folder.addParmTemplate(hou.ToggleParmTemplate("returning", "Return swim", default_value=returning))
    group.append(folder)
    anim.setParmTemplateGroup(group)
    anim.parm("seconds").setExpression('max(0, ($FF-ch("startframe"))*ch("playspeed")/$FPS)',
                                       hou.exprLanguage.Hscript)
    anim.parm("python" if dragon else "snippet").set(code)
    anim.setDisplayFlag(True)
    anim.setRenderFlag(True)
    obj.layoutChildren()
    obj.moveToGoodPosition()
    return anim
