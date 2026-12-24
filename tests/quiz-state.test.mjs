import test from 'node:test';
import assert from 'node:assert/strict';
import {normalizeQuiz,recordAnswer,advanceQuiz,previousQuestion,scoreQuiz} from '../public/quiz-state.js';
const questions=[
  {options:['2','3'],answer:1},
  {options:['4','8'],answer:0},
  {options:['10','12'],answer:1}
];
test('practice can only advance after an answer and cannot change checked answers',()=>{
  let state=normalizeQuiz({},questions);
  assert.equal(advanceQuiz(state,questions).index,0);
  state=recordAnswer(state,1,questions);
  state=recordAnswer(state,0,questions);
  assert.deepEqual(scoreQuiz(state),{answered:1,correct:1});
  state=advanceQuiz(state,questions);
  state=recordAnswer(state,1,questions);
  assert.deepEqual(scoreQuiz(state),{answered:2,correct:1});
  state=previousQuestion(state);
  assert.equal(state.index,0);
  assert.equal(state.answers[0].selected,1);
});
test('quiz progression and results survive serialization',()=>{
  let state=normalizeQuiz({},questions);
  for(const q of questions){
    state=recordAnswer(state,q.answer,questions);
    state=advanceQuiz(state,questions);
    state=normalizeQuiz(JSON.parse(JSON.stringify(state)),questions);
  }
  assert.equal(state.finished,true);
  assert.deepEqual(scoreQuiz(state),{answered:3,correct:3});
});
test('restored invalid answers are rejected and cannot skip earlier questions',()=>{
  const state=normalizeQuiz({index:2,finished:true,answers:[{selected:4,correct:true},{selected:0,correct:false}]},questions);
  assert.equal(state.index,0);
  assert.equal(state.finished,false);
  assert.equal(state.answers[0],null);
  assert.equal(state.answers[1].correct,true);
});
