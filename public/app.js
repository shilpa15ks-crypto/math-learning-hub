import {normalizeQuiz,recordAnswer,advanceQuiz,previousQuestion,scoreQuiz} from './quiz-state.js';
const main = document.querySelector('#main');
const navigation = document.querySelector('#navigation');
const breadcrumb = document.querySelector('#breadcrumb');
const menu = document.querySelector('#menu-btn');
const sidebar = document.querySelector('.sidebar');
const STORAGE_KEY = 'math-learning-hub-v1';
let topics = [];
const cache = new Map();
let routeVersion = 0;
let positionSaver = null;
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' })[c]);
const safeUrl = value => escapeHtml(value);
const fmt = seconds => `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, '0')}`;
const percent = (a,b) => b ? Math.max(0, Math.min(100, Math.round(a/b*100))) : 0;
let memory = {};
function readStorage() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}') || {}; }
  catch { return memory; }
}
function getProgress(id) {
  const all = readStorage();
  const value = all[id] || {};
  return {...value,position: Number(value.position) || 0, furthest: Number(value.furthest) || 0,
    quiz:{index: 0, answers: [], finished: false, ...value.quiz}};
}
function updateProgress(id, update) {
  const all = readStorage();
  all[id] = {...getProgress(id), ...update};
  memory = all;
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(all)); } catch {}
  return all[id];
}
async function getJson(path) {
  const res = await fetch(path, {cache:'no-cache'});
  if (!res.ok) throw Error('Unable to load '+path);
  return res.json();
}
function go(hash) {
  if (location.hash === hash) render();
  else location.hash = hash;
}
function closeMenu() {
  sidebar.classList.remove('open');
  menu.setAttribute('aria-expanded','false');
}
menu.addEventListener('click', () => {
  const open = sidebar.classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
});
function renderNav(activeId) {
  navigation.innerHTML = `<a class="nav-item" href="#home" ${!activeId?'aria-current="page"':''}><span class="nav-icon" aria-hidden="true">▦</span><span>All topics</span></a>
    ${topics.length?'<div class="nav-subtitle">TOPICS</div>':''}
    ${topics.map(t=>`<a class="nav-item nav-topic" href="#lesson/${encodeURIComponent(t.id)}" ${activeId===t.id?'aria-current="page"':''}><span class="nav-icon" aria-hidden="true">✦</span><span>${escapeHtml(t.title)}</span></a>`).join('')}`;
  navigation.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
}
function home() {
  breadcrumb.textContent = 'All topics';
  document.title = 'Math Learning Hub';
  renderNav(null);
  main.innerHTML = `<section class="welcome"><div class="welcome-content"><div class="kicker" style="color:#b9dfd1">YOUR MATH LIBRARY</div><h1>Make math click.</h1><p>Watch visual lessons, discover the logic behind the rules, and test what you know — at your own pace.</p></div><div class="hero-diagram" aria-hidden="true"><span>A</span><span>B</span><span>C</span></div></section>
    <div class="section-title"><h2>Explore topics</h2><span>${topics.length} ${topics.length === 1?'topic':'topics'}</span></div>
    <div class="topic-grid">${topics.map(t=>{
      const p=getProgress(t.id), hasProgress=!!p.activeModule || p.position>1 || p.quiz.answers.length>0;
      const complete=p.quiz.finished || (t.moduleCount && p.moduleCompletedCount===t.moduleCount);
      return `<a class="topic-card" href="#lesson/${encodeURIComponent(t.id)}">
        <div class="topic-poster"><img src="${safeUrl(t.poster)}" alt="Preview of ${escapeHtml(t.title)}"><span class="play-mark" aria-hidden="true">▶</span></div>
        <div class="topic-card-body">
          <div class="tag-row"><span class="tag green">${escapeHtml(t.category)}</span><span class="tag">${escapeHtml(t.duration)}</span></div>
          <h3>${escapeHtml(t.title)}</h3><p class="description">${escapeHtml(t.description)}</p>
          <div class="tag-row"><span class="tag orange">${escapeHtml(t.grade)}</span></div>
          ${hasProgress?`<div class="topic-progress"><span>${t.moduleCount&&p.activeModule?((p.moduleCompletedCount||0)+' of '+t.moduleCount+' concepts complete'):complete?'Practice completed':p.quiz.answers.length?'Practice in progress':'Video in progress'}</span>${!t.moduleCount&&p.position>1?`<span>Video: ${fmt(p.position)}</span>`:''}</div>`:''}
          <div class="topic-cta"><span>${hasProgress?'Continue learning':'Start lesson'}</span><span aria-hidden="true">→</span></div>
        </div></a>`;
    }).join('')}</div>`;
}
async function lesson(topic, view, version) {
  let data = cache.get(topic.id);
  if (!data) { data = await getJson(topic.lessonFile); cache.set(topic.id,data); }
  if (version !== routeVersion) return;
  breadcrumb.textContent = data.title;
  document.title = data.title + ' | Math Learning Hub';
  renderNav(topic.id);
  const tabs = [
    {id:'watch',title:data.modules?.length?'Concept videos':'Watch lesson'},
    {id:'concepts',title:'Key concepts'},
    {id:'practice',title:'Practice quiz'}
  ];
  main.innerHTML = `<div class="lesson-heading"><div><div class="kicker">${escapeHtml(data.eyebrow)}</div><h1>${escapeHtml(data.title)}</h1><p>${escapeHtml(data.description)}</p><div class="tag-row meta"><span class="tag green">${escapeHtml(data.level)}</span><span class="tag">${data.modules?.length?data.modules.length+' short videos':escapeHtml(data.duration)+' video'}</span><span class="tag">${data.modules?.length?data.modules.reduce((n,m)=>n+m.questions.length,0)+' concept questions':data.questions.length+' practice questions'}</span></div></div></div>
    <nav class="tabs" aria-label="Lesson sections">${tabs.map(t=>`<a href="#lesson/${encodeURIComponent(topic.id)}/${t.id}" class="tab ${view===t.id?'selected':''}" ${view===t.id?'aria-current="page"':''}>${t.title}</a>`).join('')}</nav>
    <section id="lesson-content"></section>`;
  const content = main.querySelector('#lesson-content');
  if (view==='practice') renderQuiz(data,content);
  else if (view==='concepts') renderConcepts(data,content);
  else if(data.modules?.length) renderModules(data,content);
  else renderWatch(data,content);
}
function renderModules(data, root) {
  const modules=data.modules, id=data.id;
  const key=m=>id+'/module/'+m.id;
  const completed=m=>m.questions.every((_,i)=>!!getProgress(key(m)).quiz.answers[i]);
  let index=Math.max(0,modules.findIndex(m=>m.id===getProgress(id).activeModule));
  function updateList() {
    const count=modules.filter(completed).length;
    updateProgress(id,{moduleCompletedCount:count});
    root.querySelector('#module-count').textContent=count+' / '+modules.length+' complete';
    root.querySelector('#course-fill').style.width=percent(count,modules.length)+'%';
    root.querySelectorAll('[data-module]').forEach((b,i)=>{
      b.querySelector('.module-status').textContent=completed(modules[i])?'✓':i===index?'▶':'○';
      b.classList.toggle('done',completed(modules[i]));
      b.setAttribute('aria-label',modules[i].title+(completed(modules[i])?', questions complete':''));
    });
  }
  function select(i, focus=false) {
    if(i<0||i>=modules.length)return;
    positionSaver?.(); positionSaver=null;
    index=i;
    const m=modules[i], k=key(m), p=getProgress(k);
    updateProgress(id,{activeModule:m.id});
    let state=normalizeQuiz(p.quiz,m.questions);
    let selected=state.answers[state.index]?.selected??null;
    let open=!!(p.videoDone||p.questionOpen||state.answers.some(Boolean));
    root.innerHTML=`<div class="lesson-grid module-grid">
      <div class="module-main">
        <section class="card player-card"><div class="module-heading"><div class="quiz-top"><span>Concept ${i+1} of ${modules.length}</span><span class="tag green">${fmt(m.durationSeconds)} video</span></div><h2 id="module-title" tabindex="-1">${escapeHtml(m.title)}</h2><p>${escapeHtml(m.description)}</p></div>
        <div class="video-wrap"><video controls playsinline preload="auto" aria-label="${escapeHtml(m.title)} video"><source src="${safeUrl(m.video)}" type="video/mp4"><track kind="captions" label="${escapeHtml(m.captionLabel||'English')}" srclang="en" src="${safeUrl(m.captions)}"> <a href="${safeUrl(m.video)}">Open the video</a></video></div>
        <div class="player-info module-controls"><p>Watch the video, then try the question just below.</p><button class="btn secondary" id="try-question">Try the question ↓</button></div></section>
        <section id="concept-question" class="card module-question" aria-live="polite"></section>
      </div>
      <aside class="card chapter-card module-list"><div class="chapter-head"><h3>Concept videos</h3><span id="module-count"></span></div><div class="progress-track course-progress"><div id="course-fill" class="progress-fill"></div></div><div class="chapter-list">${modules.map((item,j)=>`<button class="chapter-btn module-btn ${j===i?'active':''}" data-module="${j}" ${j===i?'aria-current="step"':''}><span class="module-number">${j+1}</span><span class="chapter-name">${escapeHtml(item.title)}<small>${fmt(item.durationSeconds)} · ${item.questions.length} ${item.questions.length===1?'question':'questions'}</small></span><span class="module-status" aria-hidden="true"></span></button>`).join('')}</div><button class="btn ghost full-review" id="full-review">Final practice quiz →</button></aside>
    </div>`;
    const video=root.querySelector('video'), panel=root.querySelector('#concept-question');
    function drawQuestion(shouldFocus=false) {
      panel.hidden=!open;
      if(!open)return;
      const q=m.questions[state.index], result=state.answers[state.index], checked=!!result;
      panel.innerHTML=`<div class="quiz-top"><span class="tag green">Try it yourself</span><span>Question ${state.index+1} of ${m.questions.length}</span></div>
      <h2 class="question" id="module-question-title" tabindex="-1">${escapeHtml(q.prompt)}</h2>
      <div class="option-grid" role="group" aria-labelledby="module-question-title">${q.options.map((o,j)=>`<button class="option ${checked?(j===q.answer?'correct':j===result.selected?'incorrect':''):selected===j?'selected':''}" data-option="${j}" aria-pressed="${(checked?result.selected:selected)===j}" ${checked?'disabled':''}><span class="option-letter">${'ABCD'[j]||j+1}</span><span>${escapeHtml(o)}</span></button>`).join('')}</div>
      ${checked?`<div class="feedback ${result.correct?'':'wrong'}" role="status"><h3>${result.correct?'Exactly right!':'Let’s work it out.'}</h3><p>${escapeHtml(q.explanation)}</p><div class="formula">${escapeHtml(q.formula)}</div></div>`:''}
      <div class="quiz-actions">${state.index>0?'<button class="btn ghost" id="module-prev-q">← Previous question</button>':'<span></span>'}
      ${checked?`<button class="btn" id="module-next">${state.index<m.questions.length-1?'Next question →':i<modules.length-1?'Next concept →':'Final practice quiz →'}</button>`:`<button class="btn" id="module-check" ${selected===null?'disabled':''}>Check answer</button>`}</div>`;
      panel.querySelectorAll('[data-option]').forEach(b=>b.addEventListener('click',()=>{selected=Number(b.dataset.option);drawQuestion();panel.querySelector('[data-option="'+selected+'"]')?.focus();}));
      panel.querySelector('#module-check')?.addEventListener('click',()=>{
        if(selected===null)return;
        state=recordAnswer(state,selected,m.questions);
        if(m.questions.every((_,j)=>!!state.answers[j]))state={...state,finished:true};
        updateProgress(k,{quiz:state,questionOpen:true});updateList();drawQuestion();panel.querySelector('#module-next')?.focus();
      });
      panel.querySelector('#module-next')?.addEventListener('click',()=>{
        if(state.index<m.questions.length-1){state=advanceQuiz(state,m.questions);selected=state.answers[state.index]?.selected??null;updateProgress(k,{quiz:state});drawQuestion(true);}
        else if(i<modules.length-1)select(i+1,true);
        else go('#lesson/'+encodeURIComponent(id)+'/practice');
      });
      panel.querySelector('#module-prev-q')?.addEventListener('click',()=>{state=previousQuestion(state);selected=state.answers[state.index]?.selected??null;updateProgress(k,{quiz:state});drawQuestion(true);});
      if(shouldFocus){panel.scrollIntoView({block:'nearest',behavior:'smooth'});panel.querySelector('#module-question-title')?.focus({preventScroll:true});}
    }
    let lastSave=0;
    function sync(force=false){
      if(!video.readyState)return;
      const time=video.currentTime||0;
      if(force||Date.now()-lastSave>2000){const old=getProgress(k);updateProgress(k,{position:time,furthest:Math.max(old.furthest,time)});lastSave=Date.now();}
    }
    function showQuestion(){
      open=true;updateProgress(k,{questionOpen:true});drawQuestion(true);
    }
    video.addEventListener('loadedmetadata',()=>{if(p.position>1&&p.position<video.duration-1)video.currentTime=p.position;});
    video.addEventListener('timeupdate',()=>sync());
    video.addEventListener('pause',()=>sync(true));
    video.addEventListener('ended',()=>{sync(true);updateProgress(k,{videoDone:true});showQuestion();});
    positionSaver=()=>{sync(true);video.pause();};
    root.querySelector('#try-question').addEventListener('click',()=>{video.pause();showQuestion();});
    root.querySelectorAll('[data-module]').forEach(b=>b.addEventListener('click',()=>select(Number(b.dataset.module),true)));
    root.querySelector('#full-review').addEventListener('click',()=>go('#lesson/'+encodeURIComponent(id)+'/practice'));
    updateList();drawQuestion();
    if(focus){root.querySelector('#module-title').scrollIntoView({block:'nearest',behavior:'smooth'});root.querySelector('#module-title').focus({preventScroll:true});}
  }
  select(index);
}

function renderWatch(data, root) {
  const p=getProgress(data.id);
  root.innerHTML = `<div class="lesson-grid">
    <section class="card player-card"><div class="video-wrap"><video id="lesson-video" controls playsinline preload="metadata" poster="${safeUrl(data.poster)}" aria-label="${escapeHtml(data.title)} video">
      <source src="${safeUrl(data.video)}" type="video/mp4">${data.captions?`<track kind="captions" label="English" srclang="en" src="${safeUrl(data.captions)}">`:''}
      Your browser does not support MP4 video. <a href="${safeUrl(data.video)}">Open the video file</a>.
    </video></div><div class="player-info"><div class="player-title"><h2 id="current-chapter">Welcome</h2><span class="tag" id="time-label">${fmt(p.position)} / ${escapeHtml(data.duration)}</span></div><p>Watch the lesson in order, or jump to any chapter.</p><div class="progress-track"><div id="watch-fill" class="progress-fill" style="width:${percent(p.furthest,data.durationSeconds)}%"></div></div><div class="watch-progress"><span id="resume-label">${p.position>1?'Saved at '+fmt(p.position):'Start at the beginning'}</span><span id="position-label">${percent(p.furthest,data.durationSeconds)}% reached</span></div></div></section>
    <aside class="card chapter-card"><div class="chapter-head"><h3>Chapters</h3><span>${data.chapters.length} sections</span></div><div id="chapters" class="chapter-list">${data.chapters.map((c,i)=>`<button class="chapter-btn" data-index="${i}" data-time="${c.time}"><span class="time">${fmt(c.time)}</span><span class="chapter-name">${escapeHtml(c.title)}</span><span class="active-indicator" aria-hidden="true">▶</span></button>`).join('')}</div></aside>
    </div><div class="below-grid"><section class="card objectives"><h2>What you’ll learn</h2><ul class="objective-list">${data.objectives.map(o=>`<li><span class="tick" aria-hidden="true">✓</span><span>${escapeHtml(o)}</span></li>`).join('')}</ul></section>
    <aside class="card practice-promo"><h2>Ready to try it?</h2><p>Work through ${data.questions.length} interactive questions, with explanations for every answer.</p><button class="btn" id="start-practice">Start practice <span aria-hidden="true">→</span></button></aside></div>`;
  const video=root.querySelector('video'), chapterBtns=[...root.querySelectorAll('.chapter-btn')];
  let lastSave=0, savedPosition=p.position;
  const sync = (force=false)=>{
    const current=Number.isFinite(video.currentTime)?video.currentTime:0;
    if (!video.readyState) return;
    const dur=data.durationSeconds || video.duration || 1;
    let idx=0;
    data.chapters.forEach((c,i)=>{if(c.time<=current+.2)idx=i;});
    chapterBtns.forEach((btn,i)=>{btn.classList.toggle('active',idx===i);if(idx===i)btn.setAttribute('aria-current','true');else btn.removeAttribute('aria-current');});
    root.querySelector('#current-chapter').textContent=data.chapters[idx].title;
    root.querySelector('#time-label').textContent=fmt(current)+' / '+data.duration;
    const old=getProgress(data.id), far=Math.max(old.furthest,current);
    root.querySelector('#watch-fill').style.width=percent(far,dur)+'%';
    root.querySelector('#position-label').textContent=percent(far,dur)+'% reached';
    root.querySelector('#resume-label').textContent=current>1?'At '+fmt(current):'Start at the beginning';
    if (force || Date.now()-lastSave>2000) {
      updateProgress(data.id,{position:current,furthest:far}); lastSave=Date.now();savedPosition=current;
    }
  };
  video.addEventListener('loadedmetadata',()=>{
    if(savedPosition>1 && savedPosition<video.duration-1) video.currentTime=savedPosition;
    sync(true);
  });
  video.addEventListener('timeupdate',()=>sync());
  video.addEventListener('pause',()=>sync(true));
  video.addEventListener('seeked',()=>sync(true));
  video.addEventListener('ended',()=>sync(true));
  positionSaver=()=>{sync(true);video.pause();};
  chapterBtns.forEach(btn=>btn.addEventListener('click',()=>{
    const time=Number(btn.dataset.time);
    if(!video.readyState)video.addEventListener('loadedmetadata',()=>{video.currentTime=time;video.play().catch(()=>{})},{once:true});
    else{video.currentTime=time;video.play().catch(()=>{});}
  }));
  chapterBtns[0]?.classList.add('active');
  root.querySelector('#start-practice').addEventListener('click',()=>go('#lesson/'+encodeURIComponent(data.id)+'/practice'));
}
function renderConcepts(data,root) {
  root.innerHTML=`<div class="section-title"><h2>The ideas to remember</h2></div><div class="concept-grid">${data.keyIdeas.map(k=>`<article class="card concept-card"><h2>${escapeHtml(k.title)}</h2><p>${escapeHtml(k.text)}</p><div class="concept-example">${escapeHtml(k.example)}</div></article>`).join('')}</div><div class="card" style="margin-top:22px;display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap"><p>Try applying these concepts to real counting puzzles.</p><button class="btn" id="concept-practice">Go to practice →</button></div>`;
  root.querySelector('#concept-practice').addEventListener('click',()=>go('#lesson/'+encodeURIComponent(data.id)+'/practice'));
}
function renderQuiz(data,root) {
  const total=data.questions.length;
  let state=normalizeQuiz(getProgress(data.id).quiz,data.questions);
  let selected=state.answers[state.index]?.selected ?? null;
  const save=()=>updateProgress(data.id,{quiz:state});
  function quizSide() {
    const {answered,correct}=scoreQuiz(state);
    return `<aside class="card quiz-aside"><h2>Your practice</h2><p>${answered} of ${total} answered · ${correct} correct so far</p><div class="question-dots" aria-label="Practice progress">${data.questions.map((q,i)=>`<span aria-label="Question ${i+1}${state.answers[i]?(state.answers[i].correct?', correct':', incorrect'):''}" class="question-dot ${state.index===i&&!state.finished?'active':''} ${state.answers[i]?(state.answers[i].correct?'correct':'wrong'):''}">${i+1}</span>`).join('')}</div><div class="quiz-note">Take your time. Think about whether order matters before choosing your answer.</div><button class="btn ghost" id="restart" style="width:100%;margin-top:16px">Restart practice</button></aside>`;
  }
  function draw() {
    if(state.finished) {
      const score=scoreQuiz(state).correct;
      root.innerHTML=`<div class="quiz-grid"><section class="card quiz-card"><div class="score-view"><div class="score-ring">${score}/${total}</div><h2>${score===total?'Fantastic work!':'Nice practice!'}</h2><p>${score===total?'You solved every question correctly.':'Every explanation you review makes the next problem easier.'}</p></div><div class="summary-grid"><div class="summary-box"><strong>${score}</strong><span>Correct answers</span></div><div class="summary-box"><strong>${total-score}</strong><span>To review</span></div></div><div class="quiz-actions"><button class="btn secondary" id="review-answers">Review answers</button><button class="btn" id="back-lesson">Back to lesson</button></div></section>${quizSide()}</div>`;
      root.querySelector('#review-answers').addEventListener('click',()=>{state.finished=false;state.index=0;selected=state.answers[0]?.selected??null;save();draw();});
      root.querySelector('#back-lesson').addEventListener('click',()=>go('#lesson/'+encodeURIComponent(data.id)+'/watch'));
    } else {
      const q=data.questions[state.index], result=state.answers[state.index], checked=!!result;
      const canAdvance=checked;
      root.innerHTML=`<div class="quiz-grid"><section class="card quiz-card"><div class="quiz-top"><span>Question ${state.index+1} of ${total}</span><span class="tag ${q.level==='Challenge'?'orange':'green'}">${escapeHtml(q.level)}</span></div><div class="progress-track"><div class="progress-fill" style="width:${percent(state.index+(checked?1:0),total)}%"></div></div><h2 class="question" id="quiz-question" tabindex="-1">${escapeHtml(q.prompt)}</h2><div class="option-grid" role="group" aria-labelledby="quiz-question">${q.options.map((o,i)=>`<button class="option ${checked?(i===q.answer?'correct':i===result.selected?'incorrect':''):selected===i?'selected':''}" data-option="${i}" aria-pressed="${(checked?result.selected:selected)===i}" ${checked?'disabled':''}><span class="option-letter">${'ABCD'[i]||i+1}</span><span>${escapeHtml(o)}</span></button>`).join('')}</div>
         ${checked?`<div class="feedback ${result.correct?'':'wrong'}" role="status"><h3>${result.correct?'Exactly right!':'Let’s work it out.'}</h3><p>${escapeHtml(q.explanation)}</p><div class="formula">${escapeHtml(q.formula)}</div></div>`:''}
         <div class="quiz-actions"><button class="btn ghost" id="previous" ${state.index===0?'disabled':''}>← Previous</button>${checked?`<button class="btn" id="next">${state.index===total-1?'See results':'Next question →'}</button>`:`<button class="btn" id="check" ${selected===null?'disabled':''}>Check answer</button>`}</div></section>${quizSide()}</div>`;
      root.querySelectorAll('.option').forEach(btn=>btn.addEventListener('click',()=>{selected=Number(btn.dataset.option);draw();root.querySelector(`[data-option="${selected}"]`)?.focus();}));
      root.querySelector('#check')?.addEventListener('click',()=>{
        if(selected===null)return;
        state=recordAnswer(state,selected,data.questions);
        save();draw();root.querySelector('#next')?.focus();
      });
      root.querySelector('#next')?.addEventListener('click',()=>{
        if(!canAdvance)return;
        state=advanceQuiz(state,data.questions);
        selected=state.answers[state.index]?.selected??null;save();draw();root.querySelector('#quiz-question')?.focus();
      });
      root.querySelector('#previous')?.addEventListener('click',()=>{
        if(state.index<=0)return;
        state=previousQuestion(state);selected=state.answers[state.index]?.selected??null;save();draw();
      });
    }
    root.querySelector('#restart').addEventListener('click',()=>{
      if(!confirm('Restart this practice quiz? Your previous answers will be cleared.'))return;
      state={index:0,answers:[],finished:false};selected=null;save();draw();
    });
  }
  draw();
}
async function render() {
  if(positionSaver){positionSaver();positionSaver=null;}
  const version=++routeVersion;
  const [page,encodedId,tab] = (location.hash.slice(1)||'home').split('/');
  if(page==='home'){home();return;}
  let id;
  try {id=decodeURIComponent(encodedId||'')} catch {id=''}
  const topic=topics.find(t=>t.id===id);
  if(page!=='lesson'||!topic){go('#home');return;}
  const view=['watch','concepts','practice'].includes(tab)?tab:'watch';
  main.innerHTML='<div class="loading" role="status">Loading lesson…</div>';
  try {await lesson(topic,view,version);}
  catch(err){if(version===routeVersion)main.innerHTML=`<div class="error"><h2>Couldn’t load this lesson</h2><p>${escapeHtml(err.message)}</p><a class="btn" href="#home">Back to topics</a></div>`;}
}
window.addEventListener('hashchange',render);
window.addEventListener('pagehide',()=>positionSaver?.());
try { topics=await getJson('content/topics.json'); await render(); }
catch(err) {main.innerHTML=`<div class="error"><h2>Couldn’t load the math library</h2><p>${escapeHtml(err.message)}. Start the local server with npm start, then open http://localhost:3000.</p></div>`;}
