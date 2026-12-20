# /// script
# dependencies = ["plotly", "manifold3d", "trimesh", "scipy"]
# ///
import plotly.graph_objects as go
from rack import rack, block, seat, floor, thickness, out, rear_stop

fig = go.Figure()
def draw(shape, color, name):
    raw = shape.to_mesh()
    x,y,z = raw.vert_properties[:,:3].T
    i,j,k = raw.tri_verts.T
    fig.add_mesh3d(x=x,y=y,z=z,i=i,j=j,k=k,color=color,name=name,
                   flatshading=True,hoverinfo="name",lighting=dict(ambient=.55,diffuse=.8))
base, top = rack()
draw(base,'#446277','Frame')
draw(top.translate((0,0,seat)),'#e89936','Upper shelf')
for label,w,d,h,y,z in [('8 Ah',101.6,182.88,109.22,rear_stop,floor),('7.5 Ah',94,165,80,rear_stop,seat+thickness)]:
    draw(block(54,d-6,15,0,y-(d-6)/2,z,5)+block(w,d,h-15,0,y-d/2,z+15,10),'#33373d',label+' estimate')
    draw(block(56,2,10,0,y-d,z+h-22,.8),'#c4d848',label)
axis=dict(visible=False)
for trace in fig.data[2:]:
    trace.visible=False
fig.update_layout(margin=dict(l=0,r=0,t=0,b=0),
    scene=dict(xaxis=axis,yaxis=axis,zaxis=axis,aspectmode='data',camera=dict(eye=dict(x=1.35,y=-1.9,z=1.05))),
        paper_bgcolor='#f2f5f6',scene_bgcolor='#f2f5f6')
views = [("Rack",[True,True]+[False]*4),("Packs",[True]*6),("Frame",[True]+[False]*5),("Shelf",[False,True]+[False]*4)]
choices = [dict(label=n,method="restyle",args=[{"visible":v}]) for n,v in views]
fig.update_layout(margin_t=54,updatemenus=[dict(type="buttons",direction="right",buttons=choices,x=1,y=1.09)])
fig.write_html(out/'assembly.html',config=dict(displaylogo=False,displayModeBar=False,responsive=True))
