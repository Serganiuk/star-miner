"""Draws the pictures of places (site/img/s-*.webp): stations, gateways, cities, outposts. Run by hand after a change: python3 scripts/scenes/draw.py [name ...]
Our own simple models, one for each kind of place, not copies of the places in the game."""
import base64, io, os, sys
from PIL import Image, ImageEnhance
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "site", "img")
W, H = 528, 352
GROUND = {"ice": ((.78, .86, .93), (.42, .55, .66), (.42, .62, .88)), "sand": ((.68, .5, .32), (.42, .29, .18), (.85, .58, .36)), "grey": ((.5, .48, .45), (.27, .26, .26), (.36, .42, .62)), "red": ((.56, .3, .2), (.28, .15, .12), (.9, .42, .24))}
PLANET = {"hurston": ((.5, .34, .2), (.24, .17, .13), (.95, .66, .38), .5), "microtech": ((.75, .84, .92), (.22, .42, .56), (.35, .68, 1.), 1.), "arccorp": ((.46, .25, .17), (.2, .13, .12), (1., .55, .32), .35), "crusader": ((.86, .62, .55), (.62, .4, .42), (1., .66, .62), .6), "pyro": ((.46, .24, .16), (.19, .11, .1), (1., .45, .2), .3), "other": ((.42, .43, .46), (.2, .22, .26), (.45, .6, .9), .4)}
S = {"lag-stanton": (0, 0, *GROUND["grey"][:2], (.25, .5, 1.)), "lag-pyro": (0, 0, *GROUND["grey"][:2], (1., .38, .16)), "lag-nyx": (0, 0, *GROUND["grey"][:2], (.55, .32, 1.)), "gate": (2, 0, *GROUND["grey"][:2], (.2, .5, 1.)), "aster": (3, 0, *GROUND["grey"][:2], (.4, .45, .9)),
     "city-area18": (4, 0, *GROUND["grey"][:2], (.95, .48, .34)), "city-lorville": (4, 1, *GROUND["sand"]), "city-newbabbage": (4, 2, *GROUND["ice"]), "city-orison": (4, 3, *GROUND["grey"][:2], (.95, .66, .74))}
S.update({f"orbit-{k}": (1, v[3], *v[:3]) for k, v in PLANET.items()})
S.update({f"{k}-{g}": (5, i, *c) for i, k in enumerate(("mine", "lab", "scrap", "farm", "shack")) for g, c in GROUND.items()})
JS = """([src,w,h])=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('webgl',{preserveDrawingBuffer:true});const mk=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))throw g.getShaderInfoLog(x);return x};const p=g.createProgram();g.attachShader(p,mk(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}'));g.attachShader(p,mk(g.FRAGMENT_SHADER,src));g.linkProgram(p);g.useProgram(p);const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(p,0,'a');g.vertexAttribPointer(g.getAttribLocation(p,'a'),2,g.FLOAT,false,0,0);
window.shoot=(k,v,A,B,S)=>{const u=n=>g.getUniformLocation(p,n);g.uniform2f(u('S'),w,h);g.uniform1f(u('K'),k);g.uniform1f(u('V'),v);g.uniform3f(u('A'),...A);g.uniform3f(u('B'),...B);g.uniform3f(u('Sky'),...S);g.enable(g.SCISSOR_TEST);for(let y=0;y<h;y+=44){g.scissor(0,y,w,44);g.drawArrays(g.TRIANGLES,0,3);g.finish()}return c.toDataURL('image/png')}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); g = b.new_page(); g.set_default_timeout(0)
    g.evaluate(JS, [open(os.path.join(HERE, "scene.frag"), encoding="utf-8").read(), W, H])
    for n in sys.argv[1:] or S:
        k, v, a, c, s = S[n]; im = Image.open(io.BytesIO(base64.b64decode(g.evaluate("a=>window.shoot(...a)", [k, v, a, c, s]).split(",")[1]))).convert("RGB")
        im = ImageEnhance.Color(im.point([max(0, min(255, round((x / 255 - .5) * 1.22 * 255 + 118))) for x in range(256)] * 3)).enhance(1.22)
        im.save(os.path.join(OUT, f"s-{n}.webp"), quality=80, method=6); print(n, flush=True)
    b.close()
