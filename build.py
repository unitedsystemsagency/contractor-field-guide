from pathlib import Path
import collections, csv, html, re, json, zipfile, subprocess
BASE="https://unitedsystemsagency.github.io/contractor-field-guide/"
urls=[]
NOTE="These examples illustrate the process. They do not report client results or provide legal advice."
P=Path(__file__).parent
rows=[x.split('|') for x in (P/'editorial-data.txt').read_text().splitlines() if x and not x.startswith('#')]
assert len(rows)==len({r[1] for r in rows})==50, (len(rows), len({r[1] for r in rows}))
assert all(len(r)==8 for r in rows)
chapters={
 '01-intake':('Website & intake','Give every new inquiry a clear next step.','A visitor finds you → a request is received → somebody owns it.'),
 '02-calls':('Phone & dispatch','Capture calls and give urgent requests a real path.','An inbound call → answer or callback → handoff and resolution.'),
 '03-quotes':('Estimates & follow-up','Make it easy for a customer to decide.','Estimate sent → understood → customer decides → dispatch takes over.'),
 '04-appointments':('Appointments & reputation','Make visits easier and follow up after the work.','Book → confirm → visit → ask for honest feedback.'),
 '05-measurement':('Measurement & discovery','Verify the work, keep data safe and make your guides findable.','Define the baseline → ship one change → check records and improve.'),
}
refs={
 'forms':('W3C: Labeling Controls','https://www.w3.org/WAI/tutorials/forms/labels/'),
 'profile':('Google: Guidelines for representing your business','https://support.google.com/business/answer/3038177'),
 'reviews':('Google: Tips to get more reviews','https://support.google.com/business/answer/3474122'),
 'fake':('Google Maps: Prohibited and restricted content','https://support.google.com/contributionpolicy/answer/7400114'),
 'ftcreview':('FTC: Consumer Reviews and Testimonials Rule Q&A','https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers'),
 'spam':('FTC: CAN-SPAM Act compliance guide','https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business'),
 'robotext':('FCC rules for calls, texts and consent (47 CFR § 64.1200)','https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-64/subpart-L/section-64.1200'),
 'data':('FTC: Protecting Personal Information','https://www.ftc.gov/business-guidance/resources/protecting-personal-information-guide-business'),
 'ai':('Google Search Central: AI optimization guide','https://developers.google.com/search/docs/fundamentals/ai-optimization-guide'),
 'sitemap':('Google Search Central: Build and submit a sitemap','https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap'),
 'oai':('OpenAI: Overview of crawlers','https://developers.openai.com/api/docs/bots'),
}
readings={
 'phone-first-homepage':['forms'],'quote-form-fields':['forms','data'],'form-confirmation':['forms'],'stop-contact-path':['spam','robotext'],
 'missed-call-callback':['robotext'],'voice-assistant-guardrails':['robotext','data'],'quote-reminder-email':['spam'],'reactivate-old-quotes':['spam','robotext'],
 'appointment-reminders':['robotext'],'maintenance-renewal':['spam','robotext'],'honest-google-reviews':['reviews','fake','ftcreview'],
 'respond-to-public-reviews':['fake','data'],'review-request-metrics':['reviews','fake'],'local-profile-eligibility':['profile'],
 'local-service-web-pages':['profile','ai'],'minimize-customer-data':['data'],'search-ready-contractor-guide':['ai','sitemap'],
 'ai-discoverability':['ai','oai','sitemap'],
}
# Chosen companion pages connect an operational dependency, not just adjacent page numbers.
targets=(
'shared-inbox phone-first-homepage form-confirmation intake-quality-assurance lead-response-clock dispatcher-intake dispatch-calendar-capacity shared-inbox weekly-five-metrics safe-change-checklist '
'call-qa-protocol voicemail-prompt after-hours-call-path field-team-handoff business-number-cutover call-qa-protocol call-overflow quote-automation-recovery source-attribution safe-change-checklist '
'quote-reminder-email estimate-dashboard stop-contact-path playbook-owner-review quote-to-booking dispatch-calendar-capacity stop-contact-path weekly-five-metrics safe-change-checklist two-week-pilot '
'reschedule-vs-cancel arrival-window field-team-handoff no-show-review appointment-reminders minimize-customer-data respond-to-public-reviews review-request-metrics stop-contact-path weekly-five-metrics '
'local-service-web-pages phone-first-homepage weekly-five-metrics two-week-pilot service-buyer-checklist safe-change-checklist intake-quality-assurance two-week-pilot ai-discoverability search-ready-contractor-guide').split()
assert len(targets)==50
by_slug={r[1]:r for r in rows}
assert set(targets)<=by_slug.keys()
def upper(s): return s[0].upper()+s[1:]
def period(s): return upper(s.strip()).rstrip('.')+'.'
def esc(s): return html.escape(s)
def write(path,s):
 if path.startswith('site/') and path.endswith('.html'):
  url = BASE + path[5:].removesuffix('index.html')
  urls.append(url)
  s = s.replace('</head>', f'<link rel="canonical" href="{url}"></head>')
 p=P/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s.rstrip()+'\n')
def mdpath(r): return f'guides/{r[0]}/{r[1]}.md'
def webpath(r): return f'guides/{r[0]}/{r[1]}.html'
def shell(title,desc,body,prefix=''):
 return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | UnitedSystems</title><meta name="description" content="{esc(desc)}">
<link rel="stylesheet" href="{prefix}assets/style.css"></head><body><a class="skip" href="#content">Skip to content</a>
<header><a class="brand" href="{prefix}index.html"><span>◆</span> UnitedSystems <small>FIELD GUIDE</small></a><nav aria-label="Field guide"><a href="{prefix}index.html#chapters">Playbooks</a><a href="{prefix}trades/index.html">Trades</a><a href="{prefix}cities/index.html">Cities</a></nav></header>
<main id="content">{body}</main>
<footer><span>UnitedSystems · Operations resources for US home-service teams</span><a href="https://unitedsystemsagency.com/">About UnitedSystems ↗</a></footer>
</body></html>'''
def records(filename):
 data=[line.split('|') for line in (P/filename).read_text(encoding='utf-8').splitlines() if line]
 assert all(len(row)==9 and all(row) for row in data)
 return data

trades=records('trades.txt')
cities=records('cities.txt')
trade_index={row[0]:row for row in trades}
assert len(trade_index)==len(trades)==50 and len(cities)==30
assert all(row[2] in trade_index for row in cities)
assert all(row[-1] in by_slug for row in trades)
def city_slug(row):
 return row[0].split(',')[0].lower().replace(' ','-')

def related_trades(slug):
 matches=[r for r in trades if r[-1]==slug]
 if not matches:
  return ''
 links=''.join(f'<li><a href="../../trades/{key}.html">{esc(name)} — {esc(topic)}</a></li>' for key,name,topic,*_ in matches)
 return '<h2>Use this in the field</h2><ul>'+links+'</ul>'

def directory(kind, title, summary, sections):
 jumps=[]
 cards=[]
 for i,(heading,items) in enumerate(sections,1):
  jumps.append(f'<a href="#group-{i}">{esc(heading)}</a>')
  links=''.join(f'<li><a href="{key}.html">{esc(label)}</a><span>{esc(topic)}</span></li>' for key,label,topic in sorted(items,key=lambda row:row[1]))
  cards.append(f'<section id="group-{i}" class="chapter directory"><h2>{esc(heading)}</h2><ul>{links}</ul></section>')
 body=f'<h1>{title}</h1><p class="lede">{summary}</p><nav class="sections" aria-label="Jump to a section">{"".join(jumps)}</nav><div class="chapters">{"".join(cards)}</div>'
 write(f'site/{kind}/index.html',shell(title,summary,body,'../'))

def article(kind,label,topic,lead,body):
 title=f'{label} — {topic}'
 crumb=f'<nav class="crumb" aria-label="Breadcrumb"><a href="../index.html">Field guide</a> / <a href="index.html">{kind}</a></nav>'
 return f'{crumb}<article><h1>{esc(title)}</h1><p class="lede">{esc(lead)}</p>{body}</article>'

trade_groups=['Heating, cooling and power','Water, plumbing and pools','Building and exterior work','Grounds and site services','Interiors and specialty services']
directory('trades','Contractor trade directory','Choose among 50 trades for intake questions, common job failures, practical next steps and a way to check the result.',[
 (name,[r[:3] for r in trades[i*10:i*10+10]]) for i,name in enumerate(trade_groups)])
regions=[('Texas','TX'),('Mountain and Southwest','AZ CO UT'),('Pacific states','OR CA'),
         ('Plains and Midwest','OK KS OH MN'),('Northeast and Mid-Atlantic','MA NY DC'),
         ('Southeast','NC TN FL')]
directory('cities','City guides for contractors','Explore 30 US cities through real job decisions, local public guidance and worked examples. Check which rules apply before booking a job.',[
 (name,[(city_slug(r),r[0],r[1]) for r in cities if r[0][-2:] in states.split()]) for name,states in regions])

for key,name,topic,lead,ask,failure,action,measure,slug in trades:
 guide=by_slug[slug]
 body=f"""<h2>What to ask</h2><p>{esc(ask)}</p>
 <section class="example"><h2>What can go wrong</h2><p>{esc(failure)}</p><small>Illustrative example</small></section>
 <h2>How to handle it</h2><p>{esc(action)}</p>
 <h2>What to measure</h2><p>{esc(measure)}</p>
 <h2>Related field notes</h2><ul><li><a href="../{webpath(guide)}">{esc(guide[2])}</a></li>"""
 for city in cities:
  if city[2]==key:
   body+=f'<li><a href="../cities/{city_slug(city)}.html">{esc(city[0])} — {esc(city[1])}</a></li>'
 body+='</ul>'
 write(f'site/trades/{key}.html',shell(f'{name} — {topic}',lead,article('Trades',name,topic,lead,body),'../'))

for row in cities:
 place,topic,key,lead,rule,action,example,source,url=row
 trade=trade_index[key]
 body=f"""<h2>Local guidance</h2><p>{esc(rule)}</p>
 <p><a href="{esc(url)}">{esc(source)}</a></p>
 <h2>Plan the work</h2><p>{esc(action)}</p>
 <section class="example"><h2>Worked example</h2><p>{esc(example)}</p></section>
 <p class="watch">Confirm the current requirements with the authority responsible for the address before committing to the work.</p>
 <p><a href="../trades/{key}.html">{esc(trade[1])} — {esc(trade[2])}</a></p>"""
 write(f'site/cities/{city_slug(row)}.html',shell(f'{place} — {topic}',lead if len(lead)<=160 else lead.split('. ')[0].rstrip('.')+'.',article('Cities',place,topic,lead,body),'../'))

chapter_meta=[
 'Plan contractor website forms, assign new inquiries, confirm bookings and check how quickly your team responds to a request.',
 'Route missed calls, dispatch urgent work and test new phone systems with practical scripts and callback checks for contractors.',
 'Manage estimate stages, follow up on open quotes and turn approved work into confirmed appointments without unnecessary reminders.',
 'Schedule service visits, handle changes, coordinate field crews and ask for honest customer reviews after the work is complete.',
 'Measure lead sources, run a small operations pilot, protect customer records and publish useful local service information.'
]

for i,(r,t) in enumerate(zip(rows,targets),1):
 ch,slug,title,answer,steps,example,test,risk=r; other=by_slug[t]; ch_title=chapters[ch][0]
 steps=[period(s) for s in steps.split('; ')]; assert len(steps)==4
 example=example.replace(r'\n','\n\n')
 sources=[refs[k] for k in readings.get(slug,[])]
 guide=f'''# {title}

[Field guide index](../../README.md) · [{ch_title}](README.md) · {i:02d}/50

{answer}

## Put it into practice

'''+'\n'.join(f'{j}. {x}' for j,x in enumerate(steps,1))+f'''

## What it looks like

{example}

*{NOTE}*

## Check it works

{test}

**Watch for:** {risk}

**Related:** [{other[2]}](../{other[0]}/{other[1]}.md).
'''
 if sources: guide+='\n## Primary references\n\n'+'\n'.join(f'- [{n}]({u})' for n,u in sources)+'\n'
 write(mdpath(r),guide)
 b=f'''<nav class="crumb" aria-label="Breadcrumb"><a href="../../index.html">Field guide</a> / <a href="index.html">{esc(ch_title)}</a> / {i:02d}</nav><article>
<p class="eyebrow">{esc(ch_title)} · PLAYBOOK {i:02d}</p><h1>{esc(title)}</h1><p class="lede">{esc(answer)}</p>
<h2>Put it into practice</h2><ol>{''.join('<li>'+esc(s)+'</li>' for s in steps)}</ol>
<section class="example"><h2>What it looks like</h2>{''.join('<p>'+esc(x)+'</p>' for x in example.split(chr(10)*2))}<p><small>{NOTE}</small></p></section>
<h2>Check it works</h2><p>{esc(test)}</p><p class="watch"><strong>Watch for:</strong> {esc(risk)}</p>
<p><strong>Related:</strong> <a href="../{other[0]}/{other[1]}.html">{esc(other[2])}</a>.</p>'''
 if sources: b+='<h2>Primary references</h2><ul>'+''.join(f'<li><a href="{u}">{esc(n)}</a></li>' for n,u in sources)+'</ul>'
 b+=related_trades(slug)+'</article>'
 write('site/'+webpath(r),shell(title,answer,b,'../../'))

groups=collections.defaultdict(list)
for r in rows: groups[r[0]].append(r)
assert [len(groups[k]) for k in chapters]==[10]*5
intro="""A practical reference for US HVAC, plumbing, roofing and other home-service teams. Use it to find the point where a customer request loses its owner, repair that step and check the result using your own records."""
readme=f'''# UnitedSystems Contractor Field Guide

{intro}

![A customer request passes through five linked operating steps](assets/lead-journey.svg)

[Browse 50 trades]({BASE}trades/) · [Explore 30 city guides]({BASE}cities/)

## Start here

- Not sure where requests disappear? [Map your lead journey](guides/01-intake/lead-journey.md).
- Calls missed while crews are working? [Recover missed calls](guides/02-calls/missed-call-callback.md).
- Customers go quiet after an estimate? [Build a follow-up cadence](guides/03-quotes/quote-follow-up-cadence.md).
- Want to prove whether a fix helps? [Run one two-week pilot](guides/05-measurement/two-week-pilot.md).
- Starting a website or improving discoverability? [Publish search-ready guides](guides/05-measurement/search-ready-contractor-guide.md).

## Browse all 50 playbooks
'''
cards=[]
for c,(title,summary,flow) in chapters.items():
 readme+=f'\n### [{title}](guides/{c}/README.md)\n\n{summary}\n\n'+''.join(f'- [{r[2]}]({mdpath(r)})\n' for r in groups[c])
 write(f'guides/{c}/README.md',f'# {title}\n\n[Field guide index](../../README.md)\n\n{summary}\n\n**Process:** {flow}\n\n'+''.join(f'- [{r[2]}]({r[1]}.md) — {r[3]}\n' for r in groups[c]))
 b=f'<nav class="crumb"><a href="../../index.html">Field guide</a></nav><h1>{esc(title)}</h1><p class="lede">{esc(summary)}</p><p class="watch">{esc(flow)}</p><ul class="topic-list">'+''.join(f'<li><a href="{r[1]}.html">{esc(r[2])}</a><p>{esc(r[3])}</p></li>' for r in groups[c])+'</ul>'
 write(f'site/guides/{c}/index.html',shell(title,chapter_meta[list(chapters).index(c)],b,'../../'))
 cards.append(f'<section class="chapter"><p class="eyebrow">CHAPTER {c[:2]} · 10 GUIDES</p><h2><a href="guides/{c}/index.html">{esc(title)}</a></h2><p>{esc(summary)}</p><ul>'+''.join(f'<li><a href="{webpath(r)}">{esc(r[2])}</a></li>' for r in groups[c])+'</ul></section>')
readme+='''
## Worksheets

- [Lead journey audit CSV](worksheets/lead-journey.csv): eight workflow and timing fields plus an example.
- [Two-week pilot scorecard CSV](worksheets/pilot-scorecard.csv): record counts and a comparable baseline.
- [Workflow test cases CSV](worksheets/qa-matrix.csv): expected behavior, failures, and rollout evidence.
- [Publishing and indexing checklist](MAINTAINERS.md).

## About this guide

UnitedSystems publishes these resources for local-service teams. Templates and examples are illustrative, not client results, legal advice, or a promise of performance. Check official rules and get appropriate advice for your situation before automating messages, recording calls, or handling customer data. Share no customer information in pull requests. Explore [UnitedSystems](https://unitedsystemsagency.com/) if you want implementation help.
'''
write('README.md',readme)
idx=f'<div class="hero"><p class="eyebrow">UNITEDSYSTEMS · OPERATIONS PLAYBOOK</p><h1>Contractor Field Guide</h1><p class="lede">{esc(intro)}</p><a class="action" href="#chapters">50 playbooks ↓</a> <a class="action" href="trades/index.html">50 trades</a> <a class="action" href="cities/index.html">30 cities</a></div><img class="diagram" src="assets/lead-journey.svg" alt="Five stages: inquiry, answer, quote, book, and learn."><h2 id="chapters">Browse by job to do</h2><div class="chapters">{"".join(cards)}</div><p class="watch">Examples are illustrative, not client results or legal advice. Check official rules and get appropriate help before automating communications or handling customer data.</p>'
write('site/index.html',shell('Contractor Field Guide','Browse 50 trade guides, 30 city examples and 50 contractor playbooks on calls, estimates, scheduling, field work and follow-up.',idx))
write('site/.nojekyll','')
write('worksheets/lead-journey.csv','''id,channel,received_local,first_meaningful_response_local,assigned_owner,next_step,due_local,outcome,stop_reason
DEMO-01,website,2026-12-01 15:10,2026-12-01 15:24,Taylor,confirm arrival window,2026-12-01 16:00,booked,''')
write('worksheets/pilot-scorecard.csv','''metric,baseline_start,baseline_end,baseline_numerator,baseline_denominator,pilot_start,pilot_end,pilot_numerator,pilot_denominator,notes
eligible inquiries,,,,,,,,,Use consistent channel and business hours
assigned inquiries,,,,,,,,,Count unique requests
booked inquiries,,,,,,,,,Keep late bookings in their original inquiry cohort
completed appointments,,,,,,,,,Report unfinished visits separately
median meaningful response minutes,,,,,,,,,Record number of measurable responses in denominator and unanswered separately''')
write('worksheets/qa-matrix.csv','''id,change,scenario,expected,result,owner,evidence,rollback
QA-01,website form,valid synthetic request,One assigned CRM record and clear confirmation,,,,
QA-02,website form,required field missing,Visible field error and no CRM record,,,,
QA-03,phone,missed synthetic call,One callback task and no unapproved SMS,,,,
QA-04,schedule,reschedule synthetic appointment,Old reminder stops and new window confirms,,,,
QA-05,quote follow-up,reply or stop request,No scheduled follow-up sends,,,,''')
for asset in ('lead-journey.svg','style.css'):
 write('site/assets/'+asset,(P/'assets'/asset).read_text())


write('site/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join(f'  <url><loc>{esc(url)}</loc></url>\n' for url in sorted(urls))
      + '</urlset>')
write('site/robots.txt', f'User-agent: *\nAllow: /contractor-field-guide/\n\nSitemap: {BASE}sitemap.xml')
