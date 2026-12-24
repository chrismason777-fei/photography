"""Convert pinned MakeHuman core OBJ + morph into a cropped, smoothed glTF bust."""
import bpy, bmesh, sys
from pathlib import Path
src, out = map(Path, sys.argv[sys.argv.index('--')+1:])
points, faces = [], []
group = ''
for line in (src/'base.obj').read_text().splitlines():
    words = line.split()
    if not words: continue
    if words[0]=='v': points.append(list(map(float, words[1:4])))
    if words[0]=='g': group=words[1]
    if words[0]=='f' and group=='body':
        faces.append([int(token.split('/')[0])-1 for token in words[1:]])
for line in (src/'asian-female-young.target').read_text().splitlines():
    if line.strip() and not line.startswith('#'):
        index,*delta=line.split()
        for axis,value in enumerate(delta): points[int(index)][axis]+=float(value)
# MakeHuman decimetres and Y up, Blender metres and Z up. Surface only.
faces=[face for face in faces if max(points[i][1] for i in face)>3.6]
indices=sorted({i for face in faces for i in face}); mapping={old:new for new,old in enumerate(indices)}
verts=[(points[i][0]/10,-points[i][2]/10,(points[i][1]+8.163)/10) for i in indices]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
mesh=bpy.data.meshes.new('MakeHuman portrait surface')
mesh.from_pydata(verts,[],[[mapping[i] for i in face] for face in faces]);mesh.update()
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=0.00001,plane_co=(0,0,1.19),plane_no=(0,0,1),clear_inner=True)
bm.to_mesh(mesh);bm.free()
obj=bpy.data.objects.new('CC0 Asian female preset bust',mesh);bpy.context.collection.objects.link(obj)
for p in mesh.polygons:p.use_smooth=True
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
mod=obj.modifiers.new('Portrait surface smooth','SUBSURF');mod.levels=1
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_apply=True)
