const $=id=>document.getElementById(id);let current=null,records=[],searches=[],key='',drafts={},strategy='manual',ready=false,sourceIsActive=false,candidatesByKey={},busy=false,excluded=[],settings={autoCompare:false,relax:true,history:true,imageMatch:false,expandAll:false,onlineTax:'0',localTax:'0',mileRate:'0.50'},distances={},feedback={},pendingAuto=false,expanded=new Set();
const storageLock='second-hand-scout-storage';
let storageGeneration, storageInitialized=false, storageInvalidated=false;
async function finishPendingReset(){
  const saved=await chrome.storage.local.get(null);
  if(!saved.resetPending)return;
  await chrome.storage.local.remove(Object.keys(saved).filter(name=>name!=='resetGeneration'&&name!=='resetPending'));
  await chrome.storage.local.remove('resetPending');
}
function readLocal(keys){
  return navigator.locks.request(storageLock,async()=>{
    if((await chrome.storage.local.get('resetPending')).resetPending)await finishPendingReset();
    const saved=await chrome.storage.local.get(keys);
    storageGeneration=saved.resetGeneration;
    storageInitialized=true;
    return saved;
  });
}
function writeLocal(values){
  return navigator.locks.request(storageLock,async()=>{
    const {resetGeneration,resetPending}=await chrome.storage.local.get(['resetGeneration','resetPending']);
    if(resetPending||resetGeneration!==storageGeneration)return;
    await chrome.storage.local.set(values);
  });
}
function node(tag,text,cls){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n}
const fields=['query','price','extra','source','referencePrice'];
let manualMode=false, cancelInitialRead=null, initialEdits={};
function persist(){if(!ready)return Promise.resolve();const prefs={zip:$('zip').value,radius:$('radius').value,city:$('city').value};if(key){drafts[key]={product:current,strategy,excluded:[...excluded],...Object.fromEntries(fields.map(k=>[k,$(k).value]))};const keys=Object.keys(drafts);if(keys.length>100)delete drafts[keys[0]];}return writeLocal(structuredClone({...prefs,drafts,lastKey:key,manualMode,settings,distances,feedback}));}
function showIdentity(){const q=Market.queries(current||{},excluded);$('variations').textContent=Object.entries(current?.variations||{}).map(([k,v])=>`${k}: ${v}`).join(' · ');$('identity').textContent=current?.asin?`Brand: ${current.brand||'Unknown'} · Model: ${current.model||'Unknown'} · Type: ${current.kind||'Unknown'} · ASIN: ${current.asin} · Source: ${current.identitySource}`:'';for(const k of ['exact','broad','comparable']){$(k).disabled=!q[k];$(k).onchange=()=>{if(!$(k).checked)return;strategy=k;$('query').value=q[k];syncSearchMode();update();renderCandidates();void persist()};}$('manual').onchange=()=>{if($('manual').checked){strategy='manual';void persist();}};syncSearchMode();$('capture').disabled=!current?.asin;$('refresh').disabled=!current?.asin;renderVariations();return q;}
function syncSearchMode(){strategy=['exact','broad','comparable'].includes(strategy)&&!$(strategy).disabled?strategy:'manual';$(strategy).checked=true;}
function reset(){const q=showIdentity();strategy=q.exact?'exact':q.broad?'broad':'manual';syncSearchMode();$('query').value=q.defaultQuery;$('price').value=Market.price(current?.price)??'';$('source').value=current?.host||'';$('extra').value='';$('referencePrice').value=Market.price(current?.price)??'';}
async function load(){const saved=await readLocal(['zip','radius','city','records','drafts','lastKey','candidatesByKey','settings','distances','feedback','selectedMarkets','resetGeneration','manualMode']);manualMode=saved.manualMode===true||manualMode;initMarketSettings(saved.selectedMarkets);for(const k of Object.keys(settings))if(saved.settings?.[k]!==undefined)settings[k]=saved.settings[k];distances=saved.distances||{};feedback=saved.feedback||{};for(const k of Object.keys(settings)){const el=$(k);if(el.type==='checkbox')el.checked=settings[k];else el.value=settings[k];}$('zip').value=saved.zip||'';$('radius').value=saved.radius||'25';$('city').value=saved.city||'';records=Array.isArray(saved.records)?saved.records:[];drafts=saved.drafts||{};candidatesByKey=saved.candidatesByKey||{};renderRecords();try{if(!manualMode){const stop=new Promise(resolve=>{cancelInitialRead=resolve});const revision=navigationVersion;const initial=(async()=>{const tab=await activeTab();const asin=Market.asinFromUrl(tab?.url);if(revision!==navigationVersion||manualMode||!asin)return null;if(!activeSnapshotInitialized)observeActive(tab);if(!sameProductTab(tab,activeSnapshot))return null;return extractActiveProduct(tab,asin);})();const p=await Promise.race([initial,stop]);if(p&&!manualMode&&revision===navigationVersion){current=p;key=p.asin;sourceIsActive=true;}}}catch{}finally{cancelInitialRead=null;}if(storageInvalidated)return;if(manualMode)key='manual';if(!key&&saved.lastKey&&drafts[saved.lastKey]){key=saved.lastKey;current=drafts[key].product;}if(!key)key='manual';const cached=drafts[key];if(cached){for(const f of fields)$(f).value=cached[f]??'';strategy=cached.strategy||'manual';excluded=cached.excluded||[];const q=showIdentity();if(sourceIsActive&&strategy!=='manual')$('query').value=q[strategy]||q.defaultQuery;}else reset();for(const [field,value] of Object.entries(initialEdits))$(field).value=value;if(Object.hasOwn(initialEdits,'query'))strategy='manual';initialEdits={};$('status').textContent=sourceIsActive?'Amazon product detected. Choose a search strategy.':current?.asin?'Restored previous Amazon search. Start a manual search or import from Amazon.':'Enter a product manually or open an Amazon listing.';ready=true;update();renderCandidates();showDiagnostics();const startupRevision=navigationVersion;const startupKey=key;await persist();if(!ready)return;await refreshActive();if(ready&&!manualMode&&sourceIsActive&&startupRevision===navigationVersion&&key===startupKey&&Market.asinFromUrl(activeSnapshot?.url)===key&&settings.autoCompare&&saved.lastKey!==key)void runComparison(false);}
function update(){syncSearchMode();const q=$('query').value.trim(),zip=$('zip').value.trim(),radius=$('radius').value,city=$('city').value.trim();$('sites').replaceChildren();searches=[];updateMarketButtons();$('all').disabled=true;$('validation').textContent='';if(!/^\d{5}$/.test(zip)||! /^[a-z0-9-]+$/i.test(city)){$('validation').textContent='Enter a five-digit ZIP and a valid region.';return}if(!q)return;searches=Market.links(q,zip,radius,city).filter(s=>marketSelected(s));$('all').disabled=!searches.length;for(const s of searches){const box=node('div','','site'),a=node('a',s.name);a.href=s.url;a.target='_blank';a.rel='noopener';a.onclick=async e=>{e.preventDefault();await persist();if(marketSelected(s))await chrome.tabs.create({url:s.url});};box.append(a,node('span',s.type));if(s.note)box.append(node('div',s.note,'note'));$('sites').append(box);}}
function renderRecords(){const root=$('records');root.replaceChildren();for(const r of [...records].sort((a,b)=>a.total-b.total)){const b=node('div','','record');const url=amazonProductLink(r.url);const label=node(url?'a':'span',r.source);if(url){label.href=url;label.target='_blank';label.rel='noopener noreferrer'}b.append(label,node('strong',`$${r.total.toFixed(2)}`),node('div',r.title+' · price $'+r.price.toFixed(2),'note'));const del=node('button','Remove','secondary');del.onclick=async()=>{records=records.filter(x=>x.id!==r.id);await writeLocal({records});renderRecords()};b.append(del);root.append(b);}}
async function add(capture){const p=Market.price($('price').value),t=Market.total($('price').value,$('extra').value);if(t===null){$('status').textContent='Enter a valid numeric price and optional costs.';return}if(capture&&!current){$('status').textContent='No accessible current product page.';return}records.push({id:crypto.randomUUID(),title:(capture?Market.clean(current.title):$('query').value)||'Untitled',source:$('source').value||(capture?current.host:'Manual'),price:p,total:t,url:capture?amazonProductLink(current.url):null});await writeLocal({records});renderRecords();$('status').textContent='Comparison saved locally.';}
for(const f of [...fields,'zip','radius','city'])$(f).addEventListener('input',()=>{if(!ready){if(storageInvalidated)return;initialEdits[f]=$(f).value;if(fields.includes(f)){manualMode=true;cancelInitialRead?.(null);}return;}if(f==='query')strategy='manual';update();renderCandidates();void persist()});$('refresh').onclick=()=>{reset();update();void persist()};$('all').onclick=async()=>{await persist();for(const s of searches)if(marketSelected(s))await chrome.tabs.create({url:s.url,active:false})};$('capture').onclick=()=>add(true);$('add').onclick=()=>add(false);$('clear').onclick=async()=>{if(confirm('Clear all saved comparisons?')){records=[];await writeLocal({records});renderRecords()}};load().catch(()=>{$('status').textContent='Could not initialize. Reopen the extension.'});
function showDiagnostics(){const p=current||{}; $('diagnostics').textContent=JSON.stringify({asin:p.asin,title:p.title,brand:p.brand,model:p.model,kind:p.kind,price:p.price,identitySource:p.identitySource,fieldSources:p.fieldSources,attributes:p.attributes,variations:p.variations,variationSources:p.variationSources,queries:Market.queries(p,excluded),excludedVariations:excluded},null,2);}
$('copyDiagnostics').onclick=async()=>{try{await navigator.clipboard.writeText($('diagnostics').textContent);$('status').textContent='Diagnostics copied.'}catch{$('status').textContent='Select and copy the diagnostics text manually.'}};
async function activeTab(){return (await chrome.tabs.query({active:true,currentWindow:true}))[0]}
let activeSnapshot=null, activeSnapshotInitialized=false, navigationVersion=0, navigationTimer, refreshSequence=0;
function sameProductTab(a,b){return a?.id===b?.id&&Market.asinFromUrl(a?.url)===Market.asinFromUrl(b?.url);}
function observeActive(snapshot){if(activeSnapshotInitialized&&!sameProductTab(snapshot,activeSnapshot)){++navigationVersion;clearTimeout(navigationTimer);}activeSnapshot=snapshot;activeSnapshotInitialized=true;}
let importLabelSequence=0;
async function updateImportLabel(){const sequence=++importLabelSequence;try{const origins=(await chrome.permissions.getAll?.())?.origins||[];if(sequence===importLabelSequence)$('detect').textContent=origins.includes('https://www.amazon.com/*')?'Refresh product':'Import from Amazon';}catch{if(sequence===importLabelSequence)$('detect').textContent='Import from Amazon';}}
chrome.permissions.onAdded?.addListener(()=>void updateImportLabel());chrome.permissions.onRemoved?.addListener(()=>void updateImportLabel());void updateImportLabel();
async function refreshActive(){const sequence=++refreshSequence;const snapshot=await activeTab();if(sequence!==refreshSequence)return;observeActive(snapshot);const id=Market.asinFromUrl(snapshot?.url);if(!ready||manualMode||!id||id===key)return;const version=++navigationVersion;clearTimeout(navigationTimer);navigationTimer=setTimeout(async()=>{if(!ready||manualMode||version!==navigationVersion)return;const tab=await activeTab();if(Market.asinFromUrl(tab?.url)!==id)return;const granted=await chrome.permissions.contains({origins:['https://www.amazon.com/*']});if(!ready||manualMode||version!==navigationVersion)return;if(!granted){ $('status').textContent='New Amazon product. Choose Import from Amazon to enable automatic product updates.';return;}try{await readProduct(tab,false)}catch(e){$('status').textContent='Automatic read failed: '+e.message}},500);}
chrome.tabs.onActivated.addListener(()=>void refreshActive());chrome.tabs.onUpdated.addListener((id,change)=>{if(change.url||change.status==='complete')void refreshActive()});void refreshActive();
async function access(tab){try{const u=new URL(tab.url||'');return await chrome.permissions.request({origins:[u.origin+'/*']})}catch{return false}}
async function extractActiveProduct(tab,asin){
  const [result]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:extract,args:[null,null,asin]});
  const now=await activeTab();
  const product=result?.result;
  if(now?.id===tab.id&&Market.asinFromUrl(now.url)===asin&&product?.asin===asin&&Market.asinFromUrl(product.url)===asin)return product;
  return null;
}
async function readProduct(tab,force){if(manualMode&&!force)return;const revision=navigationVersion;const wanted=Market.asinFromUrl(tab?.url);if(!ready||!wanted||(!force&&wanted===key))return;const product=await extractActiveProduct(tab,wanted);if(!ready||!product||revision!==navigationVersion)return;await persist();if(!ready||revision!==navigationVersion)return;const latest=await activeTab();if(!ready||revision!==navigationVersion||latest?.id!==tab.id||Market.asinFromUrl(latest.url)!==wanted)return;manualMode=false;const changed=key!==wanted;current=product;key=current.asin;excluded=[];expanded.clear();sourceIsActive=true;const d=drafts[key];if(d){for(const f of fields)$(f).value=d[f]??'';strategy=d.strategy||'manual';excluded=d.excluded||[];const q=showIdentity();if(strategy!=='manual')$('query').value=q[strategy]||q.defaultQuery;}else reset();showDiagnostics();update();renderCandidates();await persist();if(!ready||revision!==navigationVersion)return;$('status').textContent='Amazon product detected. Search draft restored or initialized.';if(changed&&settings.autoCompare){if(busy)pendingAuto=true;else void runComparison(false);}}
$('manualSearch').onclick=async()=>{manualMode=true;++navigationVersion;clearTimeout(navigationTimer);cancelInitialRead?.(null);if(!ready)return;const previousSave=persist();collection?.abort();pendingAuto=false;current=null;key='manual';sourceIsActive=false;excluded=[];expanded.clear();const d=drafts.manual;if(d){for(const f of fields)$(f).value=d[f]??'';strategy='manual';showIdentity();}else reset();$('status').textContent='Enter a product manually. Amazon access is optional.';showDiagnostics();update();renderCandidates();const manualSave=persist();await Promise.all([previousSave,manualSave]);};
$('detect').onclick=async()=>{if(!ready)return;const revision=++navigationVersion;clearTimeout(navigationTimer);try{const tab=activeSnapshot;if(!Market.asinFromUrl(tab?.url)){ $('status').textContent='Open an Amazon product tab first.';return}const granted=await access(tab);void updateImportLabel();if(!ready||revision!==navigationVersion)return;const latest=await activeTab();if(!ready||revision!==navigationVersion||latest?.id!==tab.id||Market.asinFromUrl(latest.url)!==Market.asinFromUrl(tab.url))return;if(!granted){$('status').textContent='Amazon access was not granted.';return}await readProduct(latest,true)}catch(e){if(ready&&revision===navigationVersion)$('status').textContent='Could not read product: '+e.message}};
const adapters = [
  {id:'KSL',link:'KSL Classifieds',host:/^classifieds\.ksl\.com$/,search:/^\/search\/keyword\//,listing:/^\/listing\/\d+(?:\/|$)/i},
  {id:'Facebook',link:'Facebook Marketplace',host:/^www\.facebook\.com$/,search:/^\/marketplace\/[a-z0-9-]+\/search\/$/i,listing:/^\/marketplace\/item\/\d+(?:\/|$)/i},
  {id:'Craigslist',link:'Craigslist',host:/(^|\.)craigslist\.org$/,search:/^\/search\/sss$/,listing:/\/\d+\.html$/i},
  {id:'eBay',link:'eBay',host:/^www\.ebay\.com$/,search:/^\/sch\/i\.html$/,listing:/^\/itm\/(?:[^/]+\/)?\d+(?:\/|$)/i},
];
// An adapter requires documented authorization for direct and rendered-page collection.
const releaseMarkets = [];
// Add exact HTTPS origins only after the image provider authorizes this use.
const imageOrigins = {};
const maxImageBytes = 1024 * 1024;
const maxListingBytes = 12_000_000;
function safeHttpsUrl(value){
  if(typeof value!=='string')return null;
  try{
    const url=new URL(value);
    return url.protocol==='https:'&&!url.username&&!url.password&&!url.port?url:null;
  }catch{
    return null;
  }
}
function amazonProductLink(value){
  const url=safeHttpsUrl(value);
  if(url?.hostname==='amazon.com')url.hostname='www.amazon.com';
  const asin=url&&Market.asinFromUrl(url.href);
  return asin?`https://www.amazon.com/dp/${asin}`:null;
}
function marketplaceListingLink(value,adapter){
  const url=safeHttpsUrl(value);
  if(!url||!adapter.host.test(url.hostname)||!adapter.listing.test(url.pathname))return null;
  url.search='';
  url.hash='';
  return url.href;
}
let selectedMarkets = adapters.map(({id})=>id);
let collection;
const enabled = ()=>adapters.filter(({id})=>releaseMarkets.includes(id)&&selectedMarkets.includes(id));
const marketSelected = search=>selectedMarkets.includes(adapterFor(search.name)?.id);
function retrievableSearches(){
  const eligible=enabled();
  return searches.filter(search=>search.name!=='eBay sold'&&eligible.includes(adapterFor(search.name)));
}
const adapterFor = name=>adapters.find(({link})=>link===(name==='eBay sold'?'eBay':name));
function initMarketSettings(saved){
  $('listingRetrieval').hidden=!releaseMarkets.length;
  if(Array.isArray(saved))selectedMarkets=saved.filter(id=>adapters.some(source=>source.id===id));
  for(const {id} of adapters){
    const label=node('label','','check'),checkbox=document.createElement('input');
    checkbox.type='checkbox';
    checkbox.checked=selectedMarkets.includes(id);
    checkbox.onchange=()=>{
      selectedMarkets=checkbox.checked?[...selectedMarkets,id]:selectedMarkets.filter(value=>value!==id);
      if(releaseMarkets.includes(id)){
        collection?.abort();
        $('collectStatus').textContent='';
      }
      update();
      renderCandidates();
      void writeLocal({selectedMarkets});
    };
    label.append(checkbox,document.createTextNode(id));
    $('marketplaces').append(label);
  }
}
function updateMarketButtons(){
  const active=enabled();
  $('history').closest('label').hidden=!active.some(({id})=>id==='eBay');
  $('imageMatch').closest('label').hidden=!imageOrigins.Amazon||!active.some(({id})=>imageOrigins[id]);
  for(const name of ['collect','forceCollect','collectCurrent'])$(name).disabled=busy||!active.length;
  if(!active.length)$('collectStatus').textContent=releaseMarkets.length?'Select a marketplace with automatic matching available, or open manual search links.':'Manual search links are ready when your search criteria are valid. Automatic price matching is not enabled in this version pending authorized marketplace access.';
}
function renderVariations(){const root=$('variationControls');root.replaceChildren();for(const [k,v] of Object.entries(current?.variations||{})){const l=node('label','','check'),c=document.createElement('input');c.type='checkbox';c.checked=!excluded.includes(k);c.onchange=()=>{excluded=c.checked?excluded.filter(x=>x!==k):[...excluded,k];const q=Market.queries(current,excluded);if(strategy!=='manual')$('query').value=q[strategy]||q.defaultQuery;else $('status').textContent='Manual query retained. Select a preset to apply variation changes.';showIdentity();showDiagnostics();update();renderCandidates();void persist()};l.append(c,document.createTextNode(' Include '+(k.toLowerCase()==='size'?'size / capacity':k)+': '+v));root.append(l)}}
function renderCandidates(){const root=$('candidates');root.replaceChildren();const entry=candidatesByKey[key];const active=enabled();$('clearCandidates').hidden=!ready||(!entry&&!active.length);const h=settings.history&&active.some(({id})=>id==='eBay')?entry?.history:null;$('historyResult').textContent=h?.count?`eBay dated sold-listing sample: median $${h.median.toFixed(2)} (${h.count} matching listing prices, excludes shipping/tax; not verified transaction prices).`:h?.state||'';const items=Array.isArray(entry)?entry:entry?.items||[];if(!active.length)return;for(const adapter of active){const site=adapter.id;const group=node('section','','result-group');const matching=items.filter(x=>x.site===site);group.append(node('h3',site));if(!matching.length){group.append(node('p',entry?.states?.[site]||'Not searched yet.','muted'));root.append(group);continue;}const count=settings.expandAll||expanded.has(site)?5:1;for(const item of matching.slice(0,count)){const b=node('div','','candidate');b.append(node('div',item.confidence||'Unrated cached match','note'));const priceRow=node('div','','price-row'),priceText=node('strong',item.price==null?'Item price unknown':`$${item.price.toFixed(2)}`),badge=node('span','','saving-badge');priceRow.append(priceText,badge);b.append(node('div',item.title),priceRow,node('div',[item.location,item.condition||'Condition unverified'].filter(Boolean).join(' · '),'note'));if(item.searchQuery&&item.searchQuery!==entry?.query)b.append(node('div','Broadened search: '+item.searchQuery,'note'));if(item.specEvidence?.matches||item.specEvidence?.conflicts)b.append(node('div',`Specification mentions: ${item.specEvidence.matches} match, ${item.specEvidence.conflicts} conflict (title only)`,'note'));if(settings.imageMatch&&imageOrigins.Amazon&&imageOrigins[site]&&Number.isFinite(item.imageSimilarity))b.append(node('div',`Thumbnail similarity: ${Math.round(item.imageSimilarity*100)}% (visual signal only)`,'note'));b.append(node('div','Warranty / returns: verify on listing','note'));const online=site==='eBay'&&item.shippingStatus!=='pickup';if(site==='eBay'){b.append(node('div',Number.isFinite(item.shipping)?(item.shipping===0?'Free shipping':`Shipping: $${item.shipping.toFixed(2)}`):item.shippingStatus==='pickup'?'Local pickup only':'Shipping unknown — verify listing','note'));const total=Market.deliveredTotal(item);if(online)b.append(node('strong',total===null?'Delivered total: unknown':`Delivered total: $${total.toFixed(2)} (before tax)`));}const costLine=node('div','','note'),savingLine=node('div','','note');const renderCost=()=>{const distanceKey=$('zip').value+'|'+item.url;const automatic=Geo.estimate(item,$('zip').value);const miles=distances[distanceKey]??distances[item.url]??automatic?.miles;const num=x=>x===''||x==null?null:Number(x);const tax=num(online?settings.onlineTax:settings.localTax);const cost=Market.acquisition(item,{miles:num(miles),rate:num(settings.mileRate),tax});costLine.textContent=cost===null?'Estimated acquisition total: unknown':`Estimated acquisition total: $${cost.toFixed(2)}`;const ref=Market.price($('referencePrice').value)??Market.price(current?.price);const raw=Market.savings(ref,online?Market.deliveredTotal(item):item.price);const refTotal=ref===null||num(settings.onlineTax)===null?null:ref*(1+num(settings.onlineTax)/100);const save=Market.savings(refTotal,cost);const shown=save||raw;badge.textContent=shown?`${shown.amount>0?'−':shown.amount<0?'+':''}${Math.abs(shown.percent)}% ${save?'est. total':'price only'}`:'';badge.className='saving-badge '+(shown?(shown.amount>0?'positive':shown.amount<0?'negative':'neutral'):'neutral');badge.title=save?'Estimated cost difference from reference price including configured costs':'Advertised price difference only; costs may be unknown';savingLine.textContent=save?`${save.amount>=0?'Estimated savings':'Estimated extra cost'}: $${Math.abs(save.amount).toFixed(2)} (${Math.abs(save.percent)}%) vs reference price (assumes free shipping)`:raw?`${raw.amount>=0?'Price savings':'Extra price'}: $${Math.abs(raw.amount).toFixed(2)} (${Math.abs(raw.percent)}%) before tax / travel`:'Savings unavailable until costs are known';};if(!online){const l=node('label','One-way distance (miles)'),d=document.createElement('input');d.type='number';d.min='0';d.step='0.1';const dk=$('zip').value+'|'+item.url,auto=Geo.estimate(item,$('zip').value);d.value=distances[dk]??distances[item.url]??auto?.miles??'';d.oninput=()=>{if(d.value===''){delete distances[dk];delete distances[item.url];}else distances[dk]=d.value;renderCost();void persist()};l.append(d);b.append(l,node('div',auto?auto.source+'; override with actual driving miles.':'Distance unknown — enter driving miles for total estimate.','note'));}renderCost();b.append(costLine,savingLine);const url=marketplaceListingLink(item.url,adapter);if(url){const a=node('a','Show listing');a.href=url;a.target='_blank';a.rel='noopener noreferrer';b.append(a);}const f=node('div','','feedback-row');for(const [value,label] of [['helpful','Useful match'],['irrelevant','Not relevant'],['purchased','Purchased']]){const fb=node('button',feedback[key+'|'+item.url]===value?'✓ '+label:label,'secondary');fb.onclick=()=>{if(feedback[key+'|'+item.url]===value)delete feedback[key+'|'+item.url];else feedback[key+'|'+item.url]=value;void persist();renderCandidates()};f.append(fb);}b.append(f);group.append(b);}if(matching.length>1&&!settings.expandAll){const button=node('button',expanded.has(site)?'Show fewer':`Show all ${matching.length} matches`,'secondary');button.onclick=()=>{expanded.has(site)?expanded.delete(site):expanded.add(site);renderCandidates()};group.append(button)}root.append(group);}if(entry?.query&&(entry.query!==$('query').value||(entry.signature&&entry.signature!==JSON.stringify(retrievableSearches().map(s=>s.url)))))root.prepend(node('p','Saved matches use earlier search criteria: '+entry.query+'. Search again to update.','muted'));}
function feedbackFor(k){return Object.fromEntries(Object.entries(feedback).filter(([id])=>id.startsWith(k+'|')).map(([id,v])=>[id.slice(k.length+1),v]));}
function permittedOrigins(selected){
  return [...new Set(selected.map(search=>new URL(search.url).origin+'/*'))];
}
async function fetchListings(search,signal){
  signal.throwIfAborted();
  const adapter=adapterFor(search.name);
  const loc=safeHttpsUrl(search.url);
  if(!adapter||!enabled().includes(adapter)||!loc||!adapter.host.test(loc.hostname)||!adapter.search.test(loc.pathname)){
    throw Error('Search destination is unavailable');
  }
  const response=await fetch(loc.href,{
    credentials:'omit',
    redirect:'manual',
    referrerPolicy:'no-referrer',
    signal:AbortSignal.any([signal,AbortSignal.timeout(12000)]),
  });
  if(response.type==='opaqueredirect'||response.redirected||(response.status>=300&&response.status<400)
    ||(response.url&&response.url!==loc.href))throw Error('Site redirected the search. Open its search link to continue.');
  if(!response.ok)throw Error(response.status===429?'Rate limited':response.status===401?'Login required':response.status===403?'Access refused':'HTTP '+response.status);
 const html=await (await readBoundedBody(response.body,maxListingBytes)).text();
 signal.throwIfAborted();
 // Template content is inert; remote scripts are never executed or inserted into the extension UI.
 const template=document.createElement('template');template.innerHTML=html;const doc=template.content;
 const items=combineListings(collectVisible(doc,loc,true).items,collectStructured(doc,loc));const visibleText=Array.from(doc.querySelectorAll("h1,h2,h3,[role=alert],.noresults,.srp-save-null-search")).map(x=>x.textContent).join(" ");const empty=!items.length&&/\b(?:no results|no matches|no listings|0 results|couldn.t find any|nothing found)\b/i.test(visibleText);return {items,empty};
}
async function readBoundedBody(body,limit,type){
  if(!body)return new Blob([]);
  const reader=body.getReader();
  const chunks=[];
  let size=0;
  try{
    for(;;){
      const {done,value}=await reader.read();
      if(done)return new Blob(chunks,{type});
      size+=value.byteLength;
      if(size>limit){
        await reader.cancel();
        throw Error('Response too large');
      }
      chunks.push(value);
    }
  }finally{
    reader.releaseLock();
  }
}
async function imageHash(value,source,signal){
  const url=safeHttpsUrl(value);
  if(!url||url.origin!==imageOrigins[source]||signal.aborted)return null;
  let bitmap;
  try{
    const response=await fetch(url.href,{
      credentials:'omit',
      referrerPolicy:'no-referrer',
      redirect:'error',
      signal:AbortSignal.any([signal,AbortSignal.timeout(3500)]),
    });
    const type=response.headers.get('content-type')?.split(';')[0]?.trim()?.toLowerCase();
    if(!response.ok||response.redirected||(response.url&&response.url!==url.href)
      ||!/^image\/(?:jpeg|png|webp)$/.test(type||'')||!response.body){
      await response.body?.cancel();
      return null;
    }

    const image=await readBoundedBody(response.body,maxImageBytes,type);
    signal.throwIfAborted();
    bitmap=await createImageBitmap(image,{resizeWidth:9,resizeHeight:8});
    signal.throwIfAborted();
    const canvas=document.createElement('canvas');
    canvas.width=9;
    canvas.height=8;
    const context=canvas.getContext('2d',{willReadFrequently:true});
    context.drawImage(bitmap,0,0);
    const data=context.getImageData(0,0,9,8).data;
    const luminance=i=>data[i*4]*.299+data[i*4+1]*.587+data[i*4+2]*.114;
    let hash='';
    for(let y=0;y<8;y++)for(let x=0;x<8;x++)hash+=luminance(y*9+x)>luminance(y*9+x+1)?'1':'0';
    return hash;
  }catch{
    return null;
  }finally{
    bitmap?.close();
  }
}
async function collectSearch(s,site,query,product,config){let last='',found=[];const plan=config.relax?Market.relaxationPlan(query,product,config.excluded):[query];for(const q of plan){try{const target=q===query?s:Market.links(q,config.zip,config.radius,config.city).find(x=>x.name===s.name);const incoming=await fetchListings(target,config.signal);config.signal.throwIfAborted();if(!incoming.items.length){last=incoming.empty?'No results for this query.':'No readable results in the response.';if(incoming.empty)continue;break;}found=Market.rankMatches(incoming.items, q,product,config.feedback).map(x=>({...x,searchQuery:q}));if(found.length){if(config.refHash){await Promise.all(found.map(async x=>{const hash=await imageHash(x.image,site,config.signal);const score=Market.hashSimilarity(config.refHash,hash);if(score!==null)x.imageSimilarity=score;}));found.sort((a,b)=>(b.matchScore+(b.imageSimilarity??0)*.2)-(a.matchScore+(a.imageSimilarity??0)*.2));}return {site,items:found,state:q===query?'Found':'Found after relaxing search: '+q};}last='No sufficiently matching title.';}catch(e){last='Could not read source: '+e.message;break;}}return {site,items:[],state:last||'No matches'};}
async function runComparison(interactive,force=false){if(busy||!ready||!enabled().length)return;const selected=retrievableSearches();if(!selected.length){$('collectStatus').textContent='Enter valid search criteria first.';return}const query=$('query').value,product=current||{},productKey=key,config={...settings,feedback:feedbackFor(key),excluded:[...excluded],zip:$('zip').value,radius:$('radius').value,city:$('city').value};const signature=JSON.stringify(selected.map(s=>s.url));const cacheSignature=JSON.stringify([signature,config.relax,config.history,config.imageMatch,imageOrigins,product.model,product.variations,config.excluded,config.feedback]);if(!force&&Market.fresh(candidatesByKey[productKey],cacheSignature)){renderCandidates();$('collectStatus').textContent='Showing cached results (15-minute cache). Use Refresh matches for a new search.';return;}busy=true;collection=new AbortController();config.signal=collection.signal;updateMarketButtons();try{const origins=permittedOrigins(selected);const granted=await (interactive?chrome.permissions.request({origins}):chrome.permissions.contains({origins}));
if(config.signal.aborted)return;
if(!granted){
  $('collectStatus').textContent=interactive
    ?'Marketplace access was not granted. You can still open its search link.'
    :'Automatic comparison skipped because marketplace access is missing. Run a manual comparison to request access.';
  return;
}const entry={query,signature,cacheSignature,items:[],states:Object.fromEntries(enabled().map(({id})=>[id,'Searching…']))};candidatesByKey[productKey]=entry;if(key===productKey)renderCandidates();$('collectStatus').textContent='Searching without opening tabs…';if(config.imageMatch&&enabled().some(({id})=>imageOrigins[id]))config.refHash=await imageHash(product.image,'Amazon',config.signal);const work=selected.map(async s=>{const site=adapterFor(s.name).id;const r=await collectSearch(s,site,query,product,config);if(config.signal.aborted)return;entry.items.push(...r.items);entry.states[site]=r.state;if(key===productKey)renderCandidates();});if(config.history&&selected.some(s=>s.name==='eBay'))work.push((async()=>{try{const sold=Market.links(query,config.zip,config.radius,config.city).find(x=>x.name==='eBay sold');const rows=await fetchListings(sold,config.signal);const sample=Market.rankMatches(rows.items.filter(x=>x.soldEvidence&&Number.isFinite(x.price)),query,product).filter(x=>['Model match','Likely match'].includes(x.confidence));entry.history={count:sample.length,median:Market.median(sample.map(x=>x.price)),state:'No readable dated matching sold listings.'};}catch(e){entry.history={state:'Sold-price sample unavailable: '+e.message};}if(!config.signal.aborted&&key===productKey)renderCandidates();})());await Promise.all(work);if(config.signal.aborted){if(candidatesByKey[productKey]===entry)delete candidatesByKey[productKey];renderCandidates();return;}entry.completedAt=Date.now();await writeLocal({candidatesByKey});$('collectStatus').textContent=`${entry.items.length} matches across ${new Set(entry.items.map(x=>x.site)).size} sources. No search tabs opened.`;}catch(e){$('collectStatus').textContent='Search failed: '+e.message}finally{busy=false;collection=null;updateMarketButtons();if(pendingAuto){pendingAuto=false;if(settings.autoCompare)void runComparison(false)}}}
$('collect').onclick=()=>runComparison(true);$('forceCollect').onclick=()=>runComparison(true,true);
$('collectCurrent').onclick=async()=>{
  if(busy||!enabled().length)return;
  collection=new AbortController();
  const {signal}=collection;
  busy=true;
  updateMarketButtons();
  try{
    const tab=await activeTab();
    const url=new URL(tab?.url||'about:blank');
    const source=url.protocol==='https:'&&enabled().find(adapter=>adapter.host.test(url.hostname));
    if(signal.aborted)return;
    if(!source)throw Error('Open a selected marketplace search first.');
    const granted=await access(tab);
    if(signal.aborted)return;
    if(!granted)throw Error('Permission not granted');
    const [r]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:collectVisible});
    if(signal.aborted)return;
    const site=r.result?.site;
    if(site!==source.id)throw Error('Marketplace page changed.');
    const items=Market.rankMatches(r.result?.items||[],$('query').value,current||{},feedbackFor(key));const entry=candidatesByKey[key]||{query:$('query').value,items:[],states:{}};if(Array.isArray(entry))throw Error('Refresh legacy cache first.');entry.items=entry.items.filter(x=>x.site!==site).concat(items);entry.states[site]=items.length?'Read from open page':'No matching readable listings';entry.completedAt=0;candidatesByKey[key]=entry;await writeLocal({candidatesByKey});renderCandidates();$('collectStatus').textContent=entry.states[site];}catch(e){if(!signal.aborted)$('collectStatus').textContent=e.message}finally{busy=false;collection=null;updateMarketButtons();}};
for(const k of Object.keys(settings)){const el=$(k);el.addEventListener('change',()=>{settings[k]=el.type==='checkbox'?el.checked:el.value;update();renderCandidates();void persist()});}
$('clearCandidates').onclick=async()=>{if(confirm('Clear collected candidates for this product?')){delete candidatesByKey[key];await writeLocal({candidatesByKey});renderCandidates()}};

function retirePanel(message='Local data cleared. Reopen the side panel to start again.'){
  ready=false;
  collection?.abort();
  clearTimeout(navigationTimer);
  for(const element of document.querySelector('main').children)element.hidden=element!==$('status');
  $('status').textContent=message;
  $('status').tabIndex=-1;
  $('status').focus();
}
chrome.storage.onChanged?.addListener((changes,area)=>{
  if(area!=='local'||!storageInitialized)return;
  if(changes.resetGeneration&&changes.resetGeneration.newValue!==storageGeneration){
    storageInvalidated=true;
    retirePanel('Local data reset started. Reopen the side panel to continue.');
  }
  if(storageInvalidated&&changes.resetPending&&!changes.resetPending.newValue)retirePanel();
});
$('resetLocalData').onclick=async()=>{
  if(!ready||!confirm('Delete all SecondHandScout data saved in this Chrome profile?'))return;
  ready=false;
  collection?.abort();
  $('resetLocalData').disabled=true;
  try{
    await navigator.locks.request(storageLock,async()=>{
      await chrome.storage.local.set({resetGeneration:crypto.randomUUID(),resetPending:true});
      await finishPendingReset();
    });
    retirePanel();
  }catch{
    retirePanel('Could not finish clearing local data. Reopen the side panel to retry.');
  }
};
