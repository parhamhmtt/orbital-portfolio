"""Generate portable HTML pages from the project archive. Run with python3 build.py."""
import json
from pathlib import Path
from html import escape

root = Path(__file__).parent
projects = json.loads((root / 'projects.json').read_text())
github = 'https://github.com/parhamhmtt'
domains = {
    'Software': ['ParTab', 'campus-route-planner', 'BankAccount', 'Twitter-GUI'],
    'Intelligence': ['auren-lane-detection', 'screenplay-annotation-tool', 'low-light-image-enhancement', 'Tehran-house-price-prediction'],
    'Games': ['Chess-Crusade', 'AbaloneGame', 'MineSweeper', 'Treasure-Hunt'],
    'Hardware': ['DC-Tetris', 'ArmaCPU-VHDL-Implementation', 'Butterfly-Scape-VHDL']
}
group = {key: title for title, keys in domains.items() for key in keys}
assert set(projects) == set(group)
cases = {
    'ParTab': {
        'flow': ['Host on Wi-Fi', 'Scan QR code', 'Transfer via HTTP', 'Sync over SSE'],
        'image': ('transfer', 'ParTab desktop interface for sharing files with nearby devices'),
        'sections': [
            ('Getting a phone onto the same page', 'Sending a file across a desk should take less work than setting up a shared drive. ParTab starts a threaded Python server on the computer. Its host page displays a QR code with the local address. Scanning it opens the transfer interface in the phone’s browser. Both devices need to be on the same local network.'),
            ('Separating files from events', 'The HTTP handler processes uploads and downloads. A separate event broker sends updates to connected browsers over Server-Sent Events. That separation lets a second device see a file arrive without repeatedly asking the server for a fresh listing.'),
            ('The boundary of a local network', 'A reachable address makes pairing quick, but other devices can share the network. The security module keeps track of approval state for secure mode. The repository also provides a packaged Windows build for hosts without Python.')
        ]
    },
    'auren-lane-detection': {
        'flow': ['Camera frame', 'HSV mask', 'Bird’s-eye view', 'Metric centerline'],
        'image': ('lanes', 'Auren robot dashboard with camera view, overhead lane mask and rolling world model'),
        'sections': [
            ('From paint to a path', 'For our 2026 RoboCup Iran Open urban robot, the steering system needed a path expressed relative to the vehicle. Auren isolates white paint with configurable HSV thresholds and transforms the road into a bird’s-eye view. This makes the relationship between the left and right edges easier to estimate.'),
            ('When one boundary disappears', 'The perception module pairs boundary candidates and estimates a centerline. Seeds from the preceding frame help it follow the same corridor. If only one edge survives, the system can recover from a single boundary and briefly retain previous geometry.'),
            ('Testing the geometry', 'Signed curvature describes which way the road turns. The repository includes tests for curve fitting, lane pairing and tracking. Those checks isolate geometric behavior from the rest of the robot’s control loop.')
        ]
    },
    'screenplay-annotation-tool': {
        'title': 'Persian Screenplay Sentiment Dataset & Classification',
        'flow': ['SRT subtitles', 'Identify speaker', 'Label dialogue', 'Review decisions'],
        'sections': [
            ('Defining the unit of analysis', 'A subtitle can contain a line of speech, a sound or a description of a scene. The annotation tool opens SRT files in a PySide6 desktop interface. Reviewers can mark descriptions separately and associate spoken lines with a character.'),
            ('Distinguishing speaker and utterance', 'The interface separates character sentiment from dialogue sentiment. It also supports pragmatic intent and offensive-language annotation. A reviewer can consult the video and paired Persian and English subtitles while making a decision.'),
            ('A reviewable dataset', 'Reviewers can import model suggestions as JSON, locate uncertain predictions and correct individual labels. Status filters surface incomplete lines. Each edit records the last editor and time. The linked implementation covers dataset preparation for Persian sentiment classification.')
        ]
    }
}
projects['auren-lane-detection']['description'] = 'Estimate a drivable centerline from a robot’s camera feed. Auren tracks lane boundaries and translates road markings into path geometry for autonomous steering.'
logo = '''<svg viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="24" cy="24" r="15"/><ellipse cx="24" cy="24" rx="24" ry="7" transform="rotate(-36 24 24)"/><circle cx="37" cy="12" r="3" fill="#b5ddff" stroke="none"/></svg>'''
nav = {'index':'Observatory','projects':'Projects','research':'Research','about':'About','resume':'Résumé'}

def page(slug, title, content, active=None):
    navigation = ''
    for key, label in nav.items():
        current = ' aria-current="page"' if key == (active or slug) else ''
        navigation += f'<a href="{key}.html"{current}>{label}{" ↗︎" if key=="resume" else ""}</a>'
    html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · AmirMohammad Hemmati</title>
<meta name="description" content="Orbital Archive — computer vision, intelligent systems and software projects by AmirMohammad Hemmati.">
<link rel="stylesheet" href="style.css"><script defer src="app.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="index.html">{logo}AmirMohammad Hemmati</a>
<button id="menu" aria-expanded="false" aria-controls="nav">Menu ☰</button><nav id="nav">{navigation}</nav></header>
<main id="main">{content}</main>
<footer><span>University of Guilan · Rasht, Iran</span><a href="{github}">GitHub ↗︎</a><a href="mailto:amirmd.hemmati@gmail.com">Email ↗︎</a></footer>
</body></html>'''
    html = html.replace('↗︎', '<span class="arrow" aria-hidden="true">→</span>')
    (root / f'{slug}.html').write_text(html)

def project_link(key):
    return f'<a href="{key}.html">{projects[key]["name"]} ↗︎</a>'

def atlas():
    tracks = ''
    nodes = ''
    filters = '<button aria-pressed="true" data-domain="All">All</button>'
    for i, (domain, keys) in enumerate(domains.items()):
        filters += f'<button data-domain="{domain}" aria-pressed="false">{domain}</button>'
        tracks += f'<ellipse class="track" data-ring="{domain}" cx="350" cy="300" rx="318" ry="{[152,203,139,227][i]}" transform="rotate({[-23,23,-54,60][i]} 350 300)"/>'
        for j,key in enumerate(keys):
            p = projects[key]
            name = p['name']
            nodes += f'''<button class="node" data-id="{key}" data-group="{domain}" data-angle="{[186,195,270,296][i]+j*360/len(keys)}" aria-pressed="{str(key=='ParTab').lower()}" aria-label="Inspect {name}, {domain}"><span>{name}</span></button>'''
    return f'''<div class="atlas" aria-label="Orbital project map" role="group">
    <img class="earth" src="assets/globe.webp" alt="">
    <svg viewBox="0 0 700 600" aria-hidden="true">{tracks}</svg>{nodes}
    <button id="motion" aria-label="Play orbits" title="Play orbits">▷</button></div>
    <div class="filters" aria-label="Filter by domain" role="group">{filters}</div>'''

def inspector(key):
    p = projects[key]
    return f'''<article class="inspection" id="view-{key}" {"" if key=="ParTab" else "hidden"}>
    <img alt="" src="assets/{key}.webp"><div><small>{group[key]} / {p['category']}</small>
    <h2>{p['name']}</h2><p>{p['summary']}</p></div><p>{p['description']}</p>
    <a class="cta" href="{key}.html">{"View case study" if key in cases else "View project"} ↗︎</a></article>'''

page('index','Orbital Archive',f'''
<section class="hero"><div class="intro"><small><i></i> Engineering portfolio</small>
<h1>Orbital <br>Archive<span>.</span></h1>
<p>I’m AmirMohammad Hemmati, a computer engineering student exploring machine learning, perception and software systems.</p>
<a class="directory" href="projects.html">All {len(projects)} projects <span class="round">↗︎</span></a></div>
{atlas()}</section>
<section class="inspector" aria-label="Project inspector">
<div class="bar"><small>Project inspector</small><span id="counter"></span><button id="prev" aria-label="Previous project">←</button><button id="next" aria-label="Next project">→</button></div>
<div aria-live="polite">{''.join(inspector(key) for key in projects)}</div></section>''')

directory = '<small>Orbital Archive</small><h1>Projects</h1>'
for domain,keys in domains.items():
    directory += f'<h2>{domain}</h2>'
    for key in keys:
        p = projects[key]
        directory += f'''<a class="row" href="{key}.html"><img loading="lazy" src="assets/{key}.webp" alt=""><b>{p["name"]}</b><span>{p["summary"]}</span>↗︎</a>'''
page('projects','Projects',f'<section class="inner">{directory}</section>')

for key,p in projects.items():
    case = cases.get(key,{})
    title = case.get('title',p['name'])
    content = f'''<section class="inner"><a href="projects.html">← Projects</a>
    <div class="heading"><div><small>{group[key]} / {p['category']}</small><h1>{escape(title)}</h1></div>
    <img src="assets/{key}.webp" alt=""></div>
    <p class="lead">{p['description']}</p><p>{p['stack']}</p>'''
    if 'image' in case:
        image, caption = case['image']
        content += f'<figure><a href="assets/{image}.png"><img src="assets/{image}.png" alt="{caption}"></a><figcaption>{caption} · <a href="{github}/{key}">Project repository ↗︎</a></figcaption></figure>'
    if case:
        content += '<ol class="flow">'+''.join(f'<li>{step}</li>' for step in case['flow'])+'</ol>'
        for heading,body in case['sections']:
            content += f'<h2>{heading}</h2><p>{body}</p>'
    content += f'<div class="actions"><a class="cta" href="{github}/{key}">Repository ↗︎</a>'
    if 'original' in p:
        content += f'<a href="{p["original"]}">Original by digised ↗︎</a>'
    siblings = domains[group[key]]
    related = siblings[(siblings.index(key)+1)%len(siblings)]
    content += f'</div><hr>More in {group[key]} · {project_link(related)}</section>'
    page(key,title,content,'projects')

page('research','Research',f'''<section class="inner"><small>Technical interests</small><h1>Research</h1>
<h2>How does a robot read a road?</h2><p>My interest in autonomous systems starts with intelligent perception. In Auren, a camera image becomes two road boundaries, then a centerline that a controller can follow. The interesting question is what geometry remains reliable when one boundary fades.</p>{project_link('auren-lane-detection')}
<h2>What can a model recover in low light?</h2><p>My computer vision work also explores learned image enhancement. A residual U-Net learns to restore detail from dim photographs. This raises a separate question for perception systems. Which details survive the transformation?</p>{project_link('low-light-image-enhancement')}
<h2>Whose sentiment does a subtitle express?</h2><p>In Persian natural language processing, I’m interested in how the definition of a training label shapes a classifier. Separating a character’s state from the sentiment in a line of dialogue makes that distinction available for review.</p>{project_link('screenplay-annotation-tool')}</section>''')
page('about','About',f'''<section class="inner"><small>About</small><h1>AmirMohammad Hemmati</h1><p class="lead">I study computer engineering at the University of Guilan in Rasht, Iran. My work spans machine perception, language and the software that connects devices.</p>
<h2>In the lab and classroom</h2><p>Through the AI and Robotics Scientific Association, I’ve organized technical workshops and managed a junior football robot team. I’ve also worked with students on digital circuits, database design, systems analysis and programming.</p>
<p>The archive brings together projects at different scales, from an eight-bit processor to a dialogue annotation tool for Persian films.</p>
<div class="actions"><a class="cta" href="resume.html">Résumé ↗︎</a><a href="{github}">GitHub ↗︎</a><a href="https://linkedin.com/in/amirmdhemmati">LinkedIn ↗︎</a></div></section>''')
page('resume','Résumé','''<section class="inner"><small>Résumé</small><h1>AmirMohammad Hemmati</h1>
<a href="mailto:amirmd.hemmati@gmail.com">amirmd.hemmati@gmail.com</a>
<div class="actions"><a class="cta" href="assets/resume.pdf" target="_blank" rel="noopener">Open PDF ↗︎</a><a download="AmirMohammad-Hemmati-CV.pdf" href="assets/resume.pdf">Download PDF ↓</a><button id="print">Print résumé</button></div>
<h2>Education</h2><p>University of Guilan · B.Sc. in Computer Engineering<br>September 2023 – February 2027 (expected) · GPA 18.21/20</p>
<p>Mirza Koochak Khan High School (NODET) · Mathematics and Physics<br>September 2020 – May 2023 · GPA 19.51/20</p>
<h2>Experience</h2><h3>Teaching assistant · University of Guilan</h3><p>System Analysis & Design and Database Design · September 2026 – present<br>Course projects, database assignments and mentoring on relational concepts.</p>
<h3>Data engineer · Gilan ICT Development Co.</h3><p>June – September 2026 · Designed and optimized MySQL databases through indexing and normalization.</p>
<h3>Head teaching assistant · Digital Circuit</h3><p>September 2025 – January 2026 · Led weekly problem-solving sessions and developed final projects.</p>
<h3>Teaching assistant · Advanced Programming</h3><p>September 2024 – January 2025 · Created projects covering object-oriented design, GUI development and Java sockets.</p>
<h3>AI and Robotics Scientific Association</h3><p>September 2024 – present · Workshop organizer and junior football robot team manager.</p>
<h2>Technical skills</h2><p>Python, C++, Java, PyTorch, TensorFlow, OpenCV, Scikit-learn, Jetson Nano, STM32, LiDAR, Linux, Git and Docker.</p>
<h2>Selected projects</h2><p><a href="ParTab.html">ParTab</a> · <a href="auren-lane-detection.html">Auren</a> · <a href="screenplay-annotation-tool.html">Persian screenplay annotation</a></p></section>''')
