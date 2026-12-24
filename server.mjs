import http from 'node:http';
import { createReadStream } from 'node:fs';
import { stat, realpath } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const publicDir = fileURLToPath(new URL('./public/', import.meta.url));
const types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.mp4':'video/mp4','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.vtt':'text/vtt; charset=utf-8','.srt':'text/plain; charset=utf-8','.ttf':'font/ttf','.txt':'text/plain; charset=utf-8'};
export function createServer({root=publicDir}={}) {
  const rootPath=path.resolve(root);
  return http.createServer(async (req,res)=>{
    if(req.method!=='GET'&&req.method!=='HEAD'){res.writeHead(405,{'Allow':'GET, HEAD'});res.end();return;}
    try{
      let urlPath=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
      if(urlPath==='/')urlPath='/index.html';
      if(urlPath.includes('\0'))throw Error('Invalid path');
      const filename=path.resolve(rootPath,'.'+urlPath);
      if(filename!==rootPath&&!filename.startsWith(rootPath+path.sep)){res.writeHead(403);res.end();return;}
      const metadata=await stat(filename);
      const actual=await realpath(filename);
      if(!actual.startsWith(await realpath(rootPath)+path.sep)){res.writeHead(403);res.end();return;}
      if(!metadata.isFile()){res.writeHead(404);res.end('Not found');return;}
      const headers={'Content-Type':types[path.extname(filename).toLowerCase()]||'application/octet-stream','Accept-Ranges':'bytes','X-Content-Type-Options':'nosniff','Cache-Control':'no-cache'};
      let start=0,end=metadata.size-1,status=200;
      if(req.headers.range){
        const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
        if(!m||(!m[1]&&!m[2])){res.writeHead(416,{'Content-Range':`bytes */${metadata.size}`});res.end();return;}
        if(m[1]){start=Number(m[1]);end=m[2]?Math.min(Number(m[2]),end):end;}
        else start=Math.max(0,metadata.size-Number(m[2]));
        if(!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start<0||end<start||start>=metadata.size){res.writeHead(416,{'Content-Range':`bytes */${metadata.size}`});res.end();return;}
        status=206;headers['Content-Range']=`bytes ${start}-${end}/${metadata.size}`;
      }
      headers['Content-Length']=metadata.size===0?0:end-start+1;
      res.writeHead(status,headers);
      if(req.method==='HEAD'||metadata.size===0){res.end();return;}
      const stream=createReadStream(filename,{start,end});
      stream.on('error',()=>res.destroy());
      res.on('close',()=>stream.destroy());stream.pipe(res);
    }catch(error){
      if(!res.headersSent){res.writeHead(error.code==='ENOENT'?404:400,{'Content-Type':'text/plain; charset=utf-8'});res.end(error.code==='ENOENT'?'Not found':'Invalid request');}
      else res.destroy();
    }
  });
}
if(process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){
  const port=Number(process.env.PORT||3000),host='127.0.0.1';
  const server=createServer();
  server.on('error',err=>{console.error(err.code==='EADDRINUSE'? 'Port already in use. Run PORT=3001 npm start.':err);process.exitCode=1;});
  server.listen(port,host,()=>console.log(`Math Learning Hub is running at http://localhost:${server.address().port}\nPress Ctrl+C to stop.`));
}
