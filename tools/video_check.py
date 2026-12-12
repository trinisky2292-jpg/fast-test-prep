#!/usr/bin/env python3
"""Is every lesson video still alive on YouTube? Lists dead links and lessons with no video.
It cannot tell whether a video teaches the lesson: it prints each lesson beside the video's real title so a person can read down the list.
Run: python3 tools/video_check.py [math|grammar ...]   (needs the internet; exit 1 if any link is dead)"""
import json, sys, urllib.request, urllib.parse, concurrent.futures as cf
def look(x):
    code, title, v = x
    if not v: return (code, title, 'NO VIDEO', '')
    u = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + v)
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20))
        return (code, title, 'OK', r.get('title', '') + ' [' + r.get('author_name', '') + ']')
    except urllib.error.HTTPError as e: return (code, title, 'DEAD' if e.code in (401, 403, 404) else 'COULD NOT CHECK', 'HTTP %s' % e.code)
    except Exception as e: return (code, title, 'COULD NOT CHECK', str(e)[:60])   # never counted as alive
dead = unknown = 0
for subject in ([a for a in sys.argv[1:] if a != '-v'] or ['math', 'grammar', 'writing']):
    b = json.load(open('data/books/%s.json' % subject))
    if 'topics' not in b: b = {'topics': [{'lessons': [{'code': 'L%s' % l['n'], 'title': l['title'], 'videoId': l.get('video', '')} for l in b.get('lessons', [])]}]}   # the essay book keeps its lessons in one list
    with cf.ThreadPoolExecutor(8) as ex: rows = list(ex.map(look, [(l['code'], l['title'], l.get('videoId', '')) for t in b['topics'] for l in t['lessons']]))
    print('==', subject, {k: sum(1 for r in rows if r[2] == k) for k in ('OK', 'NO VIDEO', 'DEAD', 'COULD NOT CHECK')})
    for r in rows:
        if r[2] != 'OK' or '-v' in sys.argv: print('  %-5s %-44s %s %s' % (r[0], r[1][:44], r[2], r[3][:70]))
    dead += sum(1 for r in rows if r[2] == 'DEAD'); unknown += sum(1 for r in rows if r[2] == 'COULD NOT CHECK')
if unknown: print('NOT VERIFIED:', unknown, 'links could not be checked. This is not an all-clear.')
sys.exit(1 if dead else 2 if unknown else 0)
