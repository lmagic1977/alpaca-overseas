"""Apply repeatable SEO improvements after build.py, without altering visa policy claims.
Requires beautifulsoup4 and Pillow (see requirements-seo.txt).
"""
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image
from html import escape
import json,re,copy,xml.etree.ElementTree as ET
SITE='https://51.run'
DATE='2026-12-03'
META={
 'index.html':('出国工作与签证移民咨询｜美国、澳洲、新西兰、新加坡、墨西哥｜羊驼出海','羊驼出海提供美国签证与移民、澳洲工作、新西兰 AEWV 工签、新加坡工作准证及墨西哥居留咨询。查看申请条件、办理流程、服务费用和出海攻略，填写微信号预约免费评估。'),
 'us.html':('美国签证与移民咨询｜H-2B工签、旅游签证与绿卡｜羊驼出海','了解美国 B1/B2 旅游商务签证、F-1 留学、H-2B 工作签证及 NIW、EB-1A、EB-5 移民路径。查看 H-2B 申请流程、费用说明和官方季节性职位，预约免费评估。'),
 'au.html':('澳洲工作岗位与申请咨询｜厨师、建筑技工、汽修｜羊驼出海','查看澳洲餐饮、建筑技工、汽车维修及运输等岗位的参考薪资、经验要求和招聘资料。了解出国工作前需核实的岗位状态、雇主及申请条件，填写微信号咨询适合自己的工作方向。'),
 'nz.html':('新西兰AEWV工作签证｜申请条件与办理流程｜羊驼出海','了解新西兰 AEWV 认证雇主工作签证，查看岗位、工作经验要求、申请材料与办理流程。结合厨师、建筑技工等工作方向及家庭安排，咨询适合自己的新西兰工作路径。'),
 'sg.html':('新加坡工作签证｜EP、S Pass与WP准证咨询｜羊驼出海','了解新加坡 Employment Pass、S Pass 与 Work Permit 的区别，查看工作准证申请流程、EP 资格自测及招聘信息。按职业、工作经验和雇主要求，免费评估适合自己的申请方向。'),
 'jobs.html':('新加坡招聘信息查询｜厨师、服务员、建筑与司机｜羊驼出海','按行业、国籍要求和参考薪资筛选新加坡招聘信息，查看厨师、服务员、建筑技工、司机及工厂岗位。招聘资料有更新日期，实际岗位状态、工作条件和准证要求请向顾问确认。'),
 'mx.html':('墨西哥工作签证与居留｜临时居留、永久居留咨询｜羊驼出海','了解墨西哥工作签证、临时居留卡与永久居留的区别，查看雇主申请、领馆面签、入境换卡和续签流程。提供服务费用说明及墨西哥生活攻略，预约顾问评估个人情况。'),
 'blog.html':('出国工作与签证攻略｜美签、新西兰工签及墨西哥居留｜羊驼出海','按国家查阅美国签证、新西兰 AEWV 工签、新加坡工作准证及墨西哥居留攻略，了解申请材料、办理流程、拒签问题与海外生活准备。各篇攻略附相关服务入口和政府官方网站参考。'),
 'about.html':('关于羊驼出海｜出国工作、签证与移民咨询服务','了解羊驼出海 LLAMA VISA 的出国工作、签证及移民咨询服务，覆盖美国、澳洲、新西兰、新加坡与墨西哥。查看服务范围、收费沟通方式和常见问题，预约免费评估。'),
 'contact.html':('免费签证与出国工作评估｜填写微信预约咨询｜羊驼出海','填写称呼、微信号、意向国家、计划时间和个人情况，预约羊驼出海免费评估。可咨询美国签证、澳洲工作、新西兰工签、新加坡准证及墨西哥居留，顾问通过微信与你联系。'),
}
COUNTRIES={'us':('美国','美国签证与移民','/us'),'nz':('新西兰','新西兰工作签证','/nz'),'sg':('新加坡','新加坡工作准证','/sg'),'mx':('墨西哥','墨西哥签证与居留','/mx'),'au':('澳洲','澳洲工作岗位','/au')}
SOURCES={
 'us':[('美国国务院签证服务','https://travel.state.gov/content/travel/en/us-visas.html'),('美国移民局 USCIS','https://www.uscis.gov/')],
 'nz':[('新西兰移民局 Immigration New Zealand','https://www.immigration.govt.nz/')],
 'sg':[('新加坡人力部：工作准证','https://www.mom.gov.sg/passes-and-permits')],
 'mx':[('墨西哥国家移民局 INM','https://www.gob.mx/inm')],
 'au':[('澳大利亚内政部：签证与移民','https://immi.homeaffairs.gov.au/')],
}
def apply(site,config=None):
 site=Path(site);config=Path(config or Path(__file__).with_name('seo-blog-titles.json'))
 titles=json.loads(config.read_text()) if config.exists() else {}
 docs={str(p.relative_to(site)):BeautifulSoup(p.read_text(),'html.parser') for p in site.rglob('*.html') if p.name!='404.html'}
 posts={k:v for k,v in docs.items() if k.startswith('blog/')}
 # WebP assets are derived from the exact source images. Do not replace if larger.
 img_stats={'jpeg_bytes':0,'webp_bytes':0,'optimized':0}
 replacements={}
 for p in (site/'img').glob('*.jpg'):
  out=p.with_suffix('.webp')
  with Image.open(p) as im:im.save(out,format='WEBP',quality=76,method=6)
  if out.stat().st_size < p.stat().st_size*.9:
   replacements['/img/'+p.name]='/img/'+out.name
   img_stats['jpeg_bytes']+=p.stat().st_size;img_stats['webp_bytes']+=out.stat().st_size;img_stats['optimized']+=1
  else:out.unlink()
 manifest_path=Path(__file__).with_name('seo-images.json')
 manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
 for old,record in manifest.items():
  if record.get('webp') and (site/record['webp'].lstrip('/')).exists():replacements[old]=record['webp']
 org={'@type':'Organization','@id':SITE+'/#org','name':'羊驼出海','alternateName':'LLAMA VISA','url':SITE+'/','logo':{'@type':'ImageObject','url':SITE+'/logo.png'},'description':'美国签证与移民、澳洲工作、新西兰工签、新加坡工作准证及墨西哥居留咨询。'}
 def add_html(parent,html):
  frag=BeautifulSoup(html,'html.parser')
  for e in list(frag.contents):parent.append(e)
 def meta(s,key,value,prop=False):
  a='property' if prop else 'name';t=s.find('meta',attrs={a:key})
  if t is None:t=s.new_tag('meta');t[a]=key;s.head.append(t)
  t['content']=value
 def ld(s,obj,ident):
  old=s.find('script',id=ident)
  if old:old.decompose()
  tag=s.new_tag('script',type='application/ld+json',id=ident);tag.string=json.dumps(obj,ensure_ascii=False,separators=(',',':'));s.head.append(tag)
 def post_info(k):
  soup=posts[k];article=next((json.loads(t.string) for t in soup.find_all('script',type='application/ld+json') if json.loads(t.string).get('@type')=='BlogPosting'),{})
  return article.get('datePublished',''),article
 def cards(keys):
  result=[]
  for key in keys:
   ss=posts[key];h=ss.h1.get_text(' ',strip=True);m=ss.find('meta',attrs={'name':'description'});img=ss.select_one('.banner img');dt,_=post_info(key)
   result.append('<a class="svc-card post-card" href="/'+key.removesuffix('.html')+'"><div class="ph">'+str(img)+'</div><div class="body"><h3>'+escape(h)+'</h3><p>'+escape(m['content'] if m else '')+'</p><span class="date">'+dt+'</span></div></a>')
  return ''.join(result)
 def related(s,code,current=None):
  keys=sorted([k for k in posts if k.startswith('blog/'+code+'-') and k!=current],key=lambda k:post_info(k)[0],reverse=True)[:3]
  if not keys:return
  for block in list(s.select('[data-seo-related]')):block.decompose()
  # Replace template's globally identical recommendations with country-specific ones.
  if current:
   for h in list(s.find_all('h2')):
    if h.get_text(strip=True)=='更多出海攻略' and h.find_parent('section'):h.find_parent('section').decompose()
  label=COUNTRIES[code][0]
  section=BeautifulSoup('<section class="sec tint" data-seo-related="'+code+'"><div class="wrap"><div class="head"><div><span class="kicker">出发前阅读</span><h2>'+label+'签证与工作攻略</h2></div></div><div class="post-grid">'+cards(keys)+'</div><p><a href="/blog#guides-'+code+'">查看全部'+label+'攻略</a></p></div></section>','html.parser').section
  cta=s.select_one('main > section.cta')
  if cta:cta.insert_before(section)
  else:s.main.append(section)
 for key,s in docs.items():
  path='/' if key=='index.html' else '/'+key.removesuffix('.html');url=SITE+path
  if key in META:title,desc=META[key]
  else:
   title=titles.get(key,s.title.get_text().split('｜')[0])+'｜羊驼出海';desc=s.find('meta',attrs={'name':'description'})['content']
  s.title.string=title;meta(s,'description',desc);meta(s,'robots','index,follow,max-image-preview:large')
  for k,v in [('og:title',title),('og:description',desc),('og:url',url)]:meta(s,k,v,True)
  for k,v in [('twitter:title',title),('twitter:description',desc)]:meta(s,k,v)
  image=s.find('meta',attrs={'property':'og:image'})
  if image:meta(s,'twitter:image',image['content']);meta(s,'og:image:alt',s.h1.get_text(' ',strip=True),True)
  if key=='nz.html':s.h1.string='新西兰 AEWV 工作签证'
  if key=='mx.html':s.h1.string='墨西哥工作签证与合法居留'
  if key=='us.html':s.h1.string='美国签证与移民'
  if key=='index.html':
   s.h1.clear();s.h1.append('出国工作与签证');em=s.new_tag('em');em.string='找羊驼';s.h1.append(em)
  # Complete page/entity associations, preserving existing Service/Article/FAQ markup.
  for tag in s.find_all('script',type='application/ld+json'):
   data=json.loads(tag.string or tag.get_text());kind=data.get('@type')
   if kind=='Organization':data={**org,'@context':'https://schema.org'}
   if kind=='WebSite':data.update({'@id':SITE+'/#website','alternateName':'LLAMA VISA'})
   if kind=='Service':data['provider']=copy.deepcopy(org)
   if kind=='BlogPosting':
    data.update({'@id':url+'#article','dateModified':DATE,'isPartOf':{'@id':SITE+'/blog#webpage'},'author':{'@type':'Organization','@id':SITE+'/#org','name':'羊驼出海','url':SITE+'/about'},'publisher':copy.deepcopy(org),'mainEntityOfPage':{'@id':url+'#webpage'}})
   tag.string=json.dumps(data,ensure_ascii=False,separators=(',',':'))
  obj={'@context':'https://schema.org','@type':'AboutPage' if key=='about.html' else 'ContactPage' if key=='contact.html' else 'CollectionPage' if key in ('blog.html','jobs.html') else 'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'inLanguage':'zh-CN','isPartOf':{'@id':SITE+'/#website'},'publisher':copy.deepcopy(org)}
  ld(s,obj,'seo-webpage')
  if key.startswith('blog/'):
   code=Path(key).stem.split('-')[0];article=s.select_one('article.prose')
   if article and code in SOURCES:
    for b in list(article.select('[data-seo-sources]')):b.decompose()
    source_links=' · '.join('<a href="'+href+'">'+escape(label)+'</a>' for label,href in SOURCES[code])
    add_html(article,'<aside class="note-box" data-seo-sources="true"><p><strong>官方政策与办理信息</strong><br>'+source_links+'<br>签证与居留规则以政府公布为准。本文由<a href="/about">羊驼出海</a>整理；页面更新：<time datetime="'+DATE+'">'+DATE+'</time>。</p></aside>')
    related(s,code,key)
  elif key.removesuffix('.html') in COUNTRIES:related(s,key.removesuffix('.html'))
  if key=='blog.html':
   for h in s.select('.post-grid h3'):h.name='h2'
   grid=s.select_one('.post-grid');holder=grid.parent if grid else None
   if holder and not s.select_one('[data-seo-categories]'):
    existing=holder.find('nav',attrs={'data-seo-categories':'true'})
    if existing:existing.decompose()
    nav=s.new_tag('nav');nav['class']='chips';nav['aria-label']='按国家查找攻略';nav['data-seo-categories']='true'
    for code,(label,_,_) in COUNTRIES.items():
     if code=='au':continue
     a=s.new_tag('a',href='#guides-'+code);a.string=label+'攻略';nav.append(a)
    grid.insert_before(nav)
    for code,(label,_,_) in COUNTRIES.items():
     group_keys=sorted([k for k in posts if k.startswith('blog/'+code+'-')],key=lambda k:post_info(k)[0],reverse=True)
     group=list(BeautifulSoup(cards(group_keys),'html.parser').find_all('a',recursive=False))
     if not group:continue
     section=s.new_tag('section',id='guides-'+code);heading=s.new_tag('h2');heading.string=label+'签证与工作攻略';section.append(heading);g=s.new_tag('div');g['class']='post-grid'
     for card in group:
      for h in card.find_all('h2'):h.name='h3'
      g.append(card.extract())
     section.append(g);grid.insert_before(section)
    grid.decompose()
   items=[{'@type':'ListItem','position':i+1,'url':SITE+'/'+k.removesuffix('.html'),'name':posts[k].h1.get_text(' ',strip=True)} for i,k in enumerate(sorted(posts))]
   ld(s,{'@context':'https://schema.org','@type':'ItemList','name':'出国工作与签证攻略','itemListElement':items},'seo-articles')
  if key=='au.html':
   ld(s,{'@context':'https://schema.org','@type':'Service','name':'澳洲工作岗位与申请咨询','serviceType':'澳洲工作咨询','provider':copy.deepcopy(org),'url':url},'seo-service')
  # Recheck cards added above; image dimensions come from the actual local asset.
  for img in s.find_all('img'):
   src=img.get('src','');p=site/src.lstrip('/')
   if src.startswith('/') and p.is_file():
    with Image.open(p) as im:img['width'],img['height']=map(str,im.size)
   if src in manifest and (not img.get('width') or not img.get('height')):
    img['width'],img['height']=str(manifest[src]['width']),str(manifest[src]['height'])
   if not img.get('alt') and src.startswith('/img/'):
    known_alt={'mx-angel2':'墨西哥城独立天使纪念碑'}
    stem=Path(src).stem.removesuffix('-s')
    if stem in known_alt:img['alt']=known_alt[stem]
   if src in replacements:img['src']=replacements[src]
   if img.get('srcset'):
    for old,new in replacements.items():img['srcset']=img['srcset'].replace(old+' ',new+' ')
   # A card image should use the small candidate, rather than inheriting a hero's priority.
   if img.find_parent('a',class_='post-card'):
    img['loading']='lazy';img.attrs.pop('fetchpriority',None);img['sizes']='(max-width: 600px) 100vw, (max-width: 1000px) 50vw, 380px'
  s.html['lang']='zh-CN'
  (site/key).write_text(str(s)+'\n')
 # lastmod reflects an actual significant page/link/schema update, not the build time.
 entries=''.join('<url><loc>'+SITE+('/' if k=='index.html' else '/'+k.removesuffix('.html'))+'</loc><lastmod>'+DATE+'</lastmod></url>\n' for k in sorted(docs))
 (site/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+entries+'</urlset>\n')
 # Real 404 response is retained by Vercel's static 404.html handling.
 (site/'404.html').write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>页面未找到｜羊驼出海</title><link rel="stylesheet" href="/styles.css"></head><body><main class="sec"><div class="wrap"><h1>这个页面暂时找不到</h1><p>你可以从国家服务或出海攻略继续查找。</p><p><a href="/">羊驼出海首页</a> · <a href="/blog">签证与工作攻略</a> · <a href="/contact">免费咨询</a></p></div></main></body></html>\n')
 css=site/'styles.css';text=css.read_text();extra='\n/* SEO article navigation */\n[data-seo-categories] { display:flex; flex-wrap:wrap; gap:12px; margin-bottom:28px; }\n[data-seo-categories] a { padding:8px 16px; border-radius:24px; background:#e9f5ef; color:#086b52; }\n[id^="guides-"] { margin-bottom:42px; scroll-margin-top:100px; }\n[id^="guides-"] > h2 { margin-bottom:20px; }\n'
 if '/* SEO article navigation */' not in text:css.write_text(text+extra)
 return {'pages':len(docs),'posts':len(posts),'images':img_stats}
if __name__=='__main__':
 import sys
 print(json.dumps(apply(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'site'),ensure_ascii=False))
