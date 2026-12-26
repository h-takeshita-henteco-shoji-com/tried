import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.', import.meta.url)));
const images={};
for(const ref of ['standing','portrait','daylight']){
  images[ref]='data:image/jpeg;base64,'+readFileSync('references/'+ref+'.jpg','base64');
}
for(const person of ['A','B1','B2']){
  for(const angle of ['front','side','back']){
    const key=person+'-'+angle;
    const data=execFileSync('cwebp',['-quiet','-lossless','../306/views/'+key+'.png','-o','-'],{maxBuffer:8*1024*1024});
    images[key]='data:image/webp;base64,'+data.toString('base64');
  }
}
const html=readFileSync('index.html','utf8');
const marker=/<script id="images" type="application\/json">[^<]*<\/script>/;
if(!marker.test(html))throw Error('Missing image section');
writeFileSync('index.html',html.replace(marker,'<script id="images" type="application/json">'+JSON.stringify(images)+'</script>'));
