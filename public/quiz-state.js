// Pure quiz state transitions, separated from the browser so logic can be tested.
export function normalizeQuiz(value, questions) {
  const total=questions.length;
  const raw=Array.isArray(value?.answers)?value.answers:[];
  const answers=Array.from({length:Math.min(raw.length,total)},(_,i)=>{
    const choice=raw[i]?.selected;
    return Number.isInteger(choice)&&choice>=0&&choice<questions[i].options.length
      ? {selected:choice,correct:choice===questions[i].answer}:null;
  });
  const firstUnanswered=questions.findIndex((_,i)=>!answers[i]);
  const allAnswered=firstUnanswered===-1;
  const index=Math.min(total-1,Math.max(0,Number.isInteger(value?.index)?value.index:0),allAnswered?total-1:firstUnanswered);
  return {index,answers,finished:!!value?.finished&&allAnswered};
}
export function recordAnswer(state, selected, questions) {
  const q=questions[state.index];
  if(state.finished||state.answers[state.index]||!Number.isInteger(selected)||selected<0||selected>=q.options.length)return state;
  const answers=state.answers.slice();
  answers[state.index]={selected,correct:selected===q.answer};
  return {...state,answers};
}
export function advanceQuiz(state,questions) {
  if(!state.answers[state.index])return state;
  if(state.index===questions.length-1)return {...state,finished:questions.every((_,i)=>!!state.answers[i])};
  return {...state,index:state.index+1};
}
export function previousQuestion(state) {
  return {...state,index:Math.max(0,state.index-1),finished:false};
}
export function scoreQuiz(state) {
  return {answered:state.answers.filter(Boolean).length,correct:state.answers.filter(a=>a?.correct).length};
}
