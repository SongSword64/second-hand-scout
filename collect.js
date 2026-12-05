// Executed only on explicit user request in the current tab. No network calls.
function collectVisible(doc=document,loc=location,staticPage=false){
 const host=loc.hostname;const site=host==='classifieds.ksl.com'?'KSL':host==='www.facebook.com'?'Facebook':(host==='craigslist.org'||host.endsWith('.craigslist.org'))?'Craigslist':host==='www.ebay.com'?'eBay':'';
 if(!site)return {site:'',items:[]};
 const rules={KSL:/\/listing\/\d+/i,Facebook:/\/marketplace\/item\/\d+/i,Craigslist:/\/\d+\.html$/i,eBay:/\/itm\/(?:[^/]+\/)?\d+/i};
 const items=[],seen=new Set();const clean=s=>String(s||'').replace(/\s+/g,' ').trim();const cardText=el=>{if(!staticPage||!el?.ownerDocument?.createTreeWalker)return el?.innerText||el?.textContent||'';const w=el.ownerDocument.createTreeWalker(el,4);const parts=[];while(w.nextNode()){const t=clean(w.currentNode.nodeValue);if(t&&!w.currentNode.parentElement?.closest('script,style,noscript'))parts.push(t);}return parts.join('\n');};
 for(const a of doc.querySelectorAll('a[href]')){
  let u;try{u=new URL(a.getAttribute?.('href')||a.href,loc.href)}catch{continue}if((u.hostname!==host&&!(site==='Craigslist'&&/(^|\.)craigslist\.org$/.test(u.hostname)))||u.protocol!=='https:'||!rules[site].test(u.pathname))continue;
  if(!staticPage&&a.getClientRects&&!a.getClientRects().length)continue;
  u.search='';u.hash='';if(seen.has(u.href))continue;
  let card=a.closest('article,li,[data-testid="listing-card"],.cl-search-result,.s-item,.s-card,.listing-item,.listing-card')||a;
  if(site==='Facebook'){let parent=a;for(let i=0;i<4&&parent;i++,parent=parent.parentElement){const text=clean(cardText(parent));const urls=new Set(Array.from(parent.querySelectorAll?.('a[href]')||[]).map(x=>String(x.getAttribute?.('href')||x.href||'').match(/\/marketplace\/item\/(\d+)/)?.[1]).filter(Boolean));if(urls.size>1)break;if(text.includes('$')&&text.length<750){card=parent;break;}}}
  if(card===a&&a.parentElement&&a.parentElement.querySelectorAll('a[href]').length<=3)card=a.parentElement;
  const raw=clean(cardText(card));const amounts=[...raw.matchAll(/\$\s*([\d,]+(?:\.\d{2})?)(?![\d.])/g)].map(m=>Number(m[1].replace(/,/g,'')));const unique=[...new Set(amounts)];
  let price=unique.length===1?unique[0]:null,shipping=null,shippingStatus='unknown';
  if(site==='Facebook'){const lines=cardText(card).split(/\n/).map(clean);const standalone=lines.filter(x=>/^\$\s*[\d,]+(?:\.\d{2})?$/.test(x));const dedicated=card.querySelector('[data-testid="marketplace-listing-price"],[itemprop="price"]');const explicit=clean(dedicated?.getAttribute?.('content')||dedicated?.textContent);if(/^\$?\s*[\d,]+(?:\.\d{2})?$/.test(explicit))price=Number(explicit.replace(/[$, ]/g,''));else if(standalone.length===1)price=Number(standalone[0].replace(/[$, ]/g,''));else if(standalone.length>1)price=null;}
  if(site==='Craigslist'){const v=clean(card.querySelector('.priceinfo,.result-price,.price')?.textContent);if(/^\$[\d,]+(?:\.\d{2})?$/.test(v))price=Number(v.replace(/[$,]/g,''));}
  if(site==='eBay'){
   // Read dedicated price and shipping elements separately: never mix postage with item price.
   const textFor=(selectors)=>{for(const selector of selectors){const el=card.querySelector(selector);const value=clean(el?.innerText||el?.textContent);if(value)return value;}return '';};
   const itemText=textFor(['.s-item__price','.s-card__price','[data-testid="item-price"]']);
   const shippingText=textFor(['.s-item__shipping','.s-item__logisticsCost','.s-card__shipping','[data-testid="shipping-price"]'])||clean(cardText(card).split(/\n/).find(line=>/\b(?:shipping|delivery|postage|local pickup)\b/i.test(line)));
   const money=text=>{const matches=[...text.matchAll(/(?:US\s*)?\$\s*([\d,]+(?:\.\d{2})?)(?![\d.])/gi)].map(m=>Number(m[1].replace(/,/g,'')));return matches.length===1&&Number.isFinite(matches[0])?matches[0]:null;};
   price=money(itemText);
   if(!itemText&&unique.length===1&&!shippingText)price=unique[0];
   if(/\b(?:free\s+(?:standard\s+|expedited\s+)?(?:shipping|delivery|postage)|(?:shipping|delivery|postage)\s*:?\s*free)\b/i.test(shippingText)&&money(shippingText)===null){shipping=0;shippingStatus='free';}
   else if(/\b(?:calculated|varies|see details|contact seller|to be determined)\b/i.test(shippingText)){shippingStatus='calculated';}
   else if(/\b(?:local pickup|local pick-up|pickup only)\b/i.test(shippingText)&&money(shippingText)===null){shippingStatus='pickup';}
   else {shipping=money(shippingText);if(shipping!==null)shippingStatus='paid';}
  }
  let title=clean(card.querySelector('h2,h3,.s-item__title,.s-card__title,.titlestring,.listing-title,[data-testid="listing-title"]')?.textContent||a.getAttribute('aria-label')||a.getAttribute('title')||cardText(a));
  title=title.replace(/\$\s*[\d,]+(?:\.\d{2})?/g,'').trim();if(title.length<3||title.length>220||/^shop on ebay$/i.test(title))continue;
  let location=clean(card.querySelector('.result-location,.nearby,.listing-location,.meta,[data-testid="listing-location"]')?.textContent);if(site==='Facebook'&&!location){const lines=cardText(card).split(/\n/).map(clean);location=lines.find(x=>/^[A-Za-z][A-Za-z .'-]+,\s*(?:[A-Z]{2}|Utah)(?:\s*·.*)?$/.test(x))?.split('·')[0].trim()||'';}const distanceMatch=raw.match(/\b(\d+(?:\.\d+)?)\s*(?:mi(?:les?)?)\s+away\b/i);const reportedMiles=distanceMatch?Number(distanceMatch[1]):null;
  const condition=clean(card.querySelector('.SECONDARY_INFO,.s-item__subtitle,.listing-condition')?.textContent);
  const img=card.querySelector('img');let image='';try{const src=new URL(img?.currentSrc||img?.getAttribute('data-src')||img?.getAttribute('src')||'',loc.href);if(src.protocol==='https:'&&src.href!==loc.href)image=src.href}catch{};
  seen.add(u.href);items.push({site,title,price,location,condition,url:u.href,image,reportedMiles,soldEvidence:/\bSold\s+(?:on\s+)?(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2}/i.test(raw),...(site==='eBay'?{shipping,shippingStatus}:{})});if(items.length>=100)break;
 }return {site,items};
}
function mergeCandidates(previous,incoming){const map=new Map(previous.map(x=>[x.url,x]));for(const x of incoming)map.set(x.url,x);return [...map.values()].slice(-300)}
if(typeof module!=='undefined')module.exports={collectVisible,mergeCandidates};

// Read only JSON already included in the returned document; never execute remote scripts.
function collectStructured(doc,loc){
 const host=loc.hostname,site=host==='www.facebook.com'?'Facebook':host==='classifieds.ksl.com'?'KSL':host==='www.ebay.com'?'eBay':host.endsWith('craigslist.org')?'Craigslist':'';if(!site)return [];
 const results=new Map();let visited=0;
 const str=v=>typeof v==='string'?v.trim():'';
 const numeric=v=>{if(typeof v==='number')return Number.isFinite(v)&&v>=0?v:null;const s=str(v).replace(/^US\s*/i,'').replace(/[$,]/g,'').trim();return /^\d+(?:\.\d{1,2})?$/.test(s)?Number(s):null;};
 const safeUrl=(s,image=false)=>{try{if(!s)return '';const u=new URL(s,loc.href);if(u.protocol!=='https:'||(!image&&u.hostname!==host))return '';if(!image){u.search='';u.hash='';}return u.href}catch{return ''}};
 const walk=(o,depth=0)=>{if(!o||typeof o!=='object'||depth>45||++visited>100000)return;if(Array.isArray(o)){for(const x of o)walk(x,depth+1);return;}
  let title='',url='',price=null,image='',location='',condition='',shipping=null,shippingStatus='unknown';
  if(site==='Facebook'&&str(o.marketplace_listing_title)&&/^\d+$/.test(String(o.id||o.listing_id||''))){title=str(o.marketplace_listing_title);url=safeUrl('/marketplace/item/'+(o.id||o.listing_id)+'/');const lp=o.listing_price||o.price;price=numeric(lp?.formatted_amount??lp?.amount??lp);if(lp?.currency&&lp.currency!=='USD')price=null;image=safeUrl(o.primary_listing_photo?.image?.uri||o.primary_listing_photo?.uri,true);const rg=o.location?.reverse_geocode||o.location||{};location=[rg.city||rg.city_name,rg.state||rg.state_code].filter(v=>typeof v==='string').join(', ');condition=str(o.condition);}
  else if([o['@type']].flat().includes('Product')&&str(o.name)){const offer=Array.isArray(o.offers)?o.offers.length===1?o.offers[0]:null:o.offers;title=str(o.name);url=safeUrl(o.url||offer?.url);price=offer?.priceCurrency&&offer.priceCurrency!=='USD'?null:numeric(offer?.price);const im=Array.isArray(o.image)?o.image[0]:o.image;image=safeUrl(typeof im==='string'?im:im?.url,true);condition=str(offer?.itemCondition).split('/').pop();const rate=offer?.shippingDetails?.shippingRate;shipping=numeric(rate?.value);if(rate?.currency&&rate.currency!=='USD')shipping=null;if(shipping!==null)shippingStatus=shipping===0?'free':'paid';}
  const rules={Facebook:/\/marketplace\/item\/\d+/,KSL:/\/listing\/\d+/,Craigslist:/\/\d+\.html$/,eBay:/\/itm\/(?:[^/]+\/)?\d+/};if(title&&url&&rules[site].test(new URL(url).pathname)&&!results.has(url))results.set(url,{site,title:title.slice(0,220),url,price,image,location,condition,...(site==='eBay'?{shipping,shippingStatus}:{})});
  for(const v of Object.values(o))if(v&&typeof v==='object')walk(v,depth+1);
 };
 for(const script of doc.querySelectorAll('script[type="application/ld+json"],script[type="application/json"]')){try{const raw=script.textContent;if(raw.length<=8_000_000)walk(JSON.parse(raw));}catch{}}
 return [...results.values()].slice(0,100);
}
function combineListings(dom,structured){const map=new Map();for(const item of [...dom,...structured]){const key=item.url.replace(/\/$/,'');const old=map.get(key);if(!old){map.set(key,item);continue;}const next={...old};if(item.site==='Facebook'&&structured.includes(item)&&item.title)next.title=item.title;for(const [k,v] of Object.entries(item))if((next[k]==null||next[k]===''||next[k]==='unknown')&&v!=null&&v!=='')next[k]=v;map.set(key,next);}return [...map.values()];}
if(typeof module!=='undefined')Object.assign(module.exports,{collectStructured,combineListings});
