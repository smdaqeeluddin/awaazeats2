const API = '';
const sessionId = (() => { try { let id=sessionStorage.getItem('awaaz_session'); if(!id){id='ae-'+Math.random().toString(36).slice(2,11);sessionStorage.setItem('awaaz_session',id)} return id } catch { return 'ae-demo-session' } })();
let menuItems = [];
let activeFilter = 'all';
let selectedItem = null;
let recognition = null;
let isListening = false;
const $ = (id) => document.getElementById(id);

function toast(message){const el=$('toast');el.textContent=message;el.classList.add('show');clearTimeout(toast.timer);toast.timer=setTimeout(()=>el.classList.remove('show'),2600)}
function money(n){return '₹'+Number(n).toFixed(0)}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function addMessage(text,who='assistant'){
  const wrap=document.createElement('div');wrap.className='message '+(who==='user'?'user-message':'assistant-message');
  const avatar=who==='user'?'YOU':'✳';
  wrap.innerHTML=`<div class="mini-avatar">${avatar}</div><div class="bubble"><p>${escapeHtml(text)}</p><span class="message-time">${new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'})}</span></div>`;
  $('conversation').appendChild(wrap);$('conversation').scrollTop=$('conversation').scrollHeight;
}
function updateContext(state,changes=[]){
  const bits=[];if(state.budget)bits.push('Budget '+money(state.budget));if(state.max_time)bits.push('≤ '+state.max_time+' min');if(state.diet)bits.push(state.diet);if(state.spice)bits.push(state.spice+' spice');if(state.min_protein)bits.push(state.min_protein+'g+ protein');if(state.avoid?.length)bits.push('No '+state.avoid.join(', '));
  $('recommendContext').innerHTML=bits.length?`<span class="context-icon">✦</span><span><b>Remembering:</b> ${escapeHtml(bits.join(' · '))}${changes.length?'<br><small>Updated: '+escapeHtml(changes.join(', '))+'</small>':''}</span>`:'<span class="context-icon">✦</span><span>Tell Awaaz your preferences to personalise these picks.</span>';
}
function renderRecommendations(items){
  const host=$('recommendations');
  if(!items?.length){host.innerHTML='<div class="empty-state"><div class="empty-illustration">🧭</div><b>No exact match yet.</b><p>Relax one preference and I’ll look again. I won’t quietly ignore your constraints.</p></div>';return}
  host.innerHTML=items.map((x,i)=>`<article class="recommend-card"><div class="food-thumb ${x.color}">${x.emoji}</div><div class="recommend-info"><b>${escapeHtml(x.name)}</b><small>${escapeHtml(x.stall)} · ${x.prep_minutes} min</small><div class="recommend-meta"><strong>${money(x.price)}</strong> · ${x.protein}g protein · ${x.calories} kcal</div></div><button class="choose-btn" data-choose="${x.id}">Choose</button></article>`).join('');
  host.querySelectorAll('[data-choose]').forEach(b=>b.addEventListener('click',()=>openOrder(b.dataset.choose)));
}
function cardMarkup(x){return `<article class="menu-card"><div class="menu-visual ${x.color}"><span class="menu-tag">${escapeHtml(x.category.toUpperCase())}</span>${x.emoji}</div><div class="menu-content"><h3>${escapeHtml(x.name)}</h3><p>${escapeHtml(x.description)}</p><div class="menu-details"><span>⏱ ${x.prep_minutes} min</span><span>💪 ${x.protein}g protein</span></div><div class="menu-bottom"><div class="menu-price">${money(x.price)} <small>· ${escapeHtml(x.stall)}</small></div><button class="add-btn" data-add="${x.id}">+ Add</button></div></div></article>`}
function renderMenu(){
  const q=$('menuSearch').value.trim().toLowerCase();
  let list=menuItems.filter(x=>{
    const matchFilter=activeFilter==='all'||(activeFilter==='quick'?x.prep_minutes<=7:activeFilter==='protein'?x.protein>=18:x.diet===activeFilter);
    const matchQ=!q||[x.name,x.stall,x.category,x.description].join(' ').toLowerCase().includes(q);
    return matchFilter&&matchQ;
  });
  $('menuGrid').innerHTML=list.length?list.map(cardMarkup).join(''):'<div class="no-results">No meals match this search. Try another filter.</div>';
  $('menuGrid').querySelectorAll('[data-add]').forEach(b=>b.addEventListener('click',()=>openOrder(b.dataset.add)));
}
async function loadMenu(){
  try{const r=await fetch(API+'/api/menu');if(!r.ok)throw new Error('Menu unavailable');const d=await r.json();menuItems=d.items;$('allCount').textContent=menuItems.length;renderMenu()}
  catch(e){$('menuGrid').innerHTML='<div class="no-results">Could not load the menu. Please refresh the page.</div>';toast('Could not connect to the menu service')}
}
async function sendMessage(text){
  const value=(text??$('chatInput').value).trim();if(!value)return;
  $('chatInput').value='';addMessage(value,'user');$('sendBtn').disabled=true;
  try{
    const r=await fetch(API+'/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:sessionId,message:value,language:$('language').value})});
    const data=await r.json();if(!r.ok)throw new Error(data.detail||'Something went wrong');
    addMessage(data.text);updateContext(data.state,data.changes);renderRecommendations(data.items);
    speak(data.text,$('language').value);
  }catch(e){addMessage('I could not reach the ordering service. Please try again.');toast(e.message)}
  finally{$('sendBtn').disabled=false}
}
function setupSpeech(){
  const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SpeechRecognition){$('voiceHint').textContent='Voice input not supported here';$('micBtn').disabled=true;$('micBtn').title='Try Google Chrome on desktop or Android';return}
  recognition=new SpeechRecognition();recognition.continuous=false;recognition.interimResults=false;recognition.maxAlternatives=1;
  recognition.onstart=()=>{isListening=true;$('micBtn').classList.add('listening');$('voiceHint').textContent='Listening… speak now'};
  recognition.onresult=(event)=>{const transcript=event.results[0][0].transcript;$('chatInput').value=transcript;sendMessage(transcript)};
  recognition.onerror=(event)=>{toast(event.error==='not-allowed'?'Allow microphone access in your browser.':'Voice input stopped: '+event.error)};
  recognition.onend=()=>{isListening=false;$('micBtn').classList.remove('listening');$('voiceHint').textContent='Voice works best in Chrome'};
  $('micBtn').addEventListener('click',()=>{if('speechSynthesis' in window)window.speechSynthesis.cancel();if(isListening){recognition.stop();return}recognition.lang=$('language').value;try{recognition.start()}catch{toast('Voice input is already starting')}});
}
function speak(text,lang){if(!('speechSynthesis'in window))return;window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang=lang||'en-IN';u.rate=.96;window.speechSynthesis.speak(u)}
function openOrder(id){
  selectedItem=menuItems.find(x=>x.id===id);if(!selectedItem)return;
  $('modalItem').innerHTML=`<div class="modal-item-row"><div class="food-thumb ${selectedItem.color}">${selectedItem.emoji}</div><div><b>${escapeHtml(selectedItem.name)}</b><small>${escapeHtml(selectedItem.stall)} · ${selectedItem.prep_minutes} min · ${selectedItem.protein}g protein</small></div><div class="modal-item-price">${money(selectedItem.price)}</div></div>`;
  $('orderModal').hidden=false;$('customerName').focus();
}
async function confirmOrder(){
  if(!selectedItem)return;
  $('confirmOrder').disabled=true;$('confirmOrder').textContent='Confirming…';
  try{
    const r=await fetch(API+'/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({item_id:selectedItem.id,quantity:1,customer_name:$('customerName').value||'Guest',confirmed:true})});
    const data=await r.json();if(!r.ok)throw new Error(data.detail||'Order failed');
    $('orderModal').hidden=true;$('pickupToken').textContent=data.token;$('pickupOrderId').textContent=data.order_id;$('pickupQr').src=data.qr_url;$('successOrder').textContent=`${data.item.name} × ${data.quantity} · Total ${money(data.total)} · ${data.status}`;$('successModal').hidden=false;
    addMessage(`Your ${data.item.name} order is confirmed for demo pickup. Your token is ${data.token}. No real payment was taken.`);toast('Demo order created successfully');
  }catch(e){toast(e.message)}finally{$('confirmOrder').disabled=false;$('confirmOrder').innerHTML='Confirm demo order <span>→</span>'}
}

$('sendBtn').addEventListener('click',()=>sendMessage());$('chatInput').addEventListener('keydown',e=>{if(e.key==='Enter')sendMessage()});
document.querySelectorAll('[data-prompt]').forEach(b=>b.addEventListener('click',()=>sendMessage(b.dataset.prompt)));
document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('[data-filter]').forEach(x=>x.classList.remove('active'));b.classList.add('active');activeFilter=b.dataset.filter;renderMenu()}));
$('menuSearch').addEventListener('input',renderMenu);$('browseAll').addEventListener('click',()=>document.getElementById('menu').scrollIntoView({behavior:'smooth'}));
$('closeModal').addEventListener('click',()=>$('orderModal').hidden=true);$('confirmOrder').addEventListener('click',confirmOrder);$('closeSuccess').addEventListener('click',()=>$('successModal').hidden=true);$('doneBtn').addEventListener('click',()=>$('successModal').hidden=true);
$('orderModal').addEventListener('click',e=>{if(e.target===$('orderModal'))$('orderModal').hidden=true});$('successModal').addEventListener('click',e=>{if(e.target===$('successModal'))$('successModal').hidden=true});
$('language').addEventListener('change',()=>{if(recognition)recognition.lang=$('language').value;toast('Language set to '+$('language').selectedOptions[0].text)});
loadMenu();setupSpeech();
