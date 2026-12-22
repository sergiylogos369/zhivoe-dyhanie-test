// CONTEXT_CARRYOVER: что переносится между паспортом, практикой и дневником (только на этом устройстве)
window.DSflow={
 get(){try{return JSON.parse(sessionStorage.getItem('ds_ctx'))||{}}catch(e){return{}}},
 set(p){try{sessionStorage.setItem('ds_ctx',JSON.stringify(Object.assign(this.get(),p)))}catch(e){}},
 win(){const h=new Date().getHours();return h<6?'night':h<12?'morning':h<18?'day':'evening'},
 // запись в «Ваш дневник» внутри книги
 diary(title,before,after){try{const a=JSON.parse(localStorage.getItem('azb.diary')||'[]');
  a.push({d:new Date().toLocaleString('ru-RU',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}),p:title,f:'было '+before+' → стало '+after});
  localStorage.setItem('azb.diary',JSON.stringify(a.slice(-30)))}catch(e){}this.set({session_state:'completed'})}
};
