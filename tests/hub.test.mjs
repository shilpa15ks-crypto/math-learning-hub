import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, stat } from 'node:fs/promises';
import { once } from 'node:events';
import { createServer } from '../server.mjs';
const root=new URL('../public/',import.meta.url);
const readJson=async p=>JSON.parse(await readFile(new URL(p,root),'utf8'));

test('topic catalog and lesson data are valid and reference local media',async()=>{
  const topics=await readJson('content/topics.json');
  assert.ok(topics.length>0);
  const ids=new Set();
  for(const topic of topics){
    assert.ok(topic.id && topic.title && !ids.has(topic.id));ids.add(topic.id);
    const lesson=await readJson(topic.lessonFile);
    assert.equal(lesson.id,topic.id);
    assert.ok(lesson.chapters[0].time===0);
    lesson.chapters.forEach((chapter,i)=>{
      assert.ok(chapter.time>=0 && chapter.time<lesson.durationSeconds);
      if(i)assert.ok(chapter.time>lesson.chapters[i-1].time);
    });
    for(const media of [lesson.video,lesson.poster,lesson.captions]){
      assert.ok((await stat(new URL(media,root))).size>0);
    }
    for(const q of lesson.questions){
      assert.ok(q.prompt&&q.explanation&&q.formula);
      assert.ok(q.options.length>=2&&Number.isInteger(q.answer)&&q.answer>=0&&q.answer<q.options.length);
      assert.equal(new Set(q.options).size,q.options.length);
    }
  }
});

test('first lesson answer key matches the mathematical counts',async()=>{
  const lesson=await readJson('content/permutations-combinations.json');
  assert.equal(lesson.questions.length,10);
  assert.deepEqual(lesson.questions.map(q=>Number(q.options[q.answer])),[12,24,120,10,20,16,24,30,48,72]);
});

test('local server serves app, topic JSON, captions and supports video ranges',async t=>{
  const server=createServer();
  server.listen(0,'127.0.0.1');await once(server,'listening');
  t.after(()=>server.close());
  const base='http://127.0.0.1:'+server.address().port;
  const home=await fetch(base+'/');assert.equal(home.status,200);
  assert.match(await home.text(),/Math Learning Hub/);
  const catalog=await fetch(base+'/content/topics.json');assert.equal(catalog.status,200);
  assert.equal((await catalog.json())[0].id,'permutations-combinations');
  const video=await fetch(base+'/media/permutations-combinations.mp4',{headers:{Range:'bytes=0-99'}});
  assert.equal(video.status,206);assert.equal(video.headers.get('content-type'),'video/mp4');
  assert.equal((await video.arrayBuffer()).byteLength,100);
  const invalid=await fetch(base+'/media/permutations-combinations.mp4',{headers:{Range:'bytes=999999999999-'}});
  assert.equal(invalid.status,416);await invalid.arrayBuffer();
  const captions=await fetch(base+'/media/permutations-combinations.vtt');assert.match(await captions.text(),/^WEBVTT/);
  const unavailable=await fetch(base+'/missing.json');assert.equal(unavailable.status,404);await unavailable.text();
  const method=await fetch(base+'/',{method:'POST'});assert.equal(method.status,405);await method.text();
  const outside=await fetch(base+'/%2e%2e%2fserver.mjs');assert.equal(outside.status,403);await outside.text();
});
