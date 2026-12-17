from pathlib import Path
from PIL import Image
import numpy as np

P = Path(__file__).resolve().parent


def mat4(matrix):
    return np.float32(matrix).T.copy().tobytes()


def unit(vector):
    return vector / np.linalg.norm(vector)


def cam(x, y, z, dx, dy, dz, mm):
    position = np.asarray([x, y, z])
    w = unit(position - np.asarray([dx, dy, dz]))
    right = unit(np.cross([0, 1, 0], w))
    matrix = np.eye(4)
    matrix[:3, :3] = np.stack([right, np.cross(w, right), w]).T
    matrix[:3, 3] = position
    return matrix, mm


import moderngl as gl

vs = """#version 330
in vec3 pos,nor,col; in float kind; in vec2 uv;
out vec3 W,N,C,loc,lightcoord; out vec2 tc; flat out int mat;
uniform mat4 pv,m,lightview;
void main(){
 vec4 world=m*vec4(pos,1.);
 W=world.xyz;N=mat3(m)*nor;C=col;tc=uv;mat=int(kind+.5);loc=pos;lightcoord=(lightview*world).xyz*.5+.5;
 gl_Position=pv*world;
}"""
fs = """#version 330
in vec3 W,N,C,loc,lightcoord;in vec2 tc;flat in int mat;
uniform sampler2D decals;uniform sampler2DShadow shadows;
uniform vec3 eye;uniform float activeLevel;uniform vec3 accent;
out vec4 f;
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
void main(){
 if(mat==3){vec4 ink=texture(decals,tc);if(ink.a<.5)discard;f=vec4(ink.rgb,1.);return;}
 vec3 n=normalize(N+1e-8);vec3 V=normalize(eye-W);
 if(dot(n,V)<0.) n=-n;
 vec3 L=normalize(vec3(-.42,.42,.91));
 vec3 R=reflect(-V,n);
 float diff=dot(n,L);float facing=clamp(dot(n,V),0.,1.);
 float fr=pow(1.-facing,2.65);
 vec3 shadow=lightcoord;
 shadow.z-=mix(.00065,.003,1.-max(0.,diff));
 float visibility=.25*(textureOffset(shadows,shadow,ivec2(1,1))+textureOffset(shadows,shadow,ivec2(-1,1))+textureOffset(shadows,shadow,ivec2(1,-1))+textureOffset(shadows,shadow,ivec2(-1,-1)));
 float lit=(.165*smoothstep(.09,.15,diff)+.145*smoothstep(.49,.52,diff)+.30*max(0.,diff));
 vec3 albedo=C*(vec3(.42,.46,.58)+vec3(1.,.95,.868)*lit*(.19+.81*visibility));
 vec3 cool=vec3(.40,.68,.97),hot=vec3(1.,.21,.29);
 float upper=smoothstep(.05,.42,W.y);
 float gloss=.09*smoothstep(.61,.85,R.z)+.13*smoothstep(.81,.825,R.z);
 float gloss2=.51*smoothstep(.50,.97,dot(R,L))+.18*smoothstep(.95,.97,dot(R,L));
 if(mat==1){
  albedo+=vec3(.32,.42,.61)*(.23*gloss+.102*gloss2);
  albedo+=.02*vec3(.6,.8,1.)*hash(floor(loc.xy*790.));
 }
 if(mat==2){
  albedo+=vec3(.48,.53,.62)*(.56*gloss+.6*gloss2)*visibility;
  albedo+=.052*(hash(floor(loc.yx*vec2(968.,26.)))-.5);
 }
 float rim=fr+.38*smoothstep(.9,.93,R.x);
 albedo+=cool*(.28*rim+.076*upper)*(.61+.39*visibility)+hot*.105*max(0.,n.x)*smoothstep(.07,.52,W.z);
 if(mat==7)albedo=C*(.653+.59*activeLevel);
 else albedo+=.15*accent*activeLevel;
 f=vec4(albedo,1.);
}"""
quad = """#version 330
out vec2 st;
void main(){vec2 a=vec2((gl_VertexID<<1)&2,gl_VertexID&2);st=vec2(a.x,1.-a.y);gl_Position=vec4(a*2.-1.,0.,1.);}"""
post = """#version 330
in vec2 st;
out vec4 f;uniform sampler2D raw,depth;uniform vec2 inv;
float z(vec2 p){return .042/(1.000105-texture(depth,p).r);}
void main(){
 vec3 col=texture(raw,st).rgb;float mid=z(st);vec2 s=inv*vec2(1.7);
 float lo=min(min(z(st+vec2(s.x,0.)),z(st-vec2(s.x,0.))),min(z(st+vec2(0.,s.y)),z(st-vec2(0.,s.y))));
 float edge=smoothstep(.006,.017,(mid-lo)/mid);
 vec2 delta=st-.5;float vignette=1.-.565*dot(delta,delta);
 col=mix(col,vec3(.013,.02,.045),edge*.82);
 f=vec4(vignette*col,1.);
}"""
depthvs = """#version 330
in vec3 pos;uniform mat4 lightview,m;
void main(){gl_Position=lightview*m*vec4(pos,1.);}"""
depthfs = """#version 330
void main(){}"""


class GPU:
    def __init__(self, geo, w=3840, h=2160):
        c = self.c = gl.create_standalone_context()
        p = self.p = c.program(vertex_shader=vs, fragment_shader=fs)
        postp = self.post = c.program(vertex_shader=quad, fragment_shader=post)
        d = self.dep = c.program(vertex_shader=depthvs, fragment_shader=depthfs)
        self.w, self.h = w, h
        self.mesh = {}
        self.smesh = {}
        for k, arr in geo.items():
            buf = c.buffer(arr.tobytes())
            self.mesh[k] = c.vertex_array(
                p, [(buf, "3f 3f 3f 1f 2f", "pos", "nor", "col", "kind", "uv")]
            )
            self.smesh[k] = c.vertex_array(d, [(buf, "3f 36x", "pos")])
        self.quad = c.vertex_array(postp, [])
        im = Image.open(P / "Decals.png")
        self.atlas = c.texture(im.size, 4, im.tobytes())
        self.atlas.build_mipmaps()
        self.atlas.use(2)
        p["decals"] = 2
        self.z = c.depth_texture((w, h))
        self.z.compare_func = ""
        self.z.filter = (gl.NEAREST, gl.NEAREST)
        self.tex = c.texture((w, h), 4)
        self.shadow = c.depth_texture((2048, 2048))
        self.shadow.compare_func = "<="
        self.shadow.repeat_x = False
        self.shadow.repeat_y = False
        self.sfb = c.framebuffer(depth_attachment=self.shadow)
        self.raw = c.framebuffer([self.tex], self.z)
        self.screen = c.framebuffer([c.texture((w, h), 4)])
        light = cam(-0.42, 0.42, 0.91, 0, 0, 0, 50)[0]
        shadowcam = np.diag([0.693, 0.693, -0.388, 1.0]) @ np.linalg.inv(light)
        p["lightview"].write(mat4(shadowcam))
        d["lightview"].write(mat4(shadowcam))
        postp["raw"] = 0
        postp["depth"] = 1
        postp["inv"].value = (1.0 / w, 1.0 / h)
        p["shadows"] = 3

    def render(self, camera, objects):
        c = self.c
        p = self.p
        d = self.dep
        pose, mm = camera
        proj = np.zeros((4, 4))
        proj[0, 0] = mm / 18
        proj[1, 1] = mm / 18 * self.w / self.h
        proj[2, 2] = -1.00021002
        proj[2, 3] = -0.08400882
        proj[3, 2] = -1
        c.enable(gl.DEPTH_TEST)
        self.sfb.use()
        self.sfb.clear()
        for nm, (key, m, level) in objects.items():
            d["m"].write(mat4(m))
            self.smesh[key].render()
        self.raw.use()
        self.raw.clear()
        self.atlas.use(2)
        self.shadow.use(3)
        p["eye"].value = tuple(pose[:3, 3])
        p["pv"].write(mat4(proj @ np.linalg.inv(pose)))
        for nm, (key, m, level) in objects.items():
            p["m"].write(mat4(m))
            p["activeLevel"].value = float(level)
            p["accent"].value = {
                "Brake": (1.0, 0.128, 0.19),
                "Clutch": (0.1, 0.57, 1.0),
                "Throttle": (0.1, 1.0, 0.62),
            }.get(key, (0.0, 0.0, 0.0))
            self.mesh[key].render()
        self.screen.use()
        c.disable(gl.DEPTH_TEST)
        self.tex.use(0)
        self.z.use(1)
        self.quad.render(vertices=3)
        return (
            self.transfer(self.screen)
            if hasattr(self, "transfer")
            else self.screen.read(components=4, alignment=1)
        )
