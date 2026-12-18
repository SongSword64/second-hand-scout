"""Mocked extension APIs and network responses in Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),headless=True,args=['--no-sandbox']); page=b.new_page(); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 mock_environment = '''()=>{if(!navigator.locks)Object.defineProperty(navigator,'locks',{value:{request:(_name,callback)=>callback()}});window.__requests=[];window.__extractCalls=0;window.__tabs=0;window.__permissionRequests=[];const product={asin:'B0CNY1YVDD',host:'www.amazon.com',title:'Sony headphones',brand:'Sony',kind:'headphones',model:'',price:'$100.00',variations:{},attributes:{},url:'https://www.amazon.com/dp/B0CNY1YVDD'};const store={zip:'84003',radius:'25',city:'saltlakecity'};const event={addListener(){}};window.chrome={storage:{local:{get:async()=>store,set:async v=>Object.assign(store,v)}},tabs:{query:async()=>[{id:1,url:window.__activeUrl??product.url}],create:async()=>{window.__tabs++;},onActivated:event,onUpdated:event},scripting:{executeScript:async()=>{window.__extractCalls++;return [{result:product}]}},permissions:{request:async options=>{window.__permissionRequests.push(options.origins);return true},contains:async()=>true}};window.fetch=async (url,options)=>{if(options?.credentials!=='omit'||options?.referrerPolicy!=='no-referrer'||options?.redirect!=='manual')throw new Error('Unexpected marketplace request privacy options');window.__requests.push(url);let html='';const u=new URL(url);if(u.hostname.includes('ksl'))html='<article><a href="/listing/123"><h2>Sony headphones</h2><span>$40</span><span class="listing-location">Lehi, UT</span></a></article>';else if(u.hostname.includes('facebook'))html='<script type="application/json">'+JSON.stringify({id:'1234',marketplace_listing_title:'Sony headphones',listing_price:{formatted_amount:'$50'},location:{reverse_geocode:{city:'Lehi',state:'UT'}}})+'</script>';else if(u.hostname.includes('craigslist'))html='<li class="cl-search-result"><a href="https://www.craigslist.org/123.html"><h2>Sony headphones</h2></a><span class="priceinfo">$125</span><span class="result-location">Orem, UT</span></li>';else if(u.searchParams.has('LH_Sold'))html='<li class="s-item"><a href="/itm/123456"><h2>Sony headphones</h2></a><span class="s-item__price">$45</span><span>Sold Dec 2</span></li>';else html='<li class="s-item"><a href="/itm/123456"><h2>Sony headphones</h2></a><span class="s-item__price">$40</span><span class="s-item__shipping">+$10 shipping</span></li>';return {ok:true,url,body:new Response(html).body};};}'''
 page.evaluate(mock_environment)
 import re; html=Path('popup.html').read_text();html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+Path(m[1]).read_text(encoding='utf-8').replace('const releaseMarkets = [];', "const releaseMarkets = ['KSL','Facebook','Craigslist','eBay'];").replace('</script','<\\/script')+'</script>',html);page.set_content(html);page.wait_for_function("document.getElementById('query').value==='Sony headphones'");page.click('#collect');page.wait_for_function("document.getElementById('collectStatus').textContent.includes('No search tabs opened')");assert page.locator('.candidate').count()==4,page.locator('#candidates').inner_text();assert page.locator('.saving-badge.positive').count()>=2;assert page.locator('.saving-badge.negative').count()==1;assert 'Delivered total: $50.00' in page.locator('#candidates').inner_text();assert 'median $45.00' in page.locator('#historyResult').inner_text();assert page.evaluate('window.__tabs')==0;assert page.evaluate('window.__requests.length')==5;page.click('#collect');page.wait_for_function("document.getElementById('collectStatus').textContent.includes('cached')");assert page.evaluate('window.__requests.length')==5;assert not errors,errors;print('Browser fixture: 4 source cards, positive/negative badges, shipping, sold median, zero tab creation, cache reuse; passed')
 page.locator('#marketplaces').get_by_label('eBay', exact=True).uncheck()
 assert page.locator('#sites').get_by_text('eBay', exact=True).count()==0
 assert page.locator('#historyResult').inner_text()==''
 assert page.locator('#candidates').get_by_role('heading', name='eBay').count()==0
 page.locator('#forceCollect').click()
 page.wait_for_function("document.getElementById('collectStatus').textContent.includes('No search tabs opened')")
 assert page.evaluate("window.__requests.slice(5).every(url=>!url.includes('ebay'))")
 for name in ('KSL','Facebook','Craigslist'):
     page.locator('#marketplaces').get_by_label(name, exact=True).uncheck()
 assert page.locator('#collect').is_disabled()
 assert page.locator('#collectCurrent').is_disabled()
 assert page.locator('#all').is_disabled()
 assert page.locator('#candidates').inner_text()==''
 assert page.evaluate("window.__requests.length")==8
 page.locator('#marketplaces').get_by_label('eBay', exact=True).check()
 page.evaluate('''() => {
     window.fetch = (url, options) => new Promise(resolve => {
         window.__requests.push(url);
         const release = () => resolve({
             ok: true,
             url,
             body: new Response('<li class="s-item"><a href="/itm/123456"><h2>Sony headphones</h2></a><span class="s-item__price">$40</span></li>').body,
         });
         options.signal.addEventListener('abort', () => {
             window.__aborted = (window.__aborted || 0) + 1;
             release();
         }, {once: true});
     });
 }''')
 page.locator('#forceCollect').click()
 page.wait_for_function('window.__requests.length === 10')
 page.locator('#marketplaces').get_by_label('eBay', exact=True).uncheck()
 page.wait_for_function('window.__aborted === 2 && !busy')
 assert page.locator('#candidates').inner_text()==''
 assert page.locator('#historyResult').inner_text()==''
 assert page.evaluate('window.__requests.length')==10
 assert not errors,errors
 partial_html = html.replace("const releaseMarkets = ['KSL','Facebook','Craigslist','eBay'];", "const releaseMarkets = ['KSL'];")
 page.evaluate("chrome.storage.local.set({selectedMarkets:['KSL','eBay']})")
 previous_storage = page.evaluate("chrome.storage.local.get()")
 page = b.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate(mock_environment)
 page.evaluate("(prefs) => chrome.storage.local.set(prefs)", previous_storage)
 page.set_content(partial_html)
 page.wait_for_function("!document.getElementById('collect').disabled")
 assert page.locator('#sites').get_by_role('link', name='eBay', exact=True).count()==1
 page.click('#collect')
 page.wait_for_function("document.getElementById('collectStatus').textContent.includes('No search tabs opened')")
 assert page.evaluate("window.__requests.length===1 && new URL(window.__requests.at(-1)).hostname==='classifieds.ksl.com'")
 assert page.locator('#historyResult').inner_text()==''
 assert page.locator('#candidates').get_by_role('heading', name='eBay').count()==0
 assert page.evaluate('window.__permissionRequests')==[['https://classifieds.ksl.com/*']]
 assert page.evaluate('window.__tabs')==0
 page.evaluate("""() => {
     const row = candidatesByKey[key].items[0];
     candidatesByKey[key].items = [
         {...row, url:'https://classifieds.ksl.com/listing/123?tracking=example#test',
             image:'https://images.example.test/fixture.png', imageSimilarity:1},
         {...row, url:'https://classifieds.ksl.com.example.com/listing/123'},
         {...row, url:'https://example.com@classifieds.ksl.com/listing/123'},
         {...row, url:'https://classifieds.ksl.com/search'},
         {...row, url:'javascript:void(0)'},
     ];
     settings.expandAll = true;
     renderCandidates();
 }""")
 listing_links = page.locator('#candidates').get_by_role('link', name='Show listing')
 assert listing_links.count()==1
 assert listing_links.get_attribute('href')=='https://classifieds.ksl.com/listing/123'
 assert page.locator('#candidates img').count()==0
 assert page.get_by_text('Thumbnail similarity:', exact=False).count()==0
 assert page.locator('#imageMatch').is_hidden()
 page.evaluate("""async () => {
     const signal = new AbortController().signal;
     const search = searches.find(entry => entry.name === 'KSL Classifieds');
     const calls = [];
     let bodyReads = 0;
     window.fetch = async (url, options) => {
         calls.push({url, redirect:options.redirect});
         return {type:'opaqueredirect', status:0, get body(){bodyReads++;return null;}};
     };
     window.__destinationErrors = [];
     for (const entry of [
         {...search, url:'https://classifieds.ksl.com.example.com/search/keyword/fixture'},
         {...search, url:'https://classifieds.ksl.com/account'},
         searches.find(entry => entry.name === 'eBay'),
         search,
     ]) {
         try { await fetchListings(entry, signal); }
         catch (error) { window.__destinationErrors.push(error.message); }
     }
     window.__destinationCalls = calls;
     window.__bodyReads = bodyReads;
 }""")
 assert page.evaluate('window.__destinationErrors.map(message=>message.split(".")[0])')==[
     'Search destination is unavailable', 'Search destination is unavailable',
     'Search destination is unavailable', 'Site redirected the search',
 ]
 assert page.evaluate('window.__destinationCalls.map(call=>call.redirect)')==['manual']
 assert page.evaluate('window.__bodyReads')==0
 body_result = page.evaluate("""async () => {
     const signal = new AbortController().signal;
     const search = searches.find(entry => entry.name === 'KSL Classifieds');
     let cancelled = false;
     let parsed = 0;
     const createElement = document.createElement.bind(document);
     document.createElement = (...args) => {
         if(args[0] === 'template')parsed++;
         return createElement(...args);
     };
     const failures = [];
     try {
         const stream = new ReadableStream({
             start(controller) {
                 controller.enqueue(new Uint8Array(maxListingBytes));
                 controller.enqueue(new TextEncoder().encode('é'));
             },
             cancel() {cancelled = true;},
         });
         window.fetch = async () => new Response(stream, {headers:{'Content-Type':'text/html'}});
         try {await fetchListings(search,signal);}
         catch(error) {failures.push(error.message);}
         for(const status of [401,403,429]) {
             window.fetch = async () => new Response(null,{status});
             try {await fetchListings(search,signal);}
             catch(error) {failures.push(error.message);}
         }
         return {cancelled,parsed,failures};
     } finally {
         document.createElement = createElement;
     }
 }""")
 assert body_result == {
     'cancelled':True, 'parsed':0,
     'failures':['Response too large','Login required','Access refused','Rate limited'],
 }
 image_result = page.evaluate("""async () => {
     const signal = new AbortController().signal;
     const image = 'https://images.example.test/fixture.png';
     const requests = [];
     const canvas = document.createElement('canvas');
     const fixture = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
     window.fetch = async (url, options) => {
         requests.push([url, options.credentials, options.referrerPolicy, options.redirect]);
         return url.endsWith('/large.png')
             ? new Response(new Uint8Array(maxImageBytes+1), {headers:{'Content-Type':'image/png'}})
             : new Response(fixture);
     };
     const unapproved = await imageHash(image, 'KSL', signal);
     imageOrigins.KSL = new URL(image).origin;
     const wrongSource = await imageHash(image, 'eBay', signal);
     const wrongOrigin = await imageHash('https://images.example.test.attacker.test/fixture.png', 'KSL', signal);
     const large = await imageHash(new URL('/large.png',image).href, 'KSL', signal);
     const good = await imageHash(image, 'KSL', signal);
     return {unapproved, wrongSource, wrongOrigin, large, good, requests};
 }""")
 assert image_result == {
     'unapproved':None, 'wrongSource':None, 'wrongOrigin':None, 'large':None, 'good':'0'*64,
     'requests':[
         ['https://images.example.test/large.png','omit','no-referrer','error'],
         ['https://images.example.test/fixture.png','omit','no-referrer','error'],
     ],
 }
 assert not errors,errors
 page = b.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate(mock_environment)
 page.evaluate("window.__activeUrl='https://example.com/dp/B0CNY1YVDD'")
 page.set_content(html)
 page.wait_for_function("document.getElementById('status').textContent.includes('Enter a product manually')")
 assert page.evaluate('window.__extractCalls')==0
 for stage in ('initial', 'refresh'):
     for change in ('tab', 'asin', 'returned-asin', 'returned-url'):
         race = b.new_page()
         race.on('pageerror',lambda e:errors.append(str(e)))
         race.evaluate(mock_environment)
         race.evaluate("""stage => {
             const execute = chrome.scripting.executeScript;
             const productTab = {id:1,url:'https://www.amazon.com/dp/B0CNY1YVDD'};
             let active = stage === 'initial' ? productTab : {id:1,url:'https://example.com/'};
             chrome.tabs.query = async () => [active];
             chrome.permissions.contains = async () => false;
             chrome.scripting.executeScript = async options => {
                 const [response] = await execute(options);
                 return new Promise(resolve => {
                     window.releaseExtraction = change => {
                         if(change === 'tab')active = {...active,id:2};
                         if(change === 'asin')active = {...active,url:'https://www.amazon.com/dp/B0GZ3FK1SW'};
                         if(change === 'returned-asin')response.result.asin = 'B0GZ3FK1SW';
                         if(change === 'returned-url')response.result.url = 'https://example.com/dp/B0CNY1YVDD';
                         resolve([response]);
                     };
                 });
             };
             window.prepareRefresh = () => {active = productTab;};
         }""", stage)
         race.set_content(html)
         if stage == 'refresh':
             race.wait_for_function("document.getElementById('status').textContent.includes('Enter a product manually')")
             race.evaluate("""async () => {
                 window.prepareRefresh();
                 await refreshActive();
                 void document.getElementById('detect').onclick().then(() => {window.refreshFinished=true;});
             }""")
         race.wait_for_function("typeof window.releaseExtraction === 'function'")
         race.evaluate("change => window.releaseExtraction(change)", change)
         if stage == 'refresh':
             race.wait_for_function("window.refreshFinished")
         else:
             race.wait_for_function("document.getElementById('status').textContent.includes('Enter a product manually')")
         assert race.locator('#query').input_value()=='', (stage,change)
         assert race.evaluate("async () => Object.keys((await chrome.storage.local.get()).drafts||{}).every(key=>key==='manual')"), (stage,change)
         race.close()
 permissions = b.new_page()
 permissions.on('pageerror',lambda e:errors.append(str(e)))
 permissions.evaluate(mock_environment)
 permissions.evaluate("""() => {
     const get = chrome.storage.local.get;
     chrome.storage.local.get = async (...args) => structuredClone(await get(...args));
     window.__permissionChecks = [];
     chrome.permissions.contains = async ({origins}) => {
         window.__permissionChecks.push(origins);
         return false;
     };
     chrome.permissions.request = async ({origins}) => {
         window.__permissionRequests.push(origins);
         return false;
     };
     return chrome.storage.local.set({settings:{autoCompare:true}});
 }""")
 permissions.set_content(partial_html)
 permissions.wait_for_function("document.getElementById('collectStatus').textContent.includes('Automatic comparison skipped')")
 assert permissions.evaluate('window.__permissionChecks')==[['https://classifieds.ksl.com/*']]
 assert permissions.evaluate('window.__permissionRequests')==[]
 assert permissions.evaluate('window.__requests')==[]
 permissions.locator('#collect').click()
 permissions.wait_for_function("document.getElementById('collectStatus').textContent.includes('Marketplace access was not granted')")
 assert permissions.evaluate('window.__permissionRequests')==[['https://classifieds.ksl.com/*']]
 assert permissions.evaluate('window.__requests')==[]
 assert permissions.evaluate('window.__tabs')==0
 assert permissions.locator('#sites').get_by_role('link', name='KSL Classifieds').is_visible()
 assert permissions.locator('#candidates .candidate').count()==0
 for interactive in (False, True):
     pending = b.new_page()
     pending.on('pageerror',lambda e:errors.append(str(e)))
     pending.evaluate(mock_environment)
     pending.evaluate("""interactive => {
         const get = chrome.storage.local.get;
         chrome.storage.local.get = async (...args) => structuredClone(await get(...args));
         window.__decisions = [];
         for(const method of ['contains','request']){
             chrome.permissions[method] = ({origins}) => new Promise(resolve => {
                 window.__decisions.push({method,origins});
                 window.resolvePermission = resolve;
             });
         }
         return chrome.storage.local.set({
             selectedMarkets:['KSL','eBay'], settings:{autoCompare:!interactive},
         });
     }""", interactive)
     pending.set_content(html)
     if interactive:
         pending.locator('#collect').click()
     pending.wait_for_function("typeof window.resolvePermission === 'function'")
     assert pending.locator('#forceCollect').is_disabled()
     assert pending.evaluate('window.__decisions')==[{
         'method':'request' if interactive else 'contains',
         'origins':['https://classifieds.ksl.com/*','https://www.ebay.com/*'],
     }]
     pending.evaluate("document.getElementById('collectStatus').textContent = 'Previous comparison status'")
     pending.locator('#marketplaces').get_by_label('eBay', exact=True).uncheck()
     assert pending.locator('#collectStatus').inner_text()==''
     assert pending.evaluate('collection.signal.aborted')
     pending.evaluate('window.resolvePermission(false)')
     pending.wait_for_function("!busy && collection===null && !document.getElementById('forceCollect').disabled")
     assert pending.locator('#collectStatus').inner_text()==''
     assert pending.locator('#sites').get_by_role('link',name='KSL Classifieds').is_visible()
     assert pending.locator('#sites').get_by_role('link',name='eBay',exact=True).count()==0
     assert pending.evaluate('window.__requests')==[]
     assert pending.evaluate('window.__tabs')==0
     pending.close()
 # Hold async operations open deliberately: user intent must win over stale work.
 startup = b.new_page()
 startup.on('pageerror',lambda e:errors.append(str(e)))
 startup.evaluate(mock_environment)
 startup.evaluate("""() => {
     const original = chrome.scripting.executeScript;
     chrome.scripting.executeScript = async options => {
         const result = await original(options);
         return new Promise(resolve => {window.finishStartup = () => resolve(result);});
     };
 }""")
 startup.set_content(html)
 startup.wait_for_function("typeof window.finishStartup === 'function'")
 startup.locator('#referencePrice').fill('125')
 startup.locator('#query').fill('Manual startup query')
 startup.locator('#price').fill('45')
 startup.locator('#extra').fill('5')
 startup.locator('#source').fill('Fixture source')
 startup.wait_for_function("ready && key === 'manual'")
 startup.evaluate("window.finishStartup()")
 startup.wait_for_function("""async () => {
     const saved = await chrome.storage.local.get();
     const draft = saved.drafts?.manual;
     return saved.manualMode && draft?.query === 'Manual startup query'
         && draft.referencePrice === '125' && draft.price === '45'
         && draft.extra === '5' && draft.source === 'Fixture source';
 }""")
 assert startup.locator('#referencePrice').input_value() == '125'
 assert startup.evaluate("key === 'manual' && current === null && window.__permissionRequests.length === 0")
 startup.close()

 switch = b.new_page()
 switch.on('pageerror',lambda e:errors.append(str(e)))
 switch.evaluate(mock_environment)
 switch.set_content(html)
 switch.wait_for_function("ready && key === 'B0CNY1YVDD'")
 switch.locator('#query').fill('Keep Amazon query')
 switch.wait_for_function("async () => (await chrome.storage.local.get()).drafts?.B0CNY1YVDD?.query === 'Keep Amazon query'")
 switch.evaluate("""() => {
     const original = chrome.storage.local.set;
     chrome.storage.local.set = async values => {
         chrome.storage.local.set = original;
         await new Promise(resolve => {window.finishSave = resolve;});
         return original(values);
     };
 }""")
 switch.locator('#manualSearch').click()
 switch.wait_for_function("typeof window.finishSave === 'function'")
 assert switch.evaluate("key === 'manual' && current === null")
 switch.locator('#query').fill('Keep manual query')
 switch.locator('#referencePrice').fill('175')
 switch.evaluate("window.finishSave()")
 switch.wait_for_function("""async () => {
     const saved = await chrome.storage.local.get();
     return saved.lastKey === 'manual' && saved.manualMode
       && saved.drafts?.manual?.query === 'Keep manual query'
       && saved.drafts.manual.referencePrice === '175'
       && saved.drafts?.B0CNY1YVDD?.query === 'Keep Amazon query';
 }""")
 assert switch.locator('#query').input_value() == 'Keep manual query'
 switch.close()

 for granted in (True, False):
     stale = b.new_page()
     stale.on('pageerror',lambda e:errors.append(str(e)))
     stale.evaluate(mock_environment)
     stale.set_content(html)
     stale.wait_for_function("ready && key === 'B0CNY1YVDD' && activeSnapshot !== null")
     stale.evaluate("""() => {
         chrome.permissions.request = () => new Promise(resolve => {window.finishAccess = resolve;});
         window.beforeImport = window.__extractCalls;
         void document.getElementById('detect').onclick().then(() => {window.importFinished = true;});
     }""")
     stale.wait_for_function("typeof window.finishAccess === 'function'")
     stale.locator('#manualSearch').click()
     stale.locator('#query').fill('Manual wins')
     stale.evaluate("granted => window.finishAccess(granted)", granted)
     stale.wait_for_function("window.importFinished")
     assert stale.evaluate("key === 'manual' && manualMode && current === null && window.__extractCalls === window.beforeImport")
     assert stale.locator('#query').input_value() == 'Manual wins'
     assert 'Amazon access is optional' in stale.locator('#status').inner_text()
     stale.close()
 # Navigation during explicit import must not commit a product from a stale tab.
 for stage in ('permission', 'save'):
     for change in ('asin', 'tab'):
         import_race = b.new_page()
         import_race.on('pageerror',lambda e:errors.append(str(e)))
         import_race.evaluate(mock_environment)
         import_race.set_content(html)
         import_race.wait_for_function("ready && key === 'B0CNY1YVDD' && activeSnapshot !== null")
         import_race.evaluate("""async () => {
             await document.getElementById('manualSearch').onclick();
             const query = document.getElementById('query');
             query.value = 'Preserve manual draft';
             query.dispatchEvent(new Event('input'));
             await persist();
         }""")
         import_race.evaluate("""stage => {
             const original = chrome.storage.local.set;
             if(stage === 'save'){
                 chrome.storage.local.set = async values => {
                     chrome.storage.local.set = original;
                     await new Promise(resolve => {window.finishImportWait = resolve;});
                     return original(values);
                 };
             }else{
                 chrome.permissions.request = () => new Promise(resolve => {
                     window.finishImportWait = () => resolve(true);
                 });
             }
             void document.getElementById('detect').onclick().then(() => {window.importFinished = true;});
         }""", stage)
         import_race.wait_for_function("typeof window.finishImportWait === 'function'")
         import_race.evaluate("""async change => {
             chrome.tabs.query = async () => [{
                 id:change === 'tab' ? 2 : 1,
                 url:'https://www.amazon.com/dp/'+(change === 'asin' ? 'B0GZ3FK1SW' : 'B0CNY1YVDD'),
             }];
             await refreshActive();
             window.finishImportWait();
         }""", change)
         import_race.wait_for_function("window.importFinished")
         assert import_race.evaluate("key === 'manual' && manualMode && current === null"), (stage,change)
         assert import_race.locator('#query').input_value() == 'Preserve manual draft'
         assert import_race.evaluate("""async () => {
             const saved = await chrome.storage.local.get();
             return saved.lastKey === 'manual' && saved.manualMode &&
                 saved.drafts?.manual?.query === 'Preserve manual draft';
         }"""), (stage,change)
         import_race.close()
 # An older final query response cannot override navigation already observed in manual mode.
 for change in ('asin', 'tab'):
     delayed = b.new_page()
     delayed.on('pageerror',lambda e:errors.append(str(e)))
     delayed.evaluate(mock_environment)
     delayed.set_content(html)
     delayed.wait_for_function("ready && key === 'B0CNY1YVDD' && activeSnapshot !== null")
     delayed.evaluate("""async () => {
         await document.getElementById('manualSearch').onclick();
         const query = document.getElementById('query');
         query.value = 'Keep manual after stale query';
         query.dispatchEvent(new Event('input'));
         await persist();
         const original = chrome.tabs.query;
         let calls = 0;
         chrome.tabs.query = async options => {
             const snapshot = await original(options);
             if(++calls === 3){
                 chrome.tabs.query = original;
                 return new Promise(resolve => {
                     window.finishOldQuery = () => resolve(snapshot);
                 });
             }
             return snapshot;
         };
         void document.getElementById('detect').onclick().then(() => {window.importFinished = true;});
     }""")
     delayed.wait_for_function("typeof window.finishOldQuery === 'function'")
     delayed.evaluate("""async change => {
         chrome.tabs.query = async () => [{
             id:change === 'tab' ? 2 : 1,
             url:'https://www.amazon.com/dp/'+(change === 'asin' ? 'B0GZ3FK1SW' : 'B0CNY1YVDD'),
         }];
         await refreshActive();
         window.finishOldQuery();
     }""", change)
     delayed.wait_for_function("window.importFinished")
     assert delayed.evaluate("key === 'manual' && manualMode && current === null"), change
     assert delayed.locator('#query').input_value() == 'Keep manual after stale query'
     assert delayed.evaluate("""async () => {
         const saved = await chrome.storage.local.get();
         return saved.lastKey === 'manual' && saved.manualMode &&
             saved.drafts?.manual?.query === 'Keep manual after stale query';
     }"""), change
     delayed.close()
 # Startup extraction must not commit an older product after navigation was observed.
 for change in ('asin', 'tab'):
     boot = b.new_page()
     boot.on('pageerror',lambda e:errors.append(str(e)))
     boot.evaluate(mock_environment)
     boot.evaluate("""() => {
         const query = chrome.tabs.query;
         const extract = chrome.scripting.executeScript;
         chrome.scripting.executeScript = async options => {
             const result = await extract(options);
             chrome.tabs.query = async args => {
                 const snapshot = await query(args);
                 chrome.tabs.query = query;
                 return new Promise(resolve => {
                     window.finishStartupQuery = () => resolve(snapshot);
                 });
             };
             return result;
         };
         return chrome.storage.local.set({settings:{autoCompare:true}});
     }""")
     boot.set_content(html)
     boot.wait_for_function("typeof window.finishStartupQuery === 'function' && activeSnapshotInitialized")
     boot.evaluate("""async change => {
         chrome.tabs.query = async () => [{
             id:change === 'tab' ? 2 : 1,
             url:'https://www.amazon.com/dp/'+(change === 'asin' ? 'B0GZ3FK1SW' : 'B0CNY1YVDD'),
         }];
         // Prevent subsequent automatic reads from disguising the startup result.
         chrome.permissions.contains = async () => false;
         await refreshActive();
         window.finishStartupQuery();
     }""", change)
     boot.wait_for_function("""async () => {
         const saved = await chrome.storage.local.get();
         return ready && saved.lastKey === 'manual';
     }""")
     assert boot.evaluate("key === 'manual' && current === null && !sourceIsActive"), change
     assert boot.evaluate("""async () => {
         const saved = await chrome.storage.local.get();
         return !saved.drafts?.B0CNY1YVDD && window.__requests.length === 0;
     }"""), change
     boot.close()
 # Restoring a now-unavailable preset must preserve the saved query as Custom.
 for restore in ('startup', 'explicit'):
     fallback = b.new_page()
     fallback.on('pageerror',lambda e:errors.append(str(e)))
     fallback.evaluate(mock_environment)
     fallback.evaluate("""restore => {
         const extract = chrome.scripting.executeScript;
         chrome.scripting.executeScript = async options => {
             const [row] = await extract(options);
             return [{result:{...row.result, model:'', variations:{color:'Blue'}}}];
         };
         return chrome.storage.local.set({
             lastKey:'B0CNY1YVDD',
             manualMode:restore === 'explicit',
             drafts:{B0CNY1YVDD:{
                 strategy:'exact', query:'Sony legacy model', excluded:[],
                 product:{asin:'B0CNY1YVDD', brand:'Sony', kind:'headphones', model:'legacy model'}
             }}
         });
     }""", restore)
     fallback.set_content(html)
     if restore == 'explicit':
         fallback.wait_for_function("ready && manualMode && activeSnapshot !== null")
         fallback.evaluate("() => document.getElementById('detect').onclick()")
     fallback.wait_for_function("ready && key === 'B0CNY1YVDD'")
     assert fallback.locator('#exact').is_disabled()
     assert fallback.locator('#manual').is_checked()
     assert fallback.locator('#query').input_value() == 'Sony legacy model', restore
     fallback.locator('#variationControls').get_by_role('checkbox', name='Include color: Blue').uncheck()
     assert fallback.locator('#query').input_value() == 'Sony legacy model', restore
     fallback.wait_for_function("""async () => {
         const draft = (await chrome.storage.local.get()).drafts?.B0CNY1YVDD;
         return draft?.strategy === 'manual' && draft.query === 'Sony legacy model'
             && draft.excluded.includes('color');
     }""")
     fallback.locator('#broad').check()
     assert fallback.locator('#query').input_value() == 'Sony headphones'
     assert fallback.locator('#broad').is_checked()
     fallback.close()
 navigation = b.new_page()
 navigation.on('pageerror',lambda e:errors.append(str(e)))
 navigation.evaluate(mock_environment)
 navigation.evaluate("""() => {
     const extractFixture = chrome.scripting.executeScript;
     chrome.tabs.onUpdated = {addListener(callback){window.__tabUpdated = callback;}};
     chrome.scripting.executeScript = async options => {
         const [original] = await extractFixture(options);
         const url = window.__activeUrl || original.result.url;
         const asin = url.split('/').pop();
         const first = asin === 'B0CNY1YVDD';
         return [{result:{...original.result, asin, url,
             title:first?'Sony headphones':'Sony speakers',
             kind:first?'headphones':'speakers',
             variations:{color:first?'Blue':'Red'},
         }}];
     };
     window.navigateProduct = asin => {
         window.__activeUrl = 'https://www.amazon.com/dp/'+asin;
         window.__tabUpdated(1,{url:window.__activeUrl});
     };
 }""")
 navigation.set_content(html)
 first_variant = navigation.locator('#variationControls').get_by_role('checkbox',name='Include color: Blue')
 assert navigation.locator('#searchMode input:checked').count()==1
 assert navigation.locator('#broad').is_checked()
 navigation.locator('#comparable').check()
 assert navigation.locator('#comparable').is_checked()
 first_variant.uncheck()
 navigation.locator('#query').fill('First product draft')
 assert navigation.locator('#manual').is_checked()
 assert navigation.locator('#searchMode input:checked').count()==1
 navigation.evaluate("window.navigateProduct('B0GZ3FK1SW')")
 navigation.wait_for_function("document.getElementById('identity').textContent.includes('B0GZ3FK1SW')")
 assert navigation.locator('#variationControls').get_by_role('checkbox',name='Include color: Red').is_checked()
 navigation.locator('#query').fill('Second product draft')
 navigation.evaluate("window.navigateProduct('B0CNY1YVDD')")
 navigation.wait_for_function("document.getElementById('query').value === 'First product draft'")
 assert not first_variant.is_checked()
 assert navigation.evaluate("async () => (await chrome.storage.local.get()).drafts.B0GZ3FK1SW.query")=='Second product draft'
 assert navigation.evaluate('window.__requests.length===0 && window.__tabs===0')
 navigation.close()
 assert not errors,errors
 b.close()
