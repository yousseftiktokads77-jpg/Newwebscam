#!/usr/bin/env python3
"""
Builds /about (author / founder page with Person schema) from privacy.html's header+footer, plus sitemap
and _redirects entries. Press mentions come from tools/press.json; an entry with a "url" is linked and
added to the Person schema sameAs, entries without one are shown as plain text.

  python3 tools/build_about.py && node tools/prerender.js
"""
import html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
D = 'https://yamarketing-eg.com'
NAME = 'يوسف علاء عبدالحفيظ'
TITLE = 'عن يوسف علاء عبدالحفيظ، مؤسس YA Marketing Agency'
DESC = 'يوسف علاء عبدالحفيظ مؤسس وصاحب شركة YA Marketing Agency، وكالة تسويق إلكتروني تخدم الأنشطة في مصر والخليج. تعرّف على رؤيته ومقالاته المنشورة.'

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)

press = json.load(open(os.path.join(ROOT, 'tools/press.json'), encoding='utf-8'))
same = [p['url'] for p in press if p.get('url')]
person = {'@context': 'https://schema.org', '@type': 'Person', '@id': D + '/about#yousef', 'name': NAME,
          'alternateName': 'Yousef Alaa Abdelhafiz', 'jobTitle': 'مؤسس YA Marketing Agency', 'url': D + '/about',
          'worksFor': {'@type': 'Organization', 'name': 'YA Marketing Agency', 'url': D + '/'},
          'knowsAbout': ['التسويق الإلكتروني', 'الإعلانات الممولة', 'Google Ads', 'إدارة السوشيال ميديا'],
          'sameAs': same + ['https://web.facebook.com/yaagencyofficial', 'https://www.instagram.com/yaagencyofficial/']}
crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
    {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': D + '/'},
    {'@type': 'ListItem', 'position': 2, 'name': NAME, 'item': D + '/about'}]}

items = ''
for p in press:
    t = html.escape(p['title'])
    if p.get('url'):
        t = f'<a href="{html.escape(p["url"])}" target="_blank" rel="noopener">{t}</a>'
    items += f'<li><strong>{html.escape(p["outlet"])}:</strong> {t}</li>'

body = f'''<main>
<div class="page-hero"><div class="container"><h1>{NAME}</h1><p>مؤسس وصاحب شركة YA Marketing Agency</p></div></div>
<article class="container article" lang="ar" dir="rtl">
<p>{NAME} مؤسس وصاحب شركة <strong>YA Marketing Agency</strong>، وكالة تسويق إلكتروني تقدم الإعلانات الممولة وصناعة المحتوى وإدارة الحسابات وتصميم المواقع للأنشطة التجارية في مصر ودول الخليج. تعمل الشركة كشريك Google Ads معتمد.</p>
<h2>رؤيته في التسويق</h2>
<ul><li>فريق واحد مسؤول عن الرسالة من أول إعلان إلى آخر رد على العميل.</li>
<li>الاعتماد على الأرقام: عدد العملاء المحتملين وتكلفة كل واحد، لا الإعجابات وحدها.</li>
<li>البدء بميزانية اختبار ثم تكبير ما ينجح.</li>
<li>تقارير أسبوعية واضحة وتحسين مستمر، دون وعود بنتائج مضمونة.</li></ul>
<h2>ما الذي نقدمه؟</h2>
<p>إعلانات ممولة على ميتا وجوجل وسناب شات، ومحتوى وريلز، وإدارة السوشيال ميديا، وتحسين محركات البحث، وصفحات الهبوط. اطلع على <a href="/services">خدماتنا</a> و<a href="/portfolio">معرض أعمالنا</a>.</p>
<h2>مقالات منشورة بقلمه</h2>
<p>نُشرت له مقالات عن التسويق الإلكتروني في عدد من المواقع الإخبارية:</p>
<ul>{items}</ul>
<h2>مقالات المدونة</h2>
<p>اقرأ أيضًا <a href="/blog/">مقالات مدونتنا</a> عن الأسعار واختيار الوكالة وتسويق العيادات والعقارات.</p>
<aside class="art-cta"><h3>تحب نتكلم عن نشاطك؟</h3><p>أخبرنا بنشاطك وهدفك وسنرسل لك عرضًا مناسبًا.</p><a class="btn btn-primary" href="/contact">اطلب عرض سعر</a></aside>
</article>
</main>'''

tpl = rd('privacy.html')
head, rest = tpl.split('<main>', 1)
foot = rest.split('</main>', 1)[1]
head = re.sub(r'<title>.*?</title>', f'<title>{TITLE} | YA Marketing Agency</title>', head, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + DESC, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + TITLE, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + DESC, head)
head = head.replace(D + '/privacy', D + '/about')
head = re.sub(r'<script type="application/ld\+json">.*?</script>',
              '<script type="application/ld+json">' + json.dumps(crumbs, ensure_ascii=False, separators=(',', ':')) + '</script>\n'
              '<script type="application/ld+json">' + json.dumps(person, ensure_ascii=False, separators=(',', ':')) + '</script>',
              head, count=1, flags=re.S)
wr('about.html', head + body + foot)

sm = rd('sitemap.xml')
if '/about<' not in sm:
    sm = sm.replace('</urlset>', f'  <url><loc>{D}/about</loc></url>\n</urlset>')
    wr('sitemap.xml', sm)
rd_ = rd('_redirects')
if '/about.html' not in rd_:
    wr('_redirects', rd_.rstrip('\n') + '\n/about.html /about 301!\n')
print('built about')
