'use strict';
(() => {
  const bundle = window.MINI_ARCHIVE;
  if (!bundle) return;
  const $ = id => document.getElementById(id);
  const number = n => n.toLocaleString('zh-CN');
  const make = (tag, text, style) => {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (style) node.className = style;
    return node;
  };
  const unpack = (rows, keys) => rows.map(row => Object.fromEntries(keys.map((key, i) => [key, row[i]])));
  const data = {
    models: unpack(bundle.models, bundle.modelKeys), media: unpack(bundle.media, bundle.mediaKeys),
    families: bundle.families, documents: bundle.documents,
    registrations: unpack(window.MINI_REGISTRATION.rows,window.MINI_REGISTRATION.keys)
  };
  const models = new Map(data.models.map(r => [r.id, r]));
  const photos = new Map(data.media.map(r => [r.id, r]));
  const names = {families:'车系导航', models:'车型记录', media:'图片库', documents:'原始文档', registrations:'登记数据'};
  const docGroups = {'classic':'FIA 历史认证与经典车资料',modern:'MINI 原厂技术资料与历史年表',
    manuals:'MINI USA 用户手册',china:'MINI 中国',specialist:'特别项目与独立改装',
    'regional-releases':'各市场 BMW 集团发布','japan-editions':'日本市场宣传册','local-variants':'Innocenti 意大利车主手册','cup-racing':'杯赛技术文档'};
  const groupOf = (type, r) => type === 'families' ? r.section : type === 'documents' ? (docGroups[r.collection] || r.collection) : r.collection;
  const docByUrl = new Map();
  const textByPage = new Map((bundle.texts || []).flatMap(r=>[r.source_url,r.document_url].filter(Boolean).map(u=>[u.split('#')[0],r])));
  const textByPath = new Map((bundle.texts || []).map(r=>[r.snapshot_path,r]));
  data.documents.forEach(r => [r.source_url, r.document_url].forEach(url => {
    if (url) docByUrl.set(url, [...(docByUrl.get(url) || []), r]);
  }));
  const normalized = value => String(value || '').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[-_]/g,' ');
  const aliases = [
    ['mini','迷你','ミニ'], ['cooper','库珀','クーパー'],
    ['clubman','俱乐部人','クラブマン'], ['countryman','乡下人','乡巴佬','カントリーマン','クロスオーバー'],
    ['paceman','ペースマン'], ['coupé','coupe','クーペ'], ['roadster','ロードスター'],
    ['convertible','cabriolet','敞篷','コンバーチブル'], ['aceman','エースマン'], ['john cooper works','jcw']
  ].map(group => group.map(normalized));
  for (const [type, records] of Object.entries(data)) {
    records.forEach(r => {
      const alt=type === 'models' ? window.MINI_DETAILS[r.id]?.fields?.['Also called'] : '';
      const keys=[r.name,r.title,r.category,r.family,r.chassis,r.labels,r.year_or_period,r.market,groupOf(type,r),r.publisher,r.credit,alt,r.variant,r.type,r.version,r.approval,r.fuel,r.period];
      const base=normalized(keys.filter(Boolean).join(' '));
      r.search=base+' '+aliases.filter(group=>group.some(word=>base.includes(word))).flat().join(' ');
    });
  }
  const qs = $('query'), select = $('group'), dlg = $('detail'), body = $('detail-body');
  const state = {mode:'families', page:0, filtered:[], limit:30};
  const isURL = str => /^https?:\/\//i.test(str || '');
  function link(label,url,local=false) {
    const a=make('a',label);
    if (local ? /^parts\/[^\u0000-\u001f:]*$/u.test(url) : isURL(url)) {
      a.href=url; a.target='_blank'; a.rel='noopener noreferrer';
    }
    return a;
  }
  function button(label,style,action) {
    const btn=make('button',label,style);
    btn.type='button';
    btn.addEventListener('click',action);
    return btn;
  }
  const line = items => items.filter(Boolean).join(' · ');
  const addLinks = items => {
    const div=make('div',null,'links');
    const seen=new Set();
    items.forEach(([label,url,local])=>{
      if (url && !seen.has(url)) { div.append(link(label,url,local)); seen.add(url); }
    });
    if (div.childElementCount) body.append(div);
  };
  const openDialog = (type,title) => {
    const heading = make('h2', title);
    heading.id = 'detail-title';
    body.replaceChildren(heading);
    $('detail-type').textContent=type;
    if (!dlg.open) dlg.showModal();
    dlg.scrollTop=0;
  };
  function openPic(pic,back,ref) {
    if (!pic) return;
    openDialog(pic.collection,pic.title);
    const img=make('img',null,'detail-image'); img.src=pic.preview_path || pic.local_path; img.alt=pic.title; body.append(img);
    const caption=line([pic.width_px && pic.height_px ? pic.width_px+' × '+pic.height_px+' px' : '', pic.credit, pic.license]);
    if(caption) body.append(make('p',caption,'meta'));
    if(pic.labels) body.append(make('p',pic.labels,'meta'));
    const links=[['打开本地图片',pic.local_path,true], ['图片来源页',pic.source_url], ['来源站图片',pic.original_url], ['许可说明',pic.license_url]];
    let upstream=[];
    try { upstream=JSON.parse(pic.upstream_urls || '[]'); } catch { /* A source may supply a single URL. */ upstream=[pic.upstream_urls]; }
    if (Array.isArray(upstream)) upstream.filter(isURL).forEach((u,i)=>links.push(['原摄影或转载出处 '+(i+1),u]));
    addLinks(links);
    if (back) body.append(button('返回车型详情','related-search',()=>openModel(back,ref)));
  }
  function openModel(r,ref) {
    if(!r) return;
    const raw=window.MINI_DETAILS[r.id] || {};
    openDialog(ref ? ref.section : r.collection,ref ? line([ref.name,ref.chassis]) : r.name);
    if (ref && ref.name !== r.name) body.append(make('p','关联记录　'+r.name,'meta'));
    body.append(make('p',line([r.year_or_period,r.market,r.chassis,r.family,r.publisher]),'meta'));
    const originalDescription=r.description_as_published || raw.description || raw.description_as_published || raw.summary || raw.excerpt || raw.source_caption || raw.notes;
    if(typeof originalDescription === 'string' && originalDescription) body.append(make('p',originalDescription));
    const headlinePairs=[
      ['生产时期',raw.fields?.Production || raw.production_period_as_reported],['车身',raw.fields?.['Body style'] || raw.specifications_as_published?.Carrosserie],
      ['发动机',raw.fields?.Engine || raw.fields?.['Engine Type']],['排量',raw.fields?.Displacement],['功率',raw.fields?.Performance],
      ['传动',raw.fields?.Transmission || raw.epa?.trany || raw.specifications?.Transmission],['燃料',raw.epa?.fuelType || raw.specifications_as_published?.Energie],
      ['原厂标价',raw.fields?.Price || raw.price_when_new_jp || raw.manufacturer_guide_price_as_listed],
      ['发布时日本含税价',raw.launch_msrp_jpy_tax_included ? number(raw.launch_msrp_jpy_tax_included)+' 日元' : ''],
      ['产量（来源记载）',raw.production_units_reported],['日本配额（本配置）',raw.japan_variant_units]
    ].filter(([,value])=>value!==undefined && value!==null && value!=='');
    if(headlinePairs.length) {
      const grid=make('dl',null,'facts');
      headlinePairs.forEach(([key,value])=>{grid.append(make('dt',key),make('dd',value));});body.append(grid);
    }
    const measures=[['车长',r.length_mm],['车宽',r.width_mm],['含镜车宽',r.width_with_mirrors_mm],['车高',r.height_mm],['轴距',r.wheelbase_mm]].filter(pair=>pair[1]);
    if(r.dimensions_as_reported) {
      body.append(make('h3','尺寸'));
      if(measures.length) {
        const dims=make('div',null,'dims');
        measures.forEach(([name,n])=>{const cell=make('div');cell.append(make('small',name+' / mm'),make('b',n));dims.append(cell);});body.append(dims);
      }
      const pairs=Object.entries(raw.dimensions || {}).filter(([key])=>!key.startsWith('source_')).map(([key,value])=>key+'　'+(typeof value==='object'?JSON.stringify(value):value));
      if(pairs.length) body.append(make('p',pairs.join('　·　'),'dimraw'));
      if(raw.source_anomaly) body.append(make('p',raw.source_anomaly,'meta'));
    }
    const savedText=textByPage.get(r.source_url.split('#')[0]) || textByPage.get(raw.source_pdf_url) || (raw.source_local_path && textByPath.get(r.source_file.slice(0,r.source_file.lastIndexOf('/')+1)+raw.source_local_path));
    const items=[['资料来源',r.source_url],['具体车型页',r.specific_url],['尺寸原始出处',r.dimensions_source_url],['补充出处',ref?.supporting_url],['版本固定页',raw.revision_url],['引用该作品的页面',raw.metadata_source_url || raw.cited_by_url],['离线来源文字',savedText?.local_text,true]];
    addLinks(items);
    const docUrls=[r.dimensions_source_url,raw.document_url,raw.source_pdf_url,raw.manufacturer_manual_url,raw.specification_pdf,raw.source_url,r.specific_url].filter(Boolean);
    const docs=new Map();
    docUrls.forEach(u=>{
      const matching=docByUrl.get(u.split('#')[0]) || [];
      if(matching.length>=40) return;
      matching.forEach(d=>{
        if(!docs.has(d.local_path)) {
          const mark=u.match(/#page=\d+$/);
          docs.set(d.local_path,{...d,open_path:d.local_path+(mark?mark[0]:'')});
        }
      });
    });
    if(docs.size) {
      body.append(make('h3','相关原始文档'));
      for(const d of docs.values()) {const div=make('div',null,'local-doc'); div.append(link(d.title,d.open_path,true));body.append(div);}
    }
    for(const [heading,ids] of [['关联图片',r.media_ids],['同世代或底盘照片',ref?.representative_images || []]]) {
      if(!ids.length) continue;
      body.append(make('h3',heading+'（'+ids.length+'）'));
      const div=make('div',null,'detail-pics');
      ids.forEach(id=>{const p=photos.get(id);if(!p)return;
        const img=make('img');img.src=p.preview_path || p.local_path;img.alt=p.title;img.loading='lazy';
        const btn=button('',null,()=>openPic(p,r,ref));btn.setAttribute('aria-label','查看 '+p.title);btn.append(img);div.append(btn);
      });
      body.append(div);
    }
    const photoTerm=[r.chassis?.split(' ')[0],r.family,r.name].find(term=>term && data.media.some(p=>p.search.includes(normalized(term))));
    if(photoTerm) body.append(button('检索图库中的「'+photoTerm+'」','related-search',()=>{dlg.close();switchMode('media');qs.value=photoTerm;filter();}));
    const details=make('details');details.append(make('summary','完整来源字段与档案位置'),make('p',r.source_file+' · 第 '+r.source_line+' 行','meta'),make('pre',JSON.stringify(raw,null,2)));body.append(details);
    if(ref) body.append(button('在车型记录中检索 '+(ref.chassis || ref.name),'related-search',()=>{
      dlg.close();switchMode('models');qs.value=ref.chassis || ref.name;filter();
    }));
  }
  function openDoc(r) {
    openDialog(groupOf('documents',r),r.title);
    addLinks([['打开本地 PDF',r.local_path,true],['在线原文件',r.document_url],['原始发布页',r.source_url]]);
    body.append(make('p',r.source_file+' · 第 '+r.source_line+' 行','meta'));
  }
  function openRegistration(r) {
    const s=window.MINI_REGISTRATION.sources[r.source_key];
    openDialog(r.collection,r.name || '登记名称空缺');
    body.append(make('p',line([r.type,r.variant,r.version,r.approval,r.body,r.fuel,r.status]),'meta'));
    const uk=r.collection.startsWith('英国');
    body.append(make('p',(uk?'期末登记状态对应车辆数　':'该登记组合车辆数　')+r.number));
    body.append(make('p',(uk?'统计期　':'首次上路日期范围　')+r.period,'meta'));
    const measures=[['长',r.length_mm],['宽',r.width_mm],['高',r.height_mm],['轴距',r.wheelbase_mm]].filter(x=>x[1]);
    if(measures.length) body.append(make('p',measures.map(([k,v])=>k+' '+v+' mm').join('　'),'dimraw'));
    addLinks([['本地登记表',s.file,true],['原始数据',s.url],['政府数据说明',s.portal]]);
    body.append(make('p',s.file+' · CSV 第 '+r.source_line+' 行','meta'));
  }
  function renderFamilies(rows,container) {
    const sections=new Map();
    rows.forEach(r=>{if(!sections.has(r.section)) sections.set(r.section,[]);sections.get(r.section).push(r);});
    for(const [section,refs] of sections) {
      container.append(make('h3',section,'group-h'));
      const grid = make('div', null, 'ref-grid');
      for (const r of refs) {
        const model = models.get(r.evidence_id);
        const entry = button('', 'ref', () => openModel(model, r));
        const id = model?.media_ids?.[0] || r.representative_images?.[0];
        const photo = photos.get(id);
        if (photo) {
          const img = make('img');
          img.loading = 'lazy';
          img.src = photo.preview_path || photo.local_path;
          img.alt = '';
          img.title = photo.title;
          entry.append(img);
        }
        const copy = make('span', null, 'ref-copy');
        copy.append(make('strong', line([r.chassis, r.name])), make('small', r.year_or_period || '查看底盘资料'));
        entry.append(copy);
        grid.append(entry);
      }
      container.append(grid);
    }
  }
  function render() {
    const result=$('results');result.replaceChildren();
    const total=state.filtered.length;const pages=Math.max(1,Math.ceil(total/state.limit));
    state.page=Math.max(0,Math.min(state.page,pages-1));
    const rows=state.filtered.slice(state.page*state.limit,(state.page+1)*state.limit);
    $('results-label').textContent=names[state.mode];$('count').textContent=number(total)+' 条';
    if(!total) {
      result.append(make('p','当前资料组没有匹配记录。','empty'));
      if(qs.value && state.mode!=='models'){
        const search=qs.value;
        result.append(button('在全部车型记录中查找「'+search+'」','related-search',()=>{switchMode('models');qs.value=search;filter();}));
      }
    }
    if(state.mode==='families') renderFamilies(rows,result);
    if(state.mode==='media') {
      const grid=make('div',null,'photo-grid');
      rows.forEach(r=>{const b=button('','pic',()=>openPic(r));const img=make('img');img.loading='lazy';img.src=r.preview_path || r.local_path;img.alt=r.title;
        const caption=make('div');caption.append(make('strong',r.title),make('small',r.collection));b.append(img,caption);grid.append(b);
      });result.append(grid);
    }
    if(['models','documents','registrations'].includes(state.mode)) rows.forEach(r=>{
      const isModel=state.mode==='models';const registry=state.mode==='registrations';
      const b=button('',isModel?'record':'doc',()=>isModel?openModel(r):registry?openRegistration(r):openDoc(r));
      const first=make('div');first.append(make('strong',r.name || r.title || '登记名称空缺'));
      first.append(make('span',isModel?line([r.chassis,r.year_or_period,r.market,r.dimensions_as_reported?'有尺寸':'',r.media_ids.length?r.media_ids.length+' 张图':'']):registry?line([r.type,r.variant,r.version,r.body,r.status,r.period]):'PDF'));
      b.append(first,make('div',groupOf(state.mode,r),'pub'),make('div','↗','arrow'));result.append(b);
    });
    $('page').textContent=(state.page+1)+' / '+pages;$('prev').disabled=state.page===0;$('next').disabled=state.page+1>=pages;
    $('paging').hidden=pages===1;
  }
  function filter() {
    const tokens=normalized(qs.value.trim()).split(/\s+/).filter(Boolean);const group=select.value;
    state.page=0;state.filtered=data[state.mode].filter(r=>(!group||groupOf(state.mode,r)===group)&&
      (state.mode!=='models'||!$('has-dim').checked||r.dimensions_as_reported)&&tokens.every(t=>r.search.includes(t)));
    render();
  }
  function switchMode(mode) {
    state.mode=mode;state.limit=mode==='families'?100:mode==='media'?24:32;
    for(const tab of document.querySelectorAll('#tabs button')) tab.setAttribute('aria-pressed',String(tab.dataset.mode===mode));
    const groups=[...new Set(data[mode].map(r=>groupOf(mode,r)))].sort((a,b)=>a.localeCompare(b,'zh-CN'));
    select.replaceChildren(new Option('全部资料组',''),...groups.map(g=>new Option(g,g)));
    qs.value='';$('has-dim').checked=false;$('dimension-filter').hidden=mode!=='models';filter();
  }
  document.querySelectorAll('#tabs button').forEach(b => {
    b.append(make('span', number(data[b.dataset.mode].length), 'tab-count'));
    b.addEventListener('click', () => switchMode(b.dataset.mode));
  });
  qs.addEventListener('input',filter);select.addEventListener('change',filter);$('has-dim').addEventListener('change',filter);
  for(const [id,delta] of [['prev',-1],['next',1]]) $(id).addEventListener('click',()=>{state.page+=delta;render();$('search-area').scrollIntoView({block:'start'});});
  $('close').addEventListener('click',()=>dlg.close());
  dlg.addEventListener('click',e=>{if(e.target===dlg){const r=dlg.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dlg.close();}});
  $('hero-photo').addEventListener('click',()=>openPic(data.media.find(p=>p.local_path==='parts/classic/images/775a040cf7df464191.jpg')));
  for (const [label, total] of [
    ['车型与资料记录', data.models.length],
    ['本地图片文件', new Set(data.media.map(p => p.local_path)).size],
    ['原始 PDF', data.documents.length]
  ]) {
    const item = make('div');
    item.append(make('dt', label), make('dd', number(total)));
    $('totals').append(item);
  }
  switchMode('families');
})();
