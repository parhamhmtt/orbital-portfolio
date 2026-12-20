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
  const spiral = atlas.querySelector('.spiral')
  const dust = atlas.querySelector('.dust')
  const motion = document.querySelector('#motion')
  const home = document.querySelector('#home')
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const positions = [[39,25],[80,40],[25,71],[62,21],[70,72],[13,39],[46,84],[85,61],[30,46],[55,66],[47,12],[35,60],[64,48],[17,56],[57,87]]
  const stars = buttons.map((node, i) => {
    const [x,y] = positions[i] || [50,50]
    const art = new Image()
    art.alt = ''
    art.src = 'assets/' + node.dataset.id + '.webp'
    node.prepend(art)
    return {node, x: x/100 - .5, y: y/100 - .5}
  })
  const camera = {x:0, y:0, zoom:1}
  let angle = 0
  let playing = !reduced.matches
  let inView = true
  let flight = null
  let focused = null
  let frame = 0
  let lastTime = 0
  let width, height
  const pointers = new Map()
  const clamp = (n, min, max) => Math.max(min, Math.min(n, max))

  // Rotate in the galaxy plane, then project its coordinates into the viewport.
  function project(star) {
    const cos = Math.cos(angle)
    const sin = Math.sin(angle)
    return {x: star.x*cos - star.y*sin, y: star.x*sin + star.y*cos}
  }

  function draw() {
    const {x,y,zoom} = camera
    const dx = -x * width * zoom
    const dy = -y * height * zoom
    spiral.style.transform = 'translate(' + dx + 'px,' + dy + 'px) scale(' + zoom + ') scaleY(' + height/width + ') rotate(' + angle + 'rad)'
    // Nearer stars travel farther across the field during a camera move.
    dust.style.transform = 'translate(' + dx*1.22 + 'px,' + dy*1.22 + 'px) scale(' + (1+(zoom-1)*1.25) + ') rotate(' + angle*.66 + 'rad)'
    for (const star of stars) {
      const node = star.node
      if (node.hidden) continue
      const position = project(star)
      const u = (position.x-x)*zoom
      const v = (position.y-y)*zoom
      node.style.transform = 'translate(-50%,-50%) translate(' + u*width + 'px,' + v*height + 'px)'
      node.classList.toggle('east', u < -.16 || (u > .02 && u < .18))
      node.tabIndex = Math.abs(u) > .49 || Math.abs(v) > .49 ? -1 : 0
      node.classList.toggle('below', v < -.29)
      node.classList.toggle('destination', focused === star && zoom > 1.65)
    }
    const label = Number(zoom.toFixed(1)) + '×'
    if (home.textContent !== label) home.textContent = label
    atlas.classList.toggle('closeup', zoom > 1.3)
  }

  function tick(time) {
    frame = 0
    const dt = lastTime ? Math.min(time-lastTime,50) : 0
    lastTime = time
    if (flight) {
      flight.elapsed += dt
      const t = Math.min(1, flight.elapsed/flight.duration)
      const eased = t*t*(3-2*t)
      for (const key of ['x','y','zoom']) {
        camera[key] = flight.start[key] + (flight.target[key]-flight.start[key])*eased
      }
      if (t === 1) flight = null
    } else {
      angle += dt * Math.PI / 90000
    }
    draw()
    schedule()
  }

  function schedule() {
    const rotate = playing && !pointers.size && !atlas.querySelector('.node:is(:hover,:focus-visible)')
    const active = inView && !document.hidden && (flight || rotate)
    if (active && !frame) frame = requestAnimationFrame(tick)
    if (!active) {
      cancelAnimationFrame(frame)
      frame = lastTime = 0
    }
  }

  function setRotation(value) {
    playing = value
    motion.textContent = playing ? 'Ⅱ' : '▷'
    motion.title = playing ? 'Pause rotation' : 'Play rotation'
    motion.setAttribute('aria-label',motion.title)
    schedule()
  }

  function move(target, duration) {
    const extent = Math.min(.47, (target.zoom-1)*.5)
    target.x = clamp(target.x,-extent,extent)
    target.y = clamp(target.y,-extent,extent)
    if (reduced.matches || !duration) {
      flight = null
      Object.assign(camera,target)
      draw()
    } else {
      flight = {start:{...camera}, target, duration, elapsed:0}
    }
    schedule()
  }

  function inspect(node) {
    select(node)
    setRotation(false)
    focused = stars.find(star => star.node === node)
    move({...project(focused),zoom:2.8}, 1050)
  }

  function reset() {
    focused = null
    move({x:0,y:0,zoom:1},650)
  }

  function zoomBy(factor, u=0, v=0, duration=260) {
    setRotation(false)
    const from = flight && flight.duration <= 260 ? flight.target : camera
    const zoom = clamp(from.zoom*factor,1,5)
    const delta = 1/from.zoom - 1/zoom
    move({x:from.x+u*delta,y:from.y+v*delta,zoom},duration)
  }

  for (const star of stars) {
    const node = star.node
    node.onclick = () => inspect(node)
    node.onfocus = () => {
      if (node.matches(':focus-visible') && camera.zoom > 1) {
        setRotation(false)
        move({...project(star),zoom:camera.zoom},0)
      }
      schedule()
    }
    for (const event of ['pointerenter','pointerleave','blur']) node.addEventListener(event, schedule)
  }
  filters.forEach(button => button.addEventListener('click',reset))
  function step(direction) {
    inspect(visible[(visible.indexOf(selected)+direction+visible.length)%visible.length])
  }
  document.querySelector('#prev').onclick = () => step(-1)
  document.querySelector('#next').onclick = () => step(1)
  motion.onclick = () => {
    focused = null
    if (!playing && (camera.zoom > 1 || flight)) reset()
    setRotation(!playing)
    draw()
  }
  home.onclick = reset
  document.querySelector('#out').onclick = () => zoomBy(1/1.35)
  document.querySelector('#in').onclick = () => zoomBy(1.35)
  document.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey || nav.classList.contains('open')) return
    if (['+','=','-'].includes(event.key)) zoomBy(event.key === '-' ? 1/1.35 : 1.35)
    else if (['Escape','0'].includes(event.key)) reset()
    else if (atlas.contains(event.target) && camera.zoom > 1 && event.key.startsWith('Arrow')) {
      event.preventDefault()
      const amount = .18/camera.zoom
      const x = Number(event.key === 'ArrowRight') - Number(event.key === 'ArrowLeft')
      const y = Number(event.key === 'ArrowDown') - Number(event.key === 'ArrowUp')
      move({x:camera.x+x*amount,y:camera.y+y*amount,zoom:camera.zoom},150)
    }
  })

  function anchor(clientX,clientY) {
    const rect = atlas.getBoundingClientRect()
    return [(clientX-rect.left)/width-.5,(clientY-rect.top)/height-.5]
  }
  atlas.addEventListener('wheel', event => {
    if (!event.deltaY || event.target.closest('.camera')) return
    if (event.deltaY > 0 && camera.zoom === 1 && !flight && !event.ctrlKey) return
    event.preventDefault()
    const delta = event.deltaY * (event.deltaMode ? 16 : 1)
    zoomBy(Math.exp(clamp(-delta*.002,-.5,.5)),...anchor(event.clientX,event.clientY),150)
  },{passive:false})

  function distance() {
    const [a,b] = pointers.values()
    return Math.max(1, Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY))
  }
  let dragged = false
  atlas.onpointerdown = event => {
    if (event.button !== 0 || event.target.closest('.camera')) return
    if (!pointers.size) dragged = false
    pointers.set(event.pointerId,event)
    schedule()
  }
  atlas.onpointermove = event => {
    const prev = pointers.get(event.pointerId)
    if (!prev) return
    const dx = event.clientX-prev.clientX
    const dy = event.clientY-prev.clientY
    if (!dragged && Math.hypot(dx,dy)<4) return
    const pinch = pointers.size === 2
    if (!pinch && camera.zoom === 1) return
    dragged = true
    atlas.setPointerCapture(event.pointerId)
    const oldDistance = pinch ? distance() : 1
    pointers.set(event.pointerId,event)
    if (pinch) {
      const [a,b] = pointers.values()
      zoomBy(distance()/oldDistance,...anchor((a.clientX+b.clientX)/2,(a.clientY+b.clientY)/2),0)
    } else {
      setRotation(false)
      move({x:camera.x-dx/width/camera.zoom,y:camera.y-dy/height/camera.zoom,zoom:camera.zoom},0)
    }
  }
  atlas.addEventListener('click',event => {
    if (dragged && event.detail && !event.target.closest('.camera')) event.stopPropagation()
  },true)
  function release(event) {
    pointers.delete(event.pointerId)
    schedule()
  }
  for (const type of ['pointerup','pointercancel']) window.addEventListener(type,release)
  reduced.onchange = () => {
    if (flight) move(flight.target,0)
    setRotation(!reduced.matches)
  }
  document.addEventListener('visibilitychange',schedule)
  new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; schedule() }).observe(atlas)
  new ResizeObserver(resize).observe(atlas)
  function resize() {
    width = atlas.clientWidth
    height = atlas.clientHeight - (matchMedia("(max-width:760px)").matches ? 50 : 0)
    draw()
  }
  resize()
  setRotation(playing)
}
