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

// проводник: одно лицо на всех шагах, роль задаётся репликой
window.DSguide=t=>`<div class="guide"><img class="orb" src="../guide.jpg" alt="Цифровой проводник"><div class="say"><small>Цифровой проводник</small>${t}</div></div>`;
document.head.insertAdjacentHTML('beforeend','<style>.guide{display:flex;gap:12px;align-items:flex-start;margin:14px 0}.guide img.orb{flex:none;width:58px;height:58px;border-radius:50%;object-fit:cover;animation:none;box-shadow:0 0 0 2px #fbf8f1,0 0 0 3px #7d9160}.guide .say{background:#fbf8f1;border:1px solid #cbd8c0;border-radius:4px 18px 18px 18px;padding:10px 14px}.guide .say small{display:block;color:#6c7a66;font-size:12px}</style>');
// 7 дней по чек-листу (только на этом устройстве): следующий день открывается на следующие сутки после выполненного
window.DSpath={
 id(){return location.pathname.replace(/index\.html$/,'').split('/').filter(Boolean).pop()},
 all(){try{return JSON.parse(localStorage.getItem('ds_path'))||{}}catch(e){return{}}},
 save(a){try{localStorage.setItem('ds_path',JSON.stringify(a))}catch(e){}},
 get(id){return this.all()[id]},
 start(id){const a=this.all();a[id]={days:[]};this.save(a)},
 day(d){const x=d?new Date(d):new Date();return x.getFullYear()+'-'+(x.getMonth()+1)+'-'+x.getDate()},
 doneToday(p){const l=p.days[p.days.length-1];return !!l&&this.day(l.date)===this.day()},
 mark(id,before,after){const a=this.all(),p=a[id];if(!p)return;if(this.doneToday(p)){const l=p.days[p.days.length-1];if(l.after==null&&after!=null){l.after=after;this.save(a)}return}if(p.days.length>=7)return;p.days.push({date:new Date().toISOString(),before,after});this.save(a)},
 ready(id,v){const a=this.all(),p=a[id];if(p&&p.days.length){p.days[p.days.length-1].ready=v;this.save(a)}},
 open(id){const a=this.all(),p=a[id];if(p){p.opened=new Date().toISOString();this.save(a)}},
 pending(){return Object.entries(this.all()).find(([id,p])=>p.days.length<7&&!this.doneToday(p))},
 link(id){const p=this.get(id);return p?'Мой путь: выполнено '+p.days.length+' из 7':'7 дней по чек-листу — бесплатно'}
};
const _diary=DSflow.diary;
DSflow.diary=function(title,before,after){_diary.call(this,title,before,after);DSpath.mark(DSpath.id(),before,after)};
