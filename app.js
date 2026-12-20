const menu = document.querySelector('#menu')
const nav = document.querySelector('nav')
function showMenu(open) {
  nav.classList.toggle('open', open)
  menu.setAttribute('aria-expanded', String(open))
  menu.textContent = open ? 'Close ×' : 'Menu ☰'
}
menu.onclick = () => showMenu(!nav.classList.contains('open'))
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    showMenu(false)
    menu.focus()
  }
})
document.querySelector('#print')?.addEventListener('click', () => window.print())

const atlas = document.querySelector('.atlas')
if (atlas) initializeAtlas()

function initializeAtlas() {
  const nodes = [...atlas.querySelectorAll('.node')]
  const filters = [...document.querySelectorAll('[data-domain]')]
  const motion = document.querySelector('#motion')
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const paths = nodes.map(node => {
    const ring = atlas.querySelector('[data-ring="' + node.dataset.group + '"]')
    return {node, ring, length: ring.getTotalLength(), angle: Number(node.dataset.angle)}
  })
  let visible = nodes
  let selected = nodes[0]
  let playing = false
  let frozen = false
  let inView = true
  let frame
  let previousTime
  let offset = 0

  function position() {
    for (const {node, ring, length, angle} of paths) {
      if (node.hidden) continue
      const point = ring.getPointAtLength(length * ((angle + offset) % 360) / 360)
      const location = point.matrixTransform(ring.transform.baseVal.getItem(0).matrix)
      node.style.left = location.x / 7 + '%'
      node.style.top = location.y / 6 + '%'
      node.classList.toggle('right', (location.x > 370 && location.x < 530) || location.x < 170)
    }
  }
  function select(node) {
    selected = node
    for (const item of nodes) {
      const current = item === node
      item.setAttribute('aria-pressed', String(current))
      document.getElementById('view-' + item.dataset.id).hidden = !current
    }
    for (const ring of atlas.querySelectorAll('.track')) {
      ring.classList.toggle('highlight', ring.dataset.ring === selected.dataset.group)
    }
    document.querySelector('#counter').textContent =
      String(visible.indexOf(node) + 1).padStart(2, '0') + ' / ' + String(visible.length).padStart(2, '0')
    history.replaceState(null, '', '#' + node.dataset.id)
  }
  for (const filter of filters) {
    filter.onclick = () => {
      const group = filter.dataset.domain
      filters.forEach(item => item.setAttribute('aria-pressed', String(item === filter)))
      visible = nodes.filter(node => group === 'All' || node.dataset.group === group)
      nodes.forEach(node => node.hidden = !visible.includes(node))
      atlas.classList.toggle('filtered', group !== 'All')
      position()
      select(visible.includes(selected) ? selected : visible[0])
    }
  }
  function step(direction) {
    select(visible[(visible.indexOf(selected) + direction + visible.length) % visible.length])
  }
  document.querySelector('#prev').onclick = () => step(-1)
  document.querySelector('#next').onclick = () => step(1)
  function tick(time) {
    if (previousTime) offset += Math.min(time - previousTime, 50) * .002
    previousTime = time
    position()
    frame = requestAnimationFrame(tick)
  }
  function refresh() {
    cancelAnimationFrame(frame)
    previousTime = null
    if (playing && !frozen && inView && !document.hidden) frame = requestAnimationFrame(tick)
    const label = playing ? 'Pause orbits' : 'Play orbits'
    motion.textContent = playing ? 'Ⅱ' : '▷'
    motion.setAttribute('aria-label', label)
    motion.title = label
  }
  for (const node of nodes) {
    node.onclick = () => select(node)
    node.onfocus = node.onpointerenter = () => { frozen = true; refresh() }
    node.onblur = node.onpointerleave = () => { frozen = false; refresh() }
  }
  motion.onclick = () => { playing = !playing; refresh() }
  reduced.onchange = () => { playing = false; refresh() }
  document.addEventListener('visibilitychange', refresh)
  new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; refresh() }).observe(atlas)
  position()
  select(nodes.find(item => item.dataset.id === location.hash.slice(1)) || nodes[0])
}
