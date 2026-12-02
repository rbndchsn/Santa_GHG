(function(){
const s=document.getElementById('bulbs');if(s&&!s.querySelector('.bulb')){let h='';for(let i=0;i<48;i++){const x=12+i*25;const y=8+11*Math.abs(Math.sin((x/100)*Math.PI));h+=`<rect x="${x-1.5}" y="${y-3}" width="3" height="5" fill="#0b2a19"/><ellipse class="bulb" cx="${x}" cy="${y+8}" rx="5" ry="8" style="animation-delay:-${(i%4)*0.75}s"/>`;}s.insertAdjacentHTML('beforeend',h);}
const b=document.getElementById('lt'),L=document.getElementById('lights');
if(b&&L&&!b.dataset.bound){b.dataset.bound=1;const set=off=>{L.classList.toggle('off',off);b.textContent='Lights: '+(off?'off':'on');b.setAttribute('aria-pressed',String(!off));try{localStorage.setItem('sce-lights',off?'off':'on')}catch(e){}};
 let pref=null;try{pref=localStorage.getItem('sce-lights')}catch(e){}
 if(window.matchMedia('(prefers-reduced-motion: reduce)').matches||pref==='off')set(true);b.onclick=()=>set(!L.classList.contains('off'));}
const bg=document.querySelector('.burger');if(bg){bg.addEventListener('click',()=>{const o=bg.getAttribute('aria-expanded')!=='true';bg.setAttribute('aria-expanded',String(o));document.getElementById('navlinks').classList.toggle('open',o);});}
document.querySelectorAll('input.filter').forEach(inp=>{const t=document.getElementById(inp.dataset.filterFor);inp.addEventListener('input',()=>{const q=inp.value.toLowerCase();t.querySelectorAll('tbody tr').forEach(tr=>{tr.style.display=tr.textContent.toLowerCase().includes(q)?'':'none';});});});
const parse=v=>{const n=parseFloat(v.replace(/[,%\s]/g,''));return isNaN(n)?null:n;};
document.querySelectorAll('table.data').forEach(t=>{t.querySelectorAll('th').forEach((th,i)=>{let asc=true;th.title='Sort';th.addEventListener('click',()=>{const tb=t.tBodies[0];const rows=[...tb.rows];rows.sort((a,b)=>{const x=a.cells[i].textContent,y=b.cells[i].textContent;const nx=parse(x),ny=parse(y);const c=(nx!==null&&ny!==null)?nx-ny:x.localeCompare(y);return asc?c:-c;});asc=!asc;rows.forEach(r=>tb.appendChild(r));});});});
})();