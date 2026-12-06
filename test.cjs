const assert=require('node:assert/strict'),m=require('./core.js');assert.equal(m.clean('Amazon.com: Drill | Amazon'),'Drill');assert.equal(m.total('1,200.50','10'),1210.5);assert.equal(m.total('free','2'),null);assert.equal(m.price(''),null);const links=m.links('A & B','84003','25','saltlakecity');assert.equal(links.length,7);assert.equal(links[0].url,'https://classifieds.ksl.com/search/keyword/A+%26+B/zip/84003/miles/25/marketType/Sale');assert.equal(m.links('chefman air fryer','84003','10','saltlakecity')[0].url,'https://classifieds.ksl.com/search/keyword/chefman+air+fryer/zip/84003/miles/10/marketType/Sale');assert.equal(new URL(links[1].url).searchParams.get('radius'),'25');assert.equal(new URL(links[5].url).searchParams.get('LH_Sold'),'1');console.log('9 assertions passed');
const extract=require('./extract.js');
const loc=new URL('https://www.amazon.com/Chefman-Air-Fryer-Technology-Touchscreen/dp/B0CNY1YVDD/ref=abc?th=1');
for (const navigatedUrl of [
  'https://example.com/dp/B0CNY1YVDD',
  'http://www.amazon.com/dp/B0CNY1YVDD',
  'blob:https://www.amazon.com/dp/B0CNY1YVDD',
  'https://user:password@www.amazon.com/dp/B0CNY1YVDD',
  'https://amazon.com/dp/B0CNY1YVDD',
  'https://www.amazon.com/s?k=air+fryer',
  'https://www.amazon.com/dp/B0GZ3FK1SW',
]) {
  const unreadable = new Proxy({}, {get() { assert.fail('Read a document that did not match the expected product'); }});
  assert.equal(extract(unreadable,new URL(navigatedUrl),'B0CNY1YVDD'),null);
  assert.equal(m.asinFromUrl(navigatedUrl),navigatedUrl.endsWith('/B0GZ3FK1SW')?'B0GZ3FK1SW':'');
}
function fake(values,title='Subtotal'){return {title,querySelector:s=>values[s]===undefined?null:{getAttribute:()=>null,textContent:values[s]},querySelectorAll:()=>[]};}
assert.equal(extract(fake({'h1':'Subtotal','#productTitle':'Chefman Air Fryer 6 QT'}),loc).title,'Chefman Air Fryer 6 QT');
assert.equal(extract(fake({'h1':'Subtotal'}),loc).title,'Chefman Air Fryer Technology Touchscreen');
assert.equal(extract(fake({'h1':'Subtotal','#productTitle':'Subtotal'}),loc).title,'Chefman Air Fryer Technology Touchscreen');
assert.equal(extract(fake({'h1':'Subtotal'}),new URL('https://www.amazon.com/gp/cart/view.html')).title,'');
assert.equal(extract(fake({'h1':'Subtotal','#corePrice_feature_div .a-price .a-offscreen':'$59.99','#productTitle':'Chefman Air Fryer'}),loc).price,'$59.99');
assert.equal(extract(fake({'h1':'Subtotal'}),loc).price,'');
console.log('6 extraction regression assertions passed');
const specs=fake({'#productTitle':'Chefman Air Fryer with marketing words','#bylineInfo':'Visit the Other Store'});specs.querySelectorAll=s=>s.includes('techSpec')?[['Brand','Chefman'],['Item model number','TEST-123'],['Capacity','6 Quarts']].map(pair=>({querySelectorAll:()=>pair.map(textContent=>({textContent}))})):[];
const identified=extract(specs,loc);assert.equal(identified.brand,'Chefman');assert.equal(identified.model,'TEST-123');assert.equal(identified.asin,'B0CNY1YVDD');assert.equal(identified.attributes.capacity,'6 Quarts');assert.equal(identified.identitySource,'Amazon specifications');assert.equal(m.queries(identified).defaultQuery,'Chefman TEST-123 6 Quarts');assert.equal(m.queries(identified).broad,'Chefman air fryer 6 Quarts');assert.equal(m.queries(identified).comparable,'air fryer 6 Quarts');assert.equal(m.queries(extract(fake({'#productTitle':'Chefman Air Fryer','#bylineInfo':'Visit the Chefman Store'}),loc)).defaultQuery,'Chefman air fryer');console.log('9 structured identity assertions passed');
const hp=new URL('https://www.amazon.com/HP-BrightView-Multi-Core-Copilot-Battery/dp/B0GZ3FK1SW/ref=abc');
const naik=new URL('https://www.amazon.com/NAIKLULU-Computer-M3-6Y30-Processor-Business/dp/B0HPF1YPFM/ref=abc');
function fixture(title,attrs){const d=fake({'#productTitle':title});d.querySelectorAll=s=>s.includes('techSpec')?Object.entries(attrs).map(pair=>({querySelectorAll:()=>pair.map(textContent=>({textContent}))})):[];return d;}
const tv=extract(fixture('Samsung 65-Inch QLED 4K Smart TV with lots of details',{'Brand':'Samsung'}),loc);assert.equal(m.queries(tv).broad,'Samsung television');assert.equal(m.queries(tv).comparable,'television');
const chair=extract(fixture('Comfortable office chair with adjustable lumbar support',{'Brand':'Example'}),loc);assert.equal(m.queries(chair).broad,'Example desk chair');assert.equal(m.queries(chair).comparable,'desk chair');
const h=extract(fixture('HP BrightView Laptop 16GB RAM',{'Brand':'HP','Model Name':'HP 15-fd1234'}),hp);assert.equal(m.queries(h).exact,'HP 15-fd1234');assert.equal(m.queries(h).comparable,'laptop');
const n=extract(fixture('NAIKLULU Notebook Computer',{'Brand':'NAIKLULU','Item model number':'TEST-456'}),naik);assert.equal(m.queries(n).exact,'NAIKLULU TEST-456');assert.equal(m.queries(n).comparable,'laptop');
assert.equal(m.queries(extract(fixture('HP Laptop',{'Brand':'HP','Model Name':'15 inch 16 GB RAM'}),hp)).exact,'');assert.equal(m.queries({brand:'HP',title:'very long descriptive title'}).broad,'HP');
console.log('10 category/model regression assertions passed (synthetic attributes)');
const {collectVisible,mergeCandidates}=require('./collect.js');
function link(href,title,raw){const a={href,innerText:title,textContent:title,getAttribute:()=>null,getClientRects:()=>[{}]};a.closest=()=>({innerText:raw,querySelector:()=>null});return a;}
const base=new URL('https://classifieds.ksl.com/search/keyword/test');
const found=collectVisible({querySelectorAll:()=>[link('https://classifieds.ksl.com/listing/123?ref=x','Air fryer','$25'),link('https://classifieds.ksl.com/listing/123?ref=y','Air fryer','$25'),link('https://classifieds.ksl.com/listing/456','Air fryer two','$40 $50'),link('https://evil.example/listing/123','Other','$1')]},base);
assert.equal(found.site,'KSL');assert.equal(found.items.length,2);assert.equal(found.items[0].price,25);assert.equal(found.items[1].price,null);assert.equal(found.items[0].url,'https://classifieds.ksl.com/listing/123');assert.equal(mergeCandidates(found.items,found.items).length,2);assert.equal(mergeCandidates(found.items,[{...found.items[0],price:22}])[0].price,22);assert.equal(collectVisible({},new URL('https://example.com')).items.length,0);assert.equal(identified.fieldSources.model,'Specification table');assert.equal(h.fieldSources.model,'Model name / series specification');console.log('10 aggregation and diagnostics assertions passed');

const toyLoc=new URL('https://www.amazon.com/Official-Character-Texture-Embroidered-Suitable/dp/B07L37V86M/ref=abc?th=1');
const toy=fixture('Example Official Plush Toy',{Brand:'Example','Item model number':'TEST-777',Style:'Other',Color:'Blue',Size:'Small'});
const old=toy.querySelector;const selected=fake({'#inline-twister-expanded-dimension-text-style_name':'Pikachu','#variation_color_name .selection':'Yellow','#variation_size_name .selection':'Large'});toy.querySelector=s=>selected.querySelector(s)||old(s);
const t=extract(toy,toyLoc);assert.deepEqual(t.variations,{style:'Pikachu',color:'Yellow',size:'Large'});assert.equal(t.variationSources.style,'Selected Amazon variation');assert.equal(t.kind,'plush toy');assert.equal(m.queries(t).exact,'Example TEST-777 Pikachu Yellow size Large');assert.equal(m.queries(t).broad,'Example plush toy Pikachu Yellow size Large');assert.equal(m.queries(t).comparable,'plush toy Pikachu Yellow size Large');assert.equal(m.queries({kind:'television',variations:{size:'65 inch'}}).comparable,'television 65 inch');assert.equal(m.queries({kind:'yellow chair',variations:{color:'Yellow'}}).comparable,'yellow chair');assert.equal(extract(fixture('Plush toy',{Style:'Rabbit'}),toyLoc).variations.style,'Rabbit');assert.equal(extract(fake({'#variation_style_name .selection':'Select an option'}),toyLoc).variations.style,undefined);assert.equal(m.queries({kind:'chair',variations:{size:'Size Large'}}).comparable,'chair Size Large');assert.equal(m.queries({kind:'chair',variations:{style:'Modern',color:'Red'}},['color']).comparable,'chair Modern');console.log('12 variation assertions passed (synthetic DOM fixtures)');
assert.equal(m.asinFromUrl(toyLoc.href),'B07L37V86M');
assert.equal(m.asinFromUrl('https://www.amazon.com/gp/product/B0CNY1YVDD?th=1'),'B0CNY1YVDD');
assert.equal(m.asinFromUrl('https://classifieds.ksl.com/listing/123'),'');
assert.equal(m.asinFromUrl('https://www.amazon.com/s?k=air+fryer'),'');
const matches=[{title:'Air fryer replacement basket',price:10},{title:'Chefman air fryer',price:40},{title:'Ninja air fryer',price:30},{title:'Chefman TEST-123 air fryer',price:60}];
assert.equal(m.bestMatch(matches,'Chefman air fryer',{kind:'air fryer',model:'TEST-123'}),matches[3]);
assert.equal(m.bestMatch(matches,'Chefman air fryer',{kind:'air fryer'}),matches[1]);
assert.equal(m.bestMatch(matches,'Samsung television',{kind:'television'}),null);
assert.equal(m.bestMatch(matches,'',{}),null);
assert.equal(m.bestMatch([{title:'Air fryer replacement basket'}],'air fryer',{kind:'air fryer'}),null); // accessory must not be selected
const imageLink=link('https://classifieds.ksl.com/listing/789','Chefman air fryer','$40');imageLink.closest=()=>({innerText:'$40',querySelector:s=>s==='img'?{currentSrc:'https://images.example.com/item.jpg'}:null});
assert.equal(collectVisible({querySelectorAll:()=>[imageLink]},base).items[0].image,'https://images.example.com/item.jpg');
console.log('10 navigation, ranking and image assertions passed');
const ebayLoc=new URL('https://www.ebay.com/sch/i.html?_nkw=air+fryer');
function ebayFixture(price,shipping){const a=link('https://www.ebay.com/itm/123456','Air fryer',`${price}\n${shipping}`);a.closest=()=>({innerText:`${price}\n${shipping}`,querySelector:s=>s==='.s-item__price'?{textContent:price}:s==='.s-item__shipping'?{textContent:shipping}:null});return collectVisible({querySelectorAll:()=>[a]},ebayLoc).items[0];}
const paid=ebayFixture('$39.99','+$12.50 shipping');assert.equal(paid.price,39.99);assert.equal(paid.shipping,12.5);assert.equal(m.deliveredTotal(paid),52.49);
const free=ebayFixture('$45.00','Free shipping');assert.equal(free.shipping,0);assert.equal(m.deliveredTotal(free),45);
const unknown=ebayFixture('$25.00','Shipping calculated at checkout');assert.equal(unknown.shipping,null);assert.equal(m.deliveredTotal(unknown),null);
assert.equal(ebayFixture('$20.00','Local pickup').shippingStatus,'pickup');assert.equal(ebayFixture('$20.00 to $40.00','Free shipping').price,null);assert.equal(m.deliveredTotal({price:15}),null);
assert.equal(ebayFixture('$20.00','+$5.00 to $10.00 shipping').shipping,null);assert.equal(ebayFixture('$20.00','').shipping,null);
console.log('12 eBay shipping assertions passed');
const ranked=m.rankMatches(matches,'Chefman air fryer',{brand:'Chefman',kind:'air fryer',model:'TEST-123'});
assert.equal(ranked.length,3);assert.equal(ranked[0].title,matches[3].title);assert.equal(ranked[0].confidence,'Model match');assert.equal(ranked[1].confidence,'Likely match');assert.equal(ranked[2].confidence,'Possible alternative');assert.equal(m.rankMatches(Array.from({length:8},(_,i)=>({title:'Chefman air fryer '+i,price:i})), 'air fryer',{kind:'air fryer'}).length,5);
assert.equal(m.acquisition({site:'eBay',price:40,shipping:10},{tax:8}),54);assert.equal(m.acquisition({site:'eBay',price:40,shipping:null},{tax:8}),null);assert.equal(m.acquisition({site:'KSL',price:40},{miles:10,rate:.5,tax:0}),50);assert.equal(m.acquisition({site:'KSL',price:40},{miles:null,rate:.5,tax:0}),null);assert.equal(m.acquisition({site:'KSL',price:40},{miles:0,rate:.5,tax:0}),40);assert.equal(m.acquisition({site:'eBay',price:40,shippingStatus:'pickup'},{miles:5,rate:.5,tax:0}),45);assert.deepEqual(m.savings(100,75),{amount:25,percent:25});assert.deepEqual(m.savings(100,125),{amount:-25,percent:-25});assert.equal(m.savings(0,25),null);assert.equal(m.price(0),0);console.log('16 additional matching and cost assertions passed');
const geo=require('./geo.js'),{collectStructured,combineListings}=require('./collect.js');
assert.equal(geo.estimate({reportedMiles:4.5},'84003').miles,4.5);
assert.ok(geo.estimate({location:'Lehi, UT'},'84003').miles>0);
assert.equal(geo.estimate({location:'American Fork, UT'},'84003'),null);
assert.equal(geo.estimate({location:'Lehi, UT'},'99999'),null);
assert.equal(geo.estimate({location:'Lehi, TX'},'84003'),null);
assert.deepEqual(m.relaxationPlan('Sony TEST Black',{brand:'Sony',model:'TEST',kind:'headphones',variations:{color:'Black'}}),['Sony TEST Black','Sony headphones Black','headphones Black','Sony headphones','headphones']);
assert.equal(m.median([10,30,20,40]),25);assert.equal(m.median([]),null);
assert.equal(m.fresh({cacheSignature:'x',completedAt:1000},'x',2000),true);assert.equal(m.fresh({cacheSignature:'x',completedAt:1000},'y',2000),false);assert.equal(m.fresh({cacheSignature:'x',completedAt:1000},'x',901001),false);
assert.equal(m.hashSimilarity('1010','1000'),.75);assert.equal(m.hashSimilarity(null,'1000'),null);
assert.deepEqual(m.specEvidence('Laptop 16GB RAM',{variations:{configuration:'16 GB'}}),{matches:1,conflicts:0});assert.deepEqual(m.specEvidence('Laptop 8GB RAM',{variations:{configuration:'16 GB'}}),{matches:0,conflicts:1});
const fb=new URL('https://www.facebook.com/marketplace/saltlakecity/search/?query=headphones');
const fbJson={data:{listing:{id:'123456',marketplace_listing_title:'Sony headphones',listing_price:{formatted_amount:'$45.00',currency:'USD'},location:{reverse_geocode:{city:'Lehi',state:'UT'}},primary_listing_photo:{image:{uri:'https://images.example.com/photo.jpg'}}}}};
const fbRows=collectStructured({querySelectorAll:()=>[{textContent:JSON.stringify(fbJson)}]},fb);
assert.equal(fbRows[0].price,45);assert.equal(fbRows[0].location,'Lehi, UT');assert.equal(fbRows[0].url,'https://www.facebook.com/marketplace/item/123456/');
assert.equal(combineListings([{...fbRows[0],price:null,url:fbRows[0].url.slice(0,-1)}],fbRows)[0].price,45);
const fbLink=link('https://www.facebook.com/marketplace/item/123456/','Sony headphones','$45\nSony headphones\nLehi, UT\n5 miles away');const fbCard={innerText:'$45\nSony headphones\nLehi, UT\n5 miles away',querySelector:()=>null};fbLink.closest=()=>fbCard;const fbDom=collectVisible({querySelectorAll:()=>[fbLink]},fb);assert.equal(fbDom.items[0].price,45);assert.equal(fbDom.items[0].reportedMiles,5);assert.equal(fbDom.items[0].location,'Lehi, UT');
assert.equal(collectVisible({querySelectorAll:()=>[]},new URL('https://www.craigslist.org/search/city/american-fork-ut')).site,'Craigslist');
assert.equal(m.rankMatches([{title:'Sony headphones',url:'a'},{title:'Sony headphones',url:'b'}],'Sony headphones',{kind:'headphones'},{a:'irrelevant'})[0].url,'b');
console.log('24 new tab-free comparison, extraction, distance, cache, history and ranking assertions passed');
