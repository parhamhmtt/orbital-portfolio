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
logo = '''<svg viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><ellipse cx="24" cy="24" rx="24" ry="7" transform="rotate(-36 24 24)"/><path fill="white" d="M31 2Q31 12 21 12Q31 12 31 22Q31 12 41 12Q31 12 31 2"/></svg>'''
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
<body class="{slug}"><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="index.html">{logo}Orbital Archive</a>
<button id="menu" aria-expanded="false" aria-controls="nav">Menu ☰</button><nav id="nav">{navigation}</nav></header>
<main id="main">{content}</main>
<footer><span>University of Guilan · Rasht, Iran</span><a href="{github}">GitHub ↗︎</a><a href="mailto:amirmd.hemmati@gmail.com">Email ↗︎</a></footer>
</body></html>'''
    if slug in ('index','about'):
        html = html.replace('style.css', 'style.css?v=portrait')
    if slug == 'index':
        html = html.replace('app.js', 'app.js?v=fly')
        html = html.replace('</head>', """<link rel="modulepreload" href="universe.js?v=fly">
<link rel="modulepreload" href="assets/three.module.js">
<link rel="preload" as="image" href="assets/galaxy.webp"></head>""")
    html = html.replace('↗︎', '<span class="arrow" aria-hidden="true">→</span>')
    (root / f'{slug}.html').write_text(html)

def project_link(key):
    return f'<a href="{key}.html">{projects[key]["name"]} ↗︎</a>'

featured = ['auren-lane-detection', 'ParTab', 'screenplay-annotation-tool']
order = featured + [key for key in projects if key not in featured]
domains['Perception'] = ['auren-lane-detection', 'low-light-image-enhancement']
domains['Intelligence'] = ['screenplay-annotation-tool', 'Tehran-house-price-prediction']
group = {key: title for title, keys in domains.items() for key in keys}
projects[featured[0]]['summary'] = 'Lane perception for an autonomous robot'
filters = ''.join(f'<button data-domain="{name}" aria-pressed="{str(name=="All projects").lower()}">{name}</button>'
                  for name in ['All projects','Perception','Intelligence','Software','Hardware','Games'])

def action(key):
    return 'View case study' if key in cases else 'View project'

def node(key):
    name = projects[key]['name']
    return f'<button class="node" data-id="{key}" data-group="{group[key]}" aria-label="Inspect {name}" aria-pressed="false"><span>{name}</span></button>'

def preview(key):
    p = projects[key]
    image = {featured[0]:'road.webp', 'ParTab':'transfer.png'}.get(key, key+'.webp')
    return f'''<article data-preview="{key}" {'' if key==featured[0] else 'hidden'}>
    <a href="{key}.html"><img loading="lazy" src="assets/{image}" alt="{'Lane perception illustration' if image=='road.webp' else p['name']}">
    <strong>{p['name']}</strong> / {p['summary']} <b>{action(key)} ↗︎</b></a></article>'''

def row(key):
    p = projects[key]
    return f'''<div class="row" data-group="{group[key]}"><button data-id="{key}" aria-label="Preview {p['name']}" aria-pressed="false">{p['name']}</button><span>{p['category']}</span><a href="{key}.html" aria-label="Open {p['name']}">↗︎</a></div>'''

# Local WebP previews from the corresponding GitHub README files.
readme_images = {
    'AbaloneGame': 'Abalone opening position with two sets of marbles on a hexagonal board',
    'BankAccount': 'Account menu after a successful balance increase in a demo session',
    'Chess-Crusade': 'Opening board with both armies, the turn indicator, game log and chat panel',
    'MineSweeper': 'Partially revealed 10 × 10 Minesweeper board with adjacent mine counts',
    'Treasure-Hunt': 'Two-player Treasure Hunt board with visible traps, treasure and player abilities',
    'Twitter-GUI': 'Desktop login screen with username, password and sign-up controls',
    'screenplay-annotation-tool': 'Bilingual dialogue list and annotation controls in the Screenplay Annotation Tool',
    'ParTab': 'ParTab desktop file transfer interface',
    'auren-lane-detection': 'Auren dashboard with detected lanes and a bird’s-eye road model',
    'campus-route-planner': 'Campus Route Planner map and trip planning controls',
    'low-light-image-enhancement': 'Low-light image enhancement pipeline',
    'Tehran-house-price-prediction': 'R² comparison across prediction models',
    'DC-Tetris': 'Tetris circuit and game display',
    'ArmaCPU-VHDL-Implementation': 'ArmaCPU processor schematic',
    'Butterfly-Scape-VHDL': 'Still from the Butterfly Scape game demonstration',
}

def inspection(key):
    project = projects[key]
    image = ''
    if key in readme_images:
        image = f'<img class="readme" data-src="assets/previews/{key}.webp" alt="{readme_images[key]}" decoding="async">'
    return f"""<article class="inspection" id="view-{key}" hidden>
    <small>{project['category']}</small>
    <h2>{escape(project['name'])}</h2>{image}
    <p>{escape(project['description'])}</p>
    <div class="stack">{escape(project['stack'])}</div>
    <a href="{key}.html">{action(key)} ↗︎</a></article>"""

page('index','Orbital Archive',f'''
<section class="hero">
<div class="intro"><h1>Orbital Archive</h1><div class="byline">
<a class="portrait" href="{github}" aria-label="AmirMohammad Hemmati on GitHub" title="GitHub · @parhamhmtt"><img src="assets/amir-hemmati.jpg" width="460" height="460" alt=""></a>
<div><h2><a href="about.html">AmirMohammad Hemmati</a></h2>
<p>Computer vision, language and robotics.</p></div></div></div>
<details class="domains"><summary>All projects</summary><div class="filters">{filters}</div></details>
<div class="atlas" role="group" aria-label="Project stars" tabindex="0" aria-describedby="instructions">
<div class="universe" aria-hidden="true"><div class="spiral"></div><div class="dust"></div></div>
<p class="skip" id="instructions">Select a star to zoom in. Use plus and minus to zoom, arrow keys to pan and Escape to reset.</p>
<svg viewBox="0 0 800 600" aria-hidden="true">
<path d="M0 300H800 M400 0V600" stroke="#fff9"/>
<path d="M0 300H800 M400 0V600" stroke="#fffa" stroke-width="8" stroke-dasharray="1 13"/>
<path d="M365 281v-15h15 M420 266h15v15 M435 319v15h-15 M380 334h-15v-15" stroke="#fff" stroke-width="2" fill="none"/>
<ellipse cx="400" cy="300" rx="365" ry="283" stroke="#ffeaca88" stroke-dasharray="1 7" fill="none"/>
<path id="arc" d="M75 186Q180 35 360 12 M466 15Q660 60 730 186" fill="none"/>
<text fill="#fff" font-size="12" letter-spacing="4"><textPath href="#arc" startOffset="6%">COMPUTER VISION</textPath><textPath href="#arc" startOffset="56%">INTELLIGENCE</textPath></text>
</svg>
{''.join(node(key) for key in order)}
<div class="camera" role="group" aria-label="Galaxy controls">
<button id="motion" aria-label="Play rotation">▷</button>
<button id="out" aria-label="Zoom out" title="Zoom out (−)">−</button>
<button id="home" aria-label="Reset view" title="Reset view (Esc)">1×</button>
<button id="in" aria-label="Zoom in" title="Zoom in (+)">+</button>
<button id="fullscreen" aria-label="Enter fullscreen" title="Enter fullscreen">
<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M3 9V3H9M15 3H21V9M21 15V21H15M9 21H3V15"/></svg></button>
</div></div>
<div class="travel"><button id="prev" aria-label="Previous project">←</button>
<span id="count"></span><button id="next" aria-label="Next project">→</button></div>
<aside class="inspector" aria-label="Project details" hidden>
<button id="dismiss" aria-label="Close project and return to star system">×</button>
<div aria-live="polite">{''.join(inspection(key) for key in order)}</div></aside>
</section>''')

page('projects','Projects',f'''<section class="banner"><h1>Project index</h1><span>{len(projects)} projects</span></section>
<div class="catalog"><div class="filters">{filters}</div><div class="columns"><div>{''.join(row(key) for key in order)}</div>
<div class="preview" aria-live="polite">{''.join(preview(key) for key in order)}</div></div></div>''')

for key,p in projects.items():
    case = cases.get(key,{})
    title = case.get('title',p['name'])
    content = f'''<section class="study"><a href="projects.html#{key}">← All projects</a>
    <div class="heading"><h1>{escape(title)}</h1><p>{p['summary']}.</p></div>
    <div class="spread"><aside><a href="#overview">Overview</a>'''
    if case:
        content += '<a href="#pipeline">System pipeline</a>'
        content += ''.join(f'<a href="#section-{i}">{heading}</a>' for i,(heading,_) in enumerate(case['sections']))
    content += f'<a href="{github}/{key}">Source code ↗︎</a><p><strong>{p["category"]}</strong><br>{p["stack"]}</p></aside><div id="overview">'
    if 'image' in case:
        image, caption = case['image']
        content += f'<figure><a href="assets/{image}.png"><img src="assets/{image}.png" alt="{caption}"></a><figcaption><strong>Fig. 01</strong>　{caption}</figcaption></figure>'
    else:
        content += f'<div class="planet"><img src="assets/{key}.webp" alt=""></div>'
    content += f'</div></div><div class="chapter"><h2>Overview</h2><p>{p["description"]}</p></div>'
    if case:
        content += '<ol class="flow" id="pipeline">'+''.join(f'<li>{step}</li>' for step in case['flow'])+'</ol>'
        for i,(heading,body) in enumerate(case['sections']):
            content += f'<div class="chapter" id="section-{i}"><h2>{heading}</h2><p>{body}</p></div>'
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
page('about','About',f'''<section class="inner"><div class="identity"><img src="assets/amir-hemmati.jpg" width="460" height="460" alt="AmirMohammad Hemmati">
<div><small>About</small><h1>AmirMohammad Hemmati</h1>
<a href="{github}">@parhamhmtt ↗︎</a></div></div><p class="lead">I study computer engineering at the University of Guilan in Rasht, Iran. My work spans machine perception, language and the software that connects devices.</p>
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
