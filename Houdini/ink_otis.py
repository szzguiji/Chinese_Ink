"""Reusable Otis SOP and optional binding to the procedural dragon."""
from pathlib import Path
import hou
import ink_assets

LIB = Path(__file__).resolve().parent / "Otis"
ASSET = LIB / "InkMuscleTissue.hda"
TYPE = "ink::muscle_tissue::1.0"


def install():
    """Load this definition for the current Houdini session only."""
    if not ASSET.is_file():
        raise FileNotFoundError(ASSET)
    definition = hou.sopNodeTypeCategory().nodeType(TYPE)
    if definition is None:
        hou.hda.installFile(ASSET.as_posix(), change_oplibraries_file=False)
    else:
        current = definition.definition().libraryFilePath()
        if current != "Embedded" and Path(current).resolve() != ASSET.resolve():
            raise hou.OperationFailed("A different Ink Muscle & Tissue library is active.")


def create(guides=None, start=1):
    """Connect a SOP of two-point lines, or make a standalone animated example."""
    install()
    if guides is None:
        parent = hou.node("/obj").createNode("geo", "Ink_Otis")
        parent.moveToGoodPosition()
    else:
        if guides.type().category() != hou.sopNodeTypeCategory():
            raise TypeError("guides must be a SOP")
        parent = guides.parent()
    solver = parent.createNode(TYPE, "Otis")
    if guides is not None:
        solver.setInput(0, guides)
    solver.parm("startframe").set(int(start))
    solver.moveToGoodPosition()
    if guides is None:
        solver.setDisplayFlag(True)
        solver.setRenderFlag(True)
    return solver


def dragon(start=1, speed=1.0):
    """Create an independent dragon with 28 live Otis bundles. Returns its skin SOP."""
    install()
    motion = ink_assets.create("Dragon", start=int(start), speed=speed)
    geo = motion.parent()
    guide = geo.createNode("python", "Attachments")
    guide.addSpareParmTuple(hou.FloatParmTemplate("seconds", "Local seconds", 1))
    guide.parm("seconds").set(motion.parm("seconds"))
    parts = ["Dragon/drive.py", "Dragon/limbs.py", "Otis/dragon_guides.py"]
    guide.parm("python").set("\n".join(ink_assets.source(p) for p in parts))
    solver = create(guide, start)
    solver.parm("startframe").setExpression('int(ch("../Motion/startframe"))', hou.exprLanguage.Hscript)
    skin = geo.createNode("python", "OtisSkin")
    skin.setInput(0, motion.inputs()[0])
    skin.setInput(1, solver)
    skin.addSpareParmTuple(hou.FloatParmTemplate("seconds", "Local seconds", 1))
    skin.parm("seconds").set(motion.parm("seconds"))
    skin.addSpareParmTuple(hou.MenuParmTemplate("skinlayer", "Skin Driver",
                           ("muscle", "tissue"), ("Muscle", "Muscle + Tissue"), default_value=1))
    skin.addSpareParmTuple(hou.FloatParmTemplate("skingain", "Deformation Gain", 1,
                           default_value=(1.,), min=0., max=2., min_is_strict=True))
    code = motion.parm("python").rawValue()
    marker = "bulge=np.zeros(4)"
    if code.count(marker) != 1:
        raise hou.OperationFailed("Use a matching Dragon/deform.py for the Otis skin binding.")
    skin.parm("python").set(code.replace(marker, ink_assets.source("Otis/dragon_skin.py")))
    skin.setDisplayFlag(True)
    skin.setRenderFlag(True)
    geo.layoutChildren()
    return skin
