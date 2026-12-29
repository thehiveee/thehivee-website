#!/usr/bin/env python3
"""Builds the UK service pages and the service buttons on /uk.

To add, change or remove a service: edit tools/uk-services.json, then run
    python3 tools/build-uk.py
The header, form, footer and scripts are copied from uk/index.html, so edit those there.
Prices are read from uk/index.html too. This folder is not published (see .vercelignore).
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUB = os.path.join(ROOT, 'uk', 'index.html')
SITE = 'https://www.thehivee.co'
START, END = '<!-- services:start -->', '<!-- services:end -->'
MARK = '<!-- built by tools/build-uk.py -->'

services = json.load(open(os.path.join(ROOT, 'tools', 'uk-services.json'), encoding='utf-8'))


def esc(text):
    return html.escape(text, quote=False).replace("'", '&rsquo;')


def swap(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


def section(page, label):
    start = page.index(f'  <section data-screen-label="{label}"')
    return page[start:page.index('</section>\n', start) + len('</section>\n')]


PILL = ('<div style="font-size: 0.74rem; letter-spacing: 0.1em; text-transform: uppercase; color: var(--on-accent); '
        'background: var(--accent); display: inline-block; padding: 6px 12px; border-radius: 999px; '
        'margin-bottom: 18px; font-weight: 700;">{}</div>')
H2 = '<h2 style="font-family: \'Sora\', sans-serif; font-size: clamp(1.6rem, 4vw, 2rem); margin: 0; text-wrap: balance;">{}</h2>'
CARD_HOVER = 'style-hover="transform: scale(1.04); border-color: var(--accent-line); background: var(--surface-hi);"'


def cards(items):
    out = '    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap: 20px; max-width: 1100px; margin: 0 auto;">\n'
    for s in items:
        out += (f'      <a href="/uk/{s["slug"]}" style="display: block; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 24px; transition: transform 0.2s ease, border-color 0.2s ease, background 0.2s ease;" {CARD_HOVER}>\n'
                f'        <h3 style="font-family: \'Sora\', sans-serif; font-size: 1.15rem; margin: 0 0 8px; color: var(--ink);">{esc(s["name"])} <span aria-hidden="true">&rarr;</span></h3>\n'
                f'        <p style="font-size: 0.92rem; color: var(--muted); margin: 0;">{esc(s["card"])}</p>\n'
                '      </a>\n')
    return out + '    </div>\n'


def search_list(title, items, mark):
    rows = ''.join(f'<li style="display: flex; gap: 10px; padding: 11px 0; border-bottom: 1px solid var(--border); font-size: 0.95rem; color: var(--text);"><span aria-hidden="true" style="font-weight: 700;">{mark}</span> {esc(i)}</li>' for i in items)
    return (f'      <div style="border-radius: 14px; padding: 28px 26px; background: var(--surface); border: 1px solid var(--border);">\n'
            f'        <h3 style="font-family: \'Sora\', sans-serif; font-size: 1.05rem; margin: 0 0 12px; color: var(--ink);">{title}</h3>\n'
            f'        <ul style="list-style: none; margin: 0; padding: 0;">{rows}</ul>\n      </div>\n')


def service_page(hub, s):
    hero = section(hub, 'Hero')
    hero, n = re.subn(r'(<h1[^>]*>).*?( <em)', lambda m: m[1] + esc(s['headline']) + m[2], hero, flags=re.S)
    assert n == 1
    hero, n = re.subn(r'(<p style="max-width: 560px[^>]*>).*?</p>', lambda m: m[1] + esc(s['sub']) + '</p>', hero, flags=re.S)
    assert n == 1
    hero = swap(hero, 'href="#how"', 'href="/uk#how"')

    problem = ''.join(f'      <p style="color: var(--muted); font-size: 1.02rem; margin: 18px 0 0; text-wrap: pretty;">{esc(p)}</p>\n' for p in s['problem'])
    body = ('  <section data-screen-label="How jobs come in" style="padding: 84px 24px; background: var(--surface); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);">\n'
            '    <div style="max-width: 720px; margin: 0 auto; text-align: center;">\n'
            f'      {PILL.format(esc(s["problem_label"]))}\n      {H2.format(esc(s["problem_title"]))}\n{problem}    </div>\n  </section>\n\n')
    body += ('  <section data-screen-label="Searches" style="padding: 84px 24px;">\n'
             '    <div style="text-align: center; max-width: 640px; margin: 0 auto 40px;">\n'
             f'      {PILL.format("Your Ads")}\n      {H2.format(esc(s["search_title"]))}\n'
             f'      <p style="color: var(--muted); font-size: 1.02rem; margin: 18px 0 0; text-wrap: pretty;">{esc(s["search_intro"])}</p>\n    </div>\n'
             '    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 20px; max-width: 900px; margin: 0 auto;">\n'
             + search_list('Searches I&rsquo;d put you in front of', s['chase'], '✓') + search_list('Searches I&rsquo;d block', s['block'], '✕')
             + '    </div>\n  </section>\n\n')
    items = ''.join('      <div style="padding: 24px; border-radius: 10px; border: 1px solid var(--border);">\n'
                    f'        <h3 style="font-family: \'Sora\', sans-serif; font-size: 1rem; margin: 0 0 8px; color: var(--ink);">{esc(a)}</h3>\n'
                    f'        <p style="font-size: 0.9rem; color: var(--muted); margin: 0;">{esc(b)}</p>\n      </div>\n' for a, b in s['site'])
    body += ('  <section data-screen-label="Your website" style="padding: 20px 24px 84px;">\n'
             f'    <div style="text-align: center; max-width: 640px; margin: 0 auto 40px;">\n      {PILL.format("Your Website")}\n      {H2.format(esc(s["site_title"]))}\n    </div>\n'
             f'    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr)); gap: 20px; max-width: 1100px; margin: 0 auto;">\n{items}    </div>\n  </section>\n\n')

    pricing = section(hub, 'Pricing')
    notes = pricing.index('    <p style="text-align: center; font-size: 0.85rem;')
    more_info = 'See how the 15% works, what counts towards the 5, and who pays for the ads'
    pricing = pricing[:notes]
    if s.get('flat_fee'):  # no percentage of sales for this service
        pricing = swap(pricing, 'Or 15% in any month I bring you £7,000 or more in sales. Starts', 'A flat fee, with no percentage on top. Starts')
        more_info = 'See what counts towards the 5 and who pays for the ads'
    pricing += f'    <p style="text-align: center; font-size: 0.95rem; margin: 24px auto 0;"><a href="/uk#pricing" style="color: var(--ink); text-decoration: underline;">{more_info}</a></p>\n  </section>\n'

    contact = section(hub, 'Contact')
    contact = swap(contact, 'value="New UK enquiry from thehivee.co/uk"', f'value="New UK {html.escape(s["name"])} enquiry from thehivee.co/uk/{s["slug"]}"')
    contact, n = re.subn(r'    <div data-field="trade">.*?</div>\n', f'    <input type="hidden" name="trade" value="{html.escape(s["name"])}">\n', contact, flags=re.S)
    assert n == 1

    others = [o for o in services if o['slug'] != s['slug']]
    more = ''
    if others:
        more = ('  <section data-screen-label="Other services" style="padding: 64px 24px; border-top: 1px solid var(--border);">\n'
                f'    <div style="text-align: center; margin: 0 auto 32px;">{H2.format("Do Something Else?")}</div>\n{cards(others)}  </section>\n\n')

    first = hub.index('  <section data-screen-label="Hero"')
    head, foot = hub[:first], hub[hub.index('  <footer'):]
    head, n = re.subn(r'<title>.*?</title>', f'<title>thehivee | {esc(s["title"])}</title>\n<meta name="description" content="{html.escape(s["description"])}">', head)
    assert n == 1
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>\n', '', head)
    head, n = re.subn(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE}/uk/{s["slug"]}">', head)
    assert n == 1
    logo = head.index('<picture>'); end = head.index('</picture>', logo) + len('</picture>')
    head = head[:logo] + '<a href="/uk" aria-label="thehivee UK home">' + head[logo:end] + '</a>' + head[end:]
    return head.replace('<head>\n', f'<head>\n{MARK}\n', 1) + hero + '\n' + body + pricing + '\n' + contact + '\n' + more + foot


hub = open(HUB, encoding='utf-8').read()
a, b = hub.index(START) + len(START), hub.index(END)
hub = hub[:a] + '\n' + cards(services) + '    ' + hub[b:]
open(HUB, 'w', encoding='utf-8').write(hub)

folder = os.path.join(ROOT, 'uk')
for name in os.listdir(folder):  # clear out services that were removed from the list
    path = os.path.join(folder, name)
    if name.endswith('.html') and MARK in open(path, encoding='utf-8').read(400):
        os.remove(path)
for s in services:
    open(os.path.join(folder, s['slug'] + '.html'), 'w', encoding='utf-8').write(service_page(hub, s))
    print('/uk/' + s['slug'])
