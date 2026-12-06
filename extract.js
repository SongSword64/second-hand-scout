// Self-contained because Chrome serializes this function into the active tab.
function extract(doc=document, loc=location, expectedAsin){
 doc ??= document;
 loc ??= location;
 const match=loc.pathname.match(/\/(?:dp|gp\/product)\/([A-Z0-9]{10})(?:\/|$)/i);
 // Recheck the actual document before reading it if the tab navigated after URL validation.
 if(expectedAsin){
  const url=new URL(loc.href);
  if(url.protocol!=='https:'||url.origin!=='https://www.amazon.com'||url.username||url.password
    ||match?.[1].toUpperCase()!==expectedAsin)return null;
 }
 const text=s=>{const el=doc.querySelector(s);return (el?.getAttribute('content')||el?.textContent||'').trim().replace(/\s+/g,' ')};
 const valid=s=>typeof s==='string'&&s.trim()&&!/^(subtotal|cart|shopping cart|checkout|amazon\.com|sign in|search results)(\s*[:(].*|\s*\$.*)?$/i.test(s.trim());
 const first=arr=>arr.find(valid)||'';
 const amazon=/(^|\.)amazon\.com$/i.test(loc.hostname);const products=[];
 function walk(x){if(!x||typeof x!=='object')return;if(Array.isArray(x)){x.forEach(walk);return}if([x['@type']].flat().includes('Product'))products.push(x);if(x['@graph'])walk(x['@graph']);}
 for(const s of doc.querySelectorAll('script[type="application/ld+json"]'))try{walk(JSON.parse(s.textContent))}catch{}
 const p=products[0]||{},o=Array.isArray(p.offers)?p.offers[0]:p.offers||{};
 let title,raw,model='',brand='',kind='',asin='',identitySource='',attributes={},fieldSources={},variations={},variationSources={};
 const normalize=v=>String(v||'').replace(/[\u200e\u200f\u202a-\u202e]/g,'').replace(/\s+/g,' ').trim();
 const put=(k,v)=>{k=normalize(k).replace(/[:：]$/,'').toLowerCase();v=normalize(v);if(k&&v&&!attributes[k])attributes[k]=v;};
 const pick=(...keys)=>keys.map(k=>attributes[k]).find(Boolean)||'';
 if(amazon){
  const slug=match?loc.pathname.slice(0,match.index).split('/').filter(Boolean).pop():'';
  let fallback='';try{fallback=decodeURIComponent(slug||'').replace(/-/g,' ')}catch{}
  title=match?first([text('#productTitle'),text('#title #productTitle'),text('#title'),p.name,text('meta[property="og:title"]'),String(doc.title||'').replace(/^Amazon\.com\s*:\s*/i,'').replace(/\s*:\s*[^:]+$/,'') ,fallback]):'';
  raw=match?['#corePrice_feature_div .a-price .a-offscreen','#corePriceDisplay_desktop_feature_div .a-price .a-offscreen','#priceblock_ourprice','#priceblock_dealprice','meta[property="product:price:amount"]'].map(text).find(Boolean)||o.price||'':'';
  if(match){
   asin=match[1].toUpperCase();
   for(const row of doc.querySelectorAll('#productDetails_techSpec_section_1 tr, #productDetails_techSpec_section_2 tr, #productDetails_detailBullets_sections1 tr, #productOverview_feature_div tr, #poExpander tr, #productDetails_feature_div tr, #productFactsDesktop_feature_div tr, #productDetails_db_sections tr, #productDetails_feature_div table tr, #productFactsDesktop_feature_div table tr')){
    const cells=row.querySelectorAll('th, td');if(cells.length>=2)put(cells[0].textContent,cells[1].textContent);
   }
   for(const row of doc.querySelectorAll('#detailBullets_feature_div li, #detailBulletsWrapper_feature_div li')){
    const label=row.querySelector('.a-text-bold');if(label){const key=label.textContent;put(key,row.textContent.replace(key,''));}
   }
   // Read only the active variation label or selected control, never option lists.
   const variationKeys={style:['style_name','style'],color:['color_name','color'],size:['size_name','size'],pattern:['pattern_name','pattern'],configuration:['configuration','configuration_name'],capacity:['capacity','capacity_name']};
   const variationLabels={style:['style','style name'],color:['color','color name','colour'],size:['size','size name'],pattern:['pattern','pattern name'],configuration:['configuration','configuration name'],capacity:['capacity']};
   const variationValue=(v,k)=>{v=normalize(v).replace(new RegExp('^'+k+'(?:\\s+name)?\\s*:\\s*','i'),'').trim();return v&&v.length<=100&&!/^(select(?: an?)?(?: option| size| color| style)?|choose(?: an?)?(?: option)?|see all|n\/a|not applicable|unknown|none|varies)$/i.test(v)?v:'';};
   for(const [k,ids] of Object.entries(variationKeys)){
    for(const id of ids){
     const root=doc.querySelector('#variation_'+id);
     const selected=first([text('#inline-twister-expanded-dimension-text-'+id),text('#variation_'+id+' .selection'),root?.querySelector?.('select')?.selectedOptions?.[0]?.textContent,root?.querySelector?.('[aria-checked="true"]')?.getAttribute('title'),root?.querySelector?.('.swatchSelect')?.getAttribute('title'),root?.querySelector?.('.swatchSelect img')?.getAttribute('alt')]);
     const v=variationValue(selected,k);if(v){variations[k]=v;variationSources[k]='Selected Amazon variation';break;}
    }
    if(!variations[k]){const v=variationValue(pick(...variationLabels[k]),k);if(v){variations[k]=v;variationSources[k]='Specification table';}}
    if(!variations[k]&&typeof p[k]==='string'){const v=variationValue(p[k],k);if(v){variations[k]=v;variationSources[k]='JSON-LD';}}
   }
   brand=pick('brand','brand name');model=pick('item model number','model number','model no.','model #','manufacturer part number','part number','product model number');kind=pick('product type','item type name','product category');
   if(brand||model)identitySource='Amazon specifications';if(brand)fieldSources.brand='Specification table';if(model)fieldSources.model='Specification table';if(kind)fieldSources.kind='Specification table';
   const structuredBrand=typeof p.brand==='string'?p.brand:p.brand?.name;
   brand=brand||normalize(structuredBrand)||text('#bylineInfo').replace(/^Visit the | Store$|^Brand:\s*/gi,'');
   model=model||normalize(typeof p.model==='string'?p.model:p.model?.name)||normalize(p.mpn);
   if(brand&&!fieldSources.brand)fieldSources.brand=structuredBrand?'JSON-LD':'Amazon byline';if(model&&!fieldSources.model)fieldSources.model='JSON-LD';
   const modelName=pick('model name','series','product model');
   if(!model&&modelName&&/\d/.test(modelName)&&modelName.length<=60&&!/\b(gb|tb|ram|ssd|intel|ryzen|processor|inch)\b/i.test(modelName)){model=modelName;fieldSources.model='Model name / series specification';}
   if(/^(n\/?a|unknown|not applicable|generic|none|\s*)$/i.test(model)||model.length>80||model.toUpperCase()===asin)model='';
   if(!identitySource&&(brand||model))identitySource='Product metadata';
   if(!brand){brand=pick('manufacturer');if(brand)fieldSources.brand='Manufacturer specification';}
   if(!identitySource&&brand)identitySource='Amazon specifications (manufacturer fallback)';
   const categories=[['plush toy',/\b(?:plush(?: toy|ie|ies)?|stuffed animal|soft toy)\b/i],['action figure',/\baction figures?\b/i],['t-shirt',/\b(?:t-shirt|tee shirt)\b/i],['hoodie',/\bhoodies?\b/i],['air fryer',/\bair fryers?\b/i],['miter saw',/\bmit[er]+ saw\b/i],['circular saw',/\bcircular saw\b/i],['table saw',/\btable saw\b/i],['impact driver',/\bimpact driver\b/i],['drill',/\bdrill\b/i],['television',/\b(?:televisions?|smart tv|qled|oled tv|tv)\b/i],['laptop',/\b(?:laptops?|notebook computer|chromebook|notebook|portable computer)\b/i],['desk chair',/\b(?:office|desk|computer|gaming) chair\b/i],['coffee table',/\bcoffee table\b/i],['dining table',/\bdining table\b/i],['end table',/\b(?:end|side) table\b/i],['nightstand',/\bnightstands?\b/i],['bookshelf',/\b(?:bookshelf|bookcase)\b/i],['dresser',/\bdressers?\b/i],['bed frame',/\bbed frames?\b/i],['sofa',/\b(?:sofa|couch|loveseat|sectional)\b/i],['desk',/\bdesks?\b/i],['chair',/\bchairs?\b/i],['table',/\btables?\b/i],['cabinet',/\bcabinets?\b/i],['monitor',/\bmonitors?\b/i],...['vacuum','coffee maker','pressure cooker','headphones','blender','microwave','refrigerator','toaster','stand mixer'].map(x=>[x,new RegExp('\\b'+x+'s?\\b','i')])];
   const infer=t=>categories.find(([,re])=>re.test(t||''))?.[0]||'';
   const kindFromSpec=infer(kind),kindFromTitle=infer(title),kindFromUrl=infer(fallback);kind=kindFromSpec||kindFromTitle||kindFromUrl||((kind&&kind.length<=45&&!/[,;|]/.test(kind))?kind:'');if(kind)fieldSources.kind=kindFromSpec?'Normalized specification':kindFromTitle?'Title inference':kindFromUrl?'URL inference':'Specification table';if(!model)delete fieldSources.model;

   if(!identitySource)identitySource='Product title / URL fallback';
  }
  // Never infer a product from a cart heading or use cart totals.
  if(!title&&match)title=first([fallback]);
  if(!title)raw='';
 }else{
  title=first([p.name,text('meta[property="og:title"]'),text('h1'),doc.title]);
  raw=o.price??o.lowPrice??text('meta[property="product:price:amount"]');
  if(!raw)raw=text('.x-price-primary span')||text('[itemprop="price"]');
 }
 const image=doc.querySelector('#landingImage')?.getAttribute?.('src')||doc.querySelector('meta[property="og:image"]')?.getAttribute?.('content')||'';
 return {image,title,price:String(raw||'').trim(),url:loc.href,host:loc.hostname,model,brand,kind,asin,identitySource,attributes,fieldSources,variations,variationSources};
}
if(typeof module!=='undefined')module.exports=extract;
