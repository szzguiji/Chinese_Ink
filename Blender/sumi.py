"""Run in Object Mode. Adds one animated ink drop with a Principled material."""
import bpy

def create(start=1, location=(0,0,0)):
    if bpy.context.mode != 'OBJECT':
        raise RuntimeError("Switch to Object Mode")
    fps=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=96,location=location)
    o=bpy.context.object;o.name="Sumi"
    for v in o.data.vertices:
     a=v.co.z;v.co.x*=1-.14*a;v.co.y*=1-.14*a;v.co.z+=.23*max(a,0)**7
    bpy.ops.object.shade_smooth()
    mat=bpy.data.materials.new('Lampblack');mat.use_nodes=True
    n=mat.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(.003,.005,.006,1)),('Roughness',.118),('IOR',1.338),('Transmission Weight',.12)]:n.inputs[k].default_value=v
    o.data.materials.append(mat)
    for f,a,b in [(1,.96,1),(22,.99,.98),(34,.91,1.13),(36,.92,1.1),(37,1.08,.85),(38,1.32,.46),(39,1.59,.131)]:
     o.scale=(a,a,b);o.keyframe_insert(data_path='scale',frame=start+(f-1)*fps/24)

    return o

if __name__ == "__main__":
    create(bpy.context.scene.frame_current, bpy.context.scene.cursor.location)
