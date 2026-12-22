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

// общий дневник: одна запись на практику, шкала 1–10, выше — лучше
window.DSjournal={
 all(){try{return JSON.parse(localStorage.getItem('ds_journal'))||[]}catch(e){return[]}},
 save(a){try{localStorage.setItem('ds_journal',JSON.stringify(a.slice(-500)))}catch(e){}},
 add(e){const a=this.all();a.push(e);this.save(a)},
 patch(protocol,p){const a=this.all();for(let i=a.length-1;i>=0;i--)if(a[i].protocol===protocol){Object.assign(a[i],p);break}this.save(a)}
};
const _diary2=DSflow.diary;
DSflow.diary=function(title,before,after){_diary2.call(this,title,before,after);
 DSjournal.add({date:new Date().toISOString(),window:DSflow.win(),source:DSflow.get().diary_entry_point||'',protocol:DSpath.id(),title,before,after,delta:after-before,zone:DSflow.get().nohold||(DSflow.get().risk_flags||[]).length?'B':'A',marker:'',ready:'',next:after<before&&after<9?'Отдохнуть и не форсировать':'Повторить практику завтра'})};
const _ready=DSpath.ready;
DSpath.ready=function(id,v){_ready.call(this,id,v);DSjournal.patch(id,{ready:v})};
// маркер наставника: две последние практики, пропуски чек-листов за 3 дня, зона безопасности
DSjournal.verdict=function(){const l=this.all().slice(-2);if(!l.length)return null;
 let c={};try{c=JSON.parse(localStorage.getItem('ds_check'))||{}}catch(e){}
 const n={};Object.keys(c).sort().slice(-3).forEach(d=>Object.entries(c[d]).forEach(([k,v])=>{if(v==='skipped')n[k]=(n[k]||0)+1}));
 const x=l[l.length-1], good=e=>e.delta>0||e.after>=9;
 if((x.after<x.before&&x.after<9)||x.marker==='Тяжелее')return{ready:false,why:'после последней практики стало хуже',worse:true};
 if(x.zone==='B')return{ready:false,why:'в последней практике был щадящий режим'};
 if(l.length<2)return{ready:false,early:true,why:'пока мало записей'};
 if(!good(x))return{ready:false,why:'после последней практики без изменений'};
 if(x.ready==='Нужна проработка')return{ready:false,why:'вы отметили, что этап нужно проработать'};
 if(Object.values(n).some(v=>v>=2))return{ready:false,why:'один и тот же пункт чек-листа пропущен не раз'};
 if(!good(l[0]))return{ready:false,early:true,why:'нужны две практики подряд с улучшением или на высокой оценке'};
 return{ready:true,why:'две практики подряд с улучшением или на высокой оценке'}};
// отметки, сделанные по старой шкале 1–5, числами не переносим
try{if(!localStorage.getItem('ds_scale10')){const a=DSpath.all();Object.values(a).forEach(p=>p.days.forEach(d=>{d.before=null;d.after=null}));DSpath.save(a);localStorage.setItem('ds_scale10','1')}}catch(e){}

// чек-листы (пункты из документа v2.8) и назначение на сегодня по анкете проводника
window.DSlists={morning:['Утро',['Сделать 3 спокойных выдоха','Замерить утреннюю КП (по желанию)','Выпить тёплой воды']],
 day:['День',['Почувствовать опору стоп в пол','Посмотреть на 3 предмета вокруг','Сделать выдох длиннее вдоха','Замерить дневную КП (по желанию)']],
 evening:['Вечер',['Приглушить яркий свет','Замерить вечернюю КП (по желанию)','Вовремя лечь спать']]};
window.DStoday={
 set(score,risk){const hr=new Date().getHours(),list=score<=4?'day':hr>=6&&hr<12?'morning':hr>=12&&hr<18?'day':'evening';
  const v={date:DSpath.day(),list,calm:score<=4,nokp:!!risk};try{localStorage.setItem('ds_today',JSON.stringify(v))}catch(e){}return v},
 get(){try{const v=JSON.parse(localStorage.getItem('ds_today'));return v&&v.date===DSpath.day()?v:null}catch(e){return null}},
 title(v){return v.calm?'Спокойная опора':DSlists[v.list][0]},
 items(w){const v=this.get();return DSlists[w][1].map((t,i)=>[t,i]).filter(([t])=>!(v&&v.nokp&&t.includes('КП')))},
 checks(){try{return JSON.parse(localStorage.getItem('ds_check'))||{}}catch(e){return{}}},
 toggle(key,value){const a=this.checks(),d=DSpath.day();a[d]=a[d]||{};a[d][key]=a[d][key]===value?'':value;try{localStorage.setItem('ds_check',JSON.stringify(a))}catch(e){}return a[d][key]}
};

// голос наставника
(()=>{const s=document.createElement('script');s.src=new URL('voice.js',document.currentScript.src).href;document.head.appendChild(s)})();
