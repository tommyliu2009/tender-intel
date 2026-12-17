(function(){
'use strict';
var M=null,CACHE={},IDX={},TN={u:'機關',v:'廠商',c:'採購類別',k:'關鍵字'};
var CT=(function(){var t=[],c,n,k;for(n=0;n<256;n++){c=n;for(k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
function crc(s){var b=new TextEncoder().encode(s),c=0xFFFFFFFF;for(var i=0;i<b.length;i++)c=CT[(c^b[i])&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0}
function J(u){return fetch(u).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function money(a){if(!a)return '—';if(a>=1e8)return (a/1e8).toLocaleString('zh-TW',{maximumFractionDigits:2})+' 億';if(a>=1e4)return Math.round(a/1e4).toLocaleString('zh-TW')+' 萬';return a.toLocaleString('zh-TW')+' 元'}
function num(n){return (n||0).toLocaleString('zh-TW')}
function pct(x){return x==null?'—':(x*100).toFixed(1)+'%'}
function ymd(d){d=String(d);return d.slice(0,4)+'/'+d.slice(4,6)+'/'+d.slice(6,8)}
function link(t,n){return '<a href="/#'+t+'='+encodeURIComponent(n)+'">'+esc(n)+'</a>'}
function hhiLv(h){return h>=2500?['高度集中','lv3']:h>=1500?['中度集中','lv2']:['競爭分散','lv1']}
function ent(t,n){var k=t+'/'+(crc(n)%M.sh[t]);var p=CACHE[k]||(CACHE[k]=J('/data/'+k+'.json'));return p.then(function(o){return o[n]})}
function idx(t){return IDX[t]||(IDX[t]=J('/data/'+t+'idx.json'))}
var app=document.getElementById('app');
function chart(y){var ks=Object.keys(y).sort(),W=Math.max(420,ks.length*130),H=150,mx=1,i;ks.forEach(function(k){mx=Math.max(mx,y[k][1])});
 var bw=Math.min(56,W/ks.length*0.55),s='<svg viewBox="0 0 '+W+' '+H+'" width="100%" style="max-width:'+W+'px" role="img" aria-label="歷年決標金額">';
 ks.forEach(function(k,j){var v=y[k],x=(j+0.5)*W/ks.length,h=Math.max(2,(H-50)*v[1]/mx);
  s+='<rect x="'+(x-bw/2)+'" y="'+(H-22-h)+'" width="'+bw+'" height="'+h+'" rx="3" fill="#ea580c"/>';
  s+='<text x="'+x+'" y="'+(H-26-h)+'" text-anchor="middle">'+money(v[1])+'</text>';
  s+='<text x="'+x+'" y="'+(H-6)+'" text-anchor="middle">'+k+(k==String(M.to).slice(0,4)?'*':'')+'</text>'});
 return s+'</svg>'}
function ytable(y){var s='<table><tr><th>年度</th><th class="r">決標件數</th><th class="r">決標金額</th><th class="r">平均投標家數</th><th class="r">決標價比</th></tr>';
 Object.keys(y).sort().reverse().forEach(function(k){var v=y[k];s+='<tr><td>'+k+'</td><td class="r">'+num(v[0])+'</td><td class="r">'+money(v[1])+'</td><td class="r">'+(v[2]==null?'—':v[2])+'</td><td class="r">'+pct(v[3])+'</td></tr>'});return s+'</table>'}
function rank(rows,t,head,tot){if(!rows||!rows.length)return '<p class="muted">無資料</p>';var mx=rows[0][2]||1,s='<table><tr><th>#</th><th>'+head+'</th><th class="r">件數</th><th class="r">金額</th>'+(tot?'<th class="r">金額占比</th>':'')+'<th class="hide-s" style="width:90px"></th></tr>';
 rows.forEach(function(r,i){s+='<tr><td>'+(i+1)+'</td><td>'+link(t,r[0])+'</td><td class="r">'+num(r[1])+'</td><td class="r">'+money(r[2])+'</td>'+(tot?'<td class="r">'+pct(r[2]/tot)+'</td>':'')+'<td class="hide-s"><div class="bar"><i style="width:'+(100*r[2]/mx).toFixed(1)+'%"></i></div></td></tr>'});return s+'</table>'}
function cases(rc){var s='<table><tr><th>決標公告</th><th>案名</th><th class="hide-s">機關</th><th>得標廠商</th><th class="r">決標金額</th><th class="r hide-s">預算</th><th class="r">投標家數</th></tr>';
 rc.forEach(function(r){s+='<tr><td>'+ymd(r[0])+'</td><td>'+(r[7]?'<a href="'+esc(r[7])+'" target="_blank" rel="noopener">'+esc(r[1])+'</a>':esc(r[1]))+'</td><td class="hide-s">'+link('u',r[2])+'</td><td>'+r[3].split('、').map(function(v){return link('v',v)}).join('、')+'</td><td class="r">'+money(r[4])+'</td><td class="r hide-s">'+money(r[5])+'</td><td class="r">'+(r[6]||'—')+'</td></tr>'});return s+'</table>'}
function kpis(o){var lv=hhiLv(o.hhi);var a=[[num(o.n),'決標件數'],[money(o.amt),'決標總額']];
 if(o.t!=='v')a.push([num(o.nv),'得標廠商數']);
 a.push([o.nb==null?'—':o.nb,'平均投標家數'],[pct(o.single),'單一廠商投標比例'],[pct(o.ratio),'決標價比（決標÷預算）']);
 if(o.t!=='v')a.push(['<span class="'+lv[1]+'">'+num(o.hhi)+'</span>','HHI 集中度・'+lv[0]],[pct(o.cr1)+' / '+pct(o.cr3),'第一大／前三大廠商占比']);
 else a.push([num(Object.keys(o.y).length),'有得標年度數']);
 return '<div class="kp">'+a.map(function(x){return '<div class="k"><b>'+x[0]+'</b><span>'+x[1]+'</span></div>'}).join('')+'</div>'}
function verdict(o){if(o.t==='v')return '';var lv=hhiLv(o.hhi),t=[];
 t.push('競爭程度：<b class="'+lv[1]+'">'+lv[0]+'</b>');if(o.nb!=null)t.push('平均每案 '+o.nb+' 家投標');if(o.single!=null)t.push(pct(o.single)+' 的案件只有一家投標');
 if(o.tv&&o.tv[0])t.push('最大得標廠商 '+link('v',o.tv[0][0])+' 拿下 '+pct(o.cr1)+' 金額');if(o.repn)t.push(num(o.repn)+' 個案子由同一廠商連續得標');
 return '<p>'+t.join('；')+'。</p>'}
function rep(r){if(!r||!r.length)return '';var s='<h2>同一案連續得標</h2><div class="card"><p class="note">同機關、同案名（去掉次別）的標案，由同一家廠商連續得標的次數。</p><table><tr><th>案名</th><th>得標廠商</th><th class="r">連續次數</th><th class="hide-s">機關</th><th>最近公告</th></tr>';
 r.forEach(function(x){s+='<tr><td>'+esc(x[0])+'</td><td>'+link('v',x[1])+'</td><td class="r">'+x[2]+'</td><td class="hide-s">'+link('u',x[3])+'</td><td>'+ymd(x[4])+'</td></tr>'});return s+'</table></div>'}
function setTitle(t,d){document.title=t;var m=document.querySelector('meta[name=description]');if(m&&d)m.setAttribute('content',d)}
function render(o,t,n){if(!o){app.innerHTML='<h1>'+esc(n)+'</h1><p>查無「'+esc(n)+'」的'+TN[t]+'決標資料。請用上方搜尋框重新選擇。</p>';return}
 var h='<h1><span class="tag">'+TN[t]+'</span>'+esc(n)+'</h1><p class="muted">決標公告期間 '+ymd(M.from)+'–'+ymd(M.to)+'（* 表示當年度資料未滿一年）</p>';
 h+=kpis(o)+verdict(o);
 h+='<div class="grid2"><div class="card"><b>歷年決標金額</b>'+chart(o.y)+'</div><div class="card">'+ytable(o.y)+'</div></div>';
 if(o.tv)h+='<h2>得標廠商排行</h2><div class="card">'+rank(o.tv,'v','得標廠商',o.amt)+'</div>';
 if(o.tu)h+='<h2>'+(t==='v'?'主要承攬機關':'主要採購機關')+'</h2><div class="card">'+rank(o.tu,'u','機關',o.amt)+'</div>';
 h+=rep(o.rep);
 if(o.tc&&o.tc.length)h+='<h2>採購類別分布</h2><div class="card">'+rank(o.tc,'c','類別',o.amt)+'</div>';
 h+='<h2>'+(t==='v'?'最近得標紀錄':'最近決標案件')+'</h2><div class="card">'+cases(o.rc)+'<p class="note">案名連到政府電子採購網的決標公告。完整歷史明細可至標案王（www.bidking.tw）查詢。</p></div>';
 app.innerHTML=h;setTitle(n+'｜'+TN[t]+'競爭分析｜標案競爭情報',null);window.scrollTo(0,0)}
function home(){var y={};Object.keys(M.y).forEach(function(k){y[k]=[M.y[k][0],M.y[k][1],null,null]});
 var h='<h1>標案競爭情報儀表板</h1><p>依機關、採購類別或關鍵字，一次看懂歷年由誰得標、得標金額多少、競爭有多激烈。資料來自政府電子採購網決標公告，每日更新。</p>';
 h+='<div class="kp"><div class="k"><b>'+num(M.n)+'</b><span>已決標案件</span></div><div class="k"><b>'+money(M.amt)+'</b><span>決標總額</span></div><div class="k"><b>'+num(M.units)+'</b><span>採購機關</span></div><div class="k"><b>'+num(M.vendors)+'</b><span>得標廠商</span></div><div class="k"><b>'+ymd(M.from).slice(0,7)+'–'+ymd(M.to).slice(5)+'</b><span>決標公告期間</span></div></div>';
 h+='<div class="card"><b>歷年決標金額</b>'+chart(y)+'</div>';
 h+='<h2>熱門關鍵字</h2><div class="chips">'+M.kw.slice(0,60).map(function(k){return '<a href="/#k='+encodeURIComponent(k)+'">'+esc(k)+'</a>'}).join('')+'</div>';
 h+='<div class="grid2"><div><h2>決標金額最高的機關</h2><div class="card">'+rank(M.topu,'u','機關')+'</div></div><div><h2>得標金額最高的廠商</h2><div class="card">'+rank(M.topv.map(function(r){return r}),'v','廠商')+'</div></div></div>';
 h+='<h2>得標最集中的機關（100 件以上）</h2><div class="card"><table><tr><th>機關</th><th class="r">件數</th><th class="r">HHI</th><th class="r">第一大占比</th><th>第一大廠商</th></tr>'+M.conc.map(function(r){return '<tr><td>'+link('u',r[0])+'</td><td class="r">'+num(r[1])+'</td><td class="r lv3">'+num(r[3])+'</td><td class="r">'+pct(r[4])+'</td><td>'+link('v',r[5])+'</td></tr>'}).join('')+'</table></div>';
 h+='<h2>決標金額最高的採購類別</h2><div class="card">'+rank(M.topc,'c','採購類別')+'</div>';
 app.innerHTML=h;setTitle('標案競爭情報儀表板｜機關得標廠商、決標金額與競爭分析',null)}
function route(){var h=location.hash.replace(/^#/,''),m=h.match(/^([uvck])=(.+)$/),e=window.ENT;
 if(m){var t=m[1],n=decodeURIComponent(m[2]);app.innerHTML='<p class="muted">載入中…</p>';ent(t,n).then(function(o){render(o,t,n)}).catch(function(){app.innerHTML='<p>資料載入失敗，請重新整理。</p>'});return}
 if(e&&e.t){ent(e.t,e.name).then(function(o){render(o,e.t,e.name)});return}
 home()}
// 搜尋
var q=document.getElementById('q'),qt=document.getElementById('qt'),sg=document.getElementById('sg'),hits=[],on=0;
function go(t,n){sg.hidden=true;q.value='';if(window.ENT||location.pathname!=='/'){location.href='/#'+t+'='+encodeURIComponent(n)}else location.hash=t+'='+encodeURIComponent(n)}
function suggest(){var s=q.value.trim(),t=qt.value;if(!s){sg.hidden=true;return}
 idx(t).then(function(L){if(q.value.trim()!==s)return;hits=[];for(var i=0;i<L.length&&hits.length<30;i++)if(L[i][0].indexOf(s)>=0)hits.push(L[i]);on=0;
  sg.innerHTML=hits.length?hits.map(function(r,i){return '<a href="/#'+t+'='+encodeURIComponent(r[0])+'" data-i="'+i+'" class="'+(i?'':'on')+'"><span>'+esc(r[0])+'</span><small>'+num(r[1])+' 件</small></a>'}).join(''):'<a><span class="muted">'+(t==='k'?'目前提供熱門關鍵字分析，可改用機關或採購類別查詢':'找不到符合的'+TN[t])+'</span></a>';sg.hidden=false})}
q.addEventListener('input',suggest);qt.addEventListener('change',suggest);
q.addEventListener('keydown',function(e){if(e.key==='Enter'&&hits[on]){e.preventDefault();go(qt.value,hits[on][0])}else if(e.key==='ArrowDown'||e.key==='ArrowUp'){on=Math.max(0,Math.min(hits.length-1,on+(e.key==='ArrowDown'?1:-1)));[].forEach.call(sg.querySelectorAll('a'),function(a,i){a.className=i===on?'on':''})}else if(e.key==='Escape')sg.hidden=true});
sg.addEventListener('click',function(e){var a=e.target.closest('a[data-i]');if(a){e.preventDefault();go(qt.value,hits[+a.dataset.i][0])}});
document.addEventListener('click',function(e){if(!e.target.closest('.srch'))sg.hidden=true});
window.addEventListener('hashchange',route);
J('/data/meta.json').then(function(m){M=m;route()}).catch(function(){app.innerHTML='<p>資料載入失敗，請重新整理。</p>'});
})();
