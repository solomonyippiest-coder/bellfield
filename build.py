"""Packs everything into one playable page: python3 build.py  ->  index.html"""
import gzip, base64, json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('src/bell.html').read()
three=open('lib/three.min.js').read().replace('//# sourceMappingURL=three.min.js.map','')
peer=open('lib/peerjs.min.js').read().split('//# sourceMappingURL')[0]
gltf=open('lib/gltf-bundle.js').read()
assets=open('assets/media.js').read()+open('assets/extra.js').read()
assets+=';ASSETS.hear="data:image/jpeg;base64,%s";'%base64.b64encode(open('sculpt/hear.jpg','rb').read()).decode()
models=open('assets/models.js').read()
for k in 'ape apelo hand lurker seeker jebodie stilt man bell shade grab same lamp'.split():
    models+=';ASSETS.models.%s="%s"'%(k,base64.b64encode(open('sculpt/models/%s.glb'%k,'rb').read()).decode())
i=s.index("<script>\n'use strict';"); j=s.index("</script>",i); main=s[i+len('<script>'):j]
head=s[:i]; tail=s[j+len('</script>'):]
for k in ('THREE','PEER','ASSETS'): head=head.replace('<script>/*%s*/</script>\n'%k,'')
payload=base64.b64encode(gzip.compress(json.dumps([three,peer,gltf,assets,models,main]).encode(),9)).decode()
boot='''<script>
// The game (three.js + PeerJS + textures + code) is stored compressed inside this page so the file stays small; it unpacks itself here.
(async function(){
  var n=document.getElementById("note");window.__stage="unpacking";
  try{
    if(typeof DecompressionStream==="undefined")throw new Error("this browser is too old (needs DecompressionStream); use a current Chrome, Edge, Firefox, Safari 16.4+ or the Quest browser");
    var bin=atob("%s"),u=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);
    var text=await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
    var parts=JSON.parse(text);
    for(var k=0;k<parts.length;k++){var el=document.createElement("script");el.textContent=parts[k];document.head.appendChild(el);}
  }catch(e){window.__err="unpack failed: "+(e&&e.message||e);n.style.color="#ff7a6a";n.textContent="Error: "+window.__err;}
})();
</script>'''%payload
out=head+boot+tail
open('index.html','w').write(out); print('size',len(out))
