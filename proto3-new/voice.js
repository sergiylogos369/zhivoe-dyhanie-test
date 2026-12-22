// Голос наставника (пробный режим): озвучивает реплики проводника записанными файлами; текст остаётся на экране.
(function(){
if(window.__voice)return;window.__voice=1;
const base=new URL('voice/',document.currentScript.src).href;
const norm=s=>s.toLowerCase().replace(/ё/g,'е').replace(/[^а-яa-z0-9]+/g,' ').trim();
// [фрагмент текста на экране, номер файла]
const R=[["Здравствуйте. Я проведу вас по шагам. Что вы сейчас чувствуете?",1],["Что сейчас ближе?",2],["Что нужнее?",3],["Какая энергия нужна?",4],
["Сначала убедимся, что это безопасно. Есть боль в груди",5],["Есть что-то из этого: беременность",6],["Сейчас практика не нужна. Позвоните в службу",7],["Сейчас не время для практики",8],["Сейчас я советую мягкую практику",9],["Уже вечер, бодрящее",10],
["Как вы себя чувствуете прямо сейчас? 1 — очень плохо, 10 — отлично",11],["На сегодня у вас несколько коротких шагов",12],
["Ваша практика: Унять тревогу",13],["Ваша практика: Вернуть равновесие",14],["Ваша практика: Уснуть без лишних мыслей",15],["Ваша практика: Перезагрузиться",16],["Ваша практика: Отпустить напряжение",17],["Ваша практика: Вернуть ясный ум",18],["Ваша практика: Проснуться и включиться",19],["Ваша практика: Зарядиться энергией",20],
["Задержки дыхания пропускайте",21],["Вам подарок: короткий гайд",22],["Мы разобрали логику",23],
["Вижу, сейчас тревожно",24],["Что-то выбило из колеи. Я рядом",25],["Сон не идёт. Я рядом",26],["Чувствуется напряжение. Я рядом",27],["Нужно собраться. Я рядом",28],["Хочется взбодриться. Я рядом",29],
["Хорошо. Ещё один вопрос",30],["Сейчас не время. Вернитесь",31],["Как вы себя чувствуете прямо сейчас?",32],["Дышите спокойно, без задержек",33],["Делайте мягко, без усилия",34],["Остановились. Это нормально",35],["Как вы сейчас?",36],
["Стало лучше. Чтобы это держалось",37],["Пока без изменений. Так бывает",38],["Состояние остаётся хорошим",39],["Стало хуже. Остановитесь",40],["Одна практика даёт первый опыт",41],["Что вы сейчас чувствуете?",42],["Пойдём дальше или побудем",43],["Хорошо. Повторим эту практику",44],["Остановитесь и отдохните",45],
["Он откроется завтра. Поставьте напоминание",46],["Чтобы результат держался",47],["Семь дней пройдены. Вы проделали",48],["Сначала завершите день",49],["Семь дней, по одной практике",50],["На сегодня всё. Следующий день",51],
["Познакомьтесь с практикой",52],["Заметьте, как вы сидите",53],["Сегодня следите за выдохом",54],["Найдите для практики своё время",55],["Отметьте, что меняется в теле",56],["Попробуйте начать без напоминания",57],["Сравните отметки первого",58],["Семь дней пройдены. Посмотрите",59],
["Отметьте, как вы сейчас. После практики",60],["Сначала коротко о самочувствии",61],["Всё готово. Сядьте удобно",62],["Плечи мягкие. Дышите носом",63],["Пусть выдох будет таким же ровным",64],["Почувствуйте опору. Торопиться",65],["Если нехорошо, остановитесь",66],["Отметьте, что изменилось. Следующий шаг",67],
["Отмечайте коротко. Пропуск не провал",68],["Мы ещё мало знакомы",69],["Готов двигаться дальше Потому",70],["Давайте пока помягче",71]].map(([t,n])=>[norm(t),n]).sort((a,b)=>b[0].length-a[0].length);
function files(text){let t=' '+norm(text)+' ';const hit=[];
 R.forEach(([k,n])=>{const i=t.indexOf(' '+k);if(i<0)return;hit.push([i,n]);t=t.slice(0,i+1)+'#'.repeat(k.length)+t.slice(i+1+k.length)});
 return hit.sort((a,b)=>a[0]-b[0]).map(h=>h[1])}
window.DSvoiceFiles=files;
const audio=new Audio();let q=[],blocked=false;
const on=()=>localStorage.getItem('ds_voice')==='1';
function next(){if(!q.length||!on())return;audio.src=base+String(q[0]).padStart(2,'0')+'.mp3';
 audio.play().then(()=>{blocked=false}).catch(e=>{if(e.name==='NotAllowedError')blocked=true})}
audio.onended=audio.onerror=()=>{q.shift();next()};
function say(list){audio.pause();q=list;blocked=false;next()}
function stop(){q=[];audio.pause()}
document.addEventListener('click',()=>{if(blocked){blocked=false;next()}},true);
document.addEventListener('play',e=>{if(e.target.tagName==='VIDEO')stop()},true);
function texts(){return [...document.querySelectorAll('.guide .say, #say, .card.now h2')].map(el=>{
 const c=el.cloneNode(true),s=c.querySelector('small');if(s)s.remove();let t=c.textContent.trim();
 if(el.tagName==='H2'){const card=el.parentElement.textContent;t=card.includes('Отдохните. Если не проходит')?'Остановитесь и отдохните':card.includes('Потому что')?t+(t==='Готов двигаться дальше'?' Потому':''):''}
 return t}).filter(Boolean)}
let prev=[],timer;
function check(){const cur=texts();let i=0;while(i<cur.length&&i<prev.length&&cur[i]===prev[i])i++;
 let fresh=cur.slice(i);if(cur.length<prev.length&&!fresh.length)fresh=cur.slice(-1);prev=cur;
 const list=fresh.flatMap(files);if(list.length&&on())say(list)}
function init(){const main=document.querySelector('main');if(!main)return;
 const box=document.createElement('div');box.style.cssText='max-width:560px;margin:0 auto;padding:8px 16px 0;text-align:right';
 const b=document.createElement('button');b.id='voiceBtn';
 const note=document.createElement('div');note.style.cssText='font:12px system-ui;color:#66705c;margin-top:4px';note.textContent='Цифровой голос Сергия · пробный режим';
 const draw=()=>{const v=on();b.textContent=v?'🔊 Голос включён · выключить':'🔈 Голос наставника';b.setAttribute('aria-pressed',v);
  b.style.cssText='min-height:44px;padding:8px 14px;border-radius:22px;border:2px solid #7d9160;font:600 15px system-ui;cursor:pointer;background:'+(v?'#5f7245;color:#fff':'#fdfbf4;color:#3f5030');note.hidden=!v};
 b.onclick=()=>{const v=!on();localStorage.setItem('ds_voice',v?'1':'0');draw();if(v){const t=texts();say(t.slice(-1).flatMap(files))}else stop()};
 draw();box.append(b,note);main.before(box);
 new MutationObserver(()=>{clearTimeout(timer);timer=setTimeout(check,150)}).observe(document.body,{childList:true,subtree:true,characterData:true});
 check()}
document.readyState==='complete'?init():addEventListener('load',init);
})();
