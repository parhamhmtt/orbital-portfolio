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
const buttons = [...document.querySelectorAll('[data-id]')]
const filters = [...document.querySelectorAll('[data-domain]')]
let visible = buttons
let selected
function select(button) {
  selected = button
  const id = button.dataset.id
  buttons.forEach(item => item.setAttribute('aria-pressed', String(item === selected)))
  document.querySelectorAll('.inspection').forEach(item => item.hidden = item.id !== 'view-' + id)
  document.querySelectorAll('[data-preview]').forEach(item => item.hidden = item.dataset.preview !== id)
  history.replaceState(null, '', '#' + id)
}
buttons.forEach(button => {
  button.onclick = () => select(button)
})
filters.forEach(filter => {
  filter.onclick = () => {
    filters.forEach(item => item.setAttribute('aria-pressed', String(item === filter)))
    visible = buttons.filter(button => {
      const row = button.closest('[data-group]')
      row.hidden = filter !== filters[0] && row.dataset.group !== filter.dataset.domain
      return !row.hidden
    })
    select(visible.includes(selected) ? selected : visible[0])
  }
})
if (buttons.length) select(buttons.find(button => button.dataset.id === location.hash.slice(1)) || buttons[0])

if (atlas) {
  const motion = document.querySelector('#motion')
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const positions = [[39,25],[80,40],[25,71],[62,21],[70,72],[13,39],[46,84],[85,61],[30,46],[55,66],[47,12],[35,60],[64,48],[17,56],[57,87]]
  let playing = false
  let inView = true
  let elapsed = 0
  let lastTime
  let frame
  function place() {
    buttons.forEach((node, i) => {
      const [x,y] = positions[i] || [50,50]
      const angle = elapsed * .00012
      node.style.left = x + 1.5 * (Math.cos(angle+i)-Math.cos(i)) + '%'
      node.style.top = y + 1.5 * (Math.sin(angle+i)-Math.sin(i)) + '%'
      node.classList.toggle('east', x < 30 || (x > 53 && x < 72))
    })
  }
  function tick(time) {
    if (lastTime) elapsed += time-lastTime
    lastTime = time
    place()
    frame = requestAnimationFrame(tick)
  }
  function refresh() {
    cancelAnimationFrame(frame)
    lastTime = null
    if (playing && inView && !document.hidden && !atlas.querySelector('.node:is(:hover,:focus-visible)')) frame = requestAnimationFrame(tick)
    motion.textContent = playing ? 'Ⅱ' : '▷'
    motion.title = playing ? 'Pause orbits' : 'Play orbits'
    motion.setAttribute('aria-label',motion.title)
  }
  function step(direction) {
    select(visible[(visible.indexOf(selected)+direction+visible.length)%visible.length])
  }
  document.querySelector('#prev').onclick = () => step(-1)
  document.querySelector('#next').onclick = () => step(1)
  buttons.forEach(node => {
    for (const event of ['pointerenter','pointerleave','focus','blur']) node.addEventListener(event,refresh)
  })
  motion.onclick = () => { playing = !playing; refresh() }
  reduced.onchange = () => { playing = false; refresh() }
  document.addEventListener('visibilitychange',refresh)
  new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; refresh() }).observe(atlas)
  place()
}
