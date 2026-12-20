// Three.js r186.1, locally bundled ES module. All scene distances use the same world units.
import * as THREE from './assets/three.module.js'

function randomStream(seed) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
}

// Sample the original arms by brightness. Each sample has an independent
// elevation, with a thicker stellar bulge near the core and a sparse outer halo.
function galaxy(image) {
  const size = 768
  const map = document.createElement('canvas')
  map.width = map.height = size
  const ctx = map.getContext('2d')
  ctx.drawImage(image,-.105*size,0,1.16*size,size)
  const pixels = ctx.getImageData(0,0,size,size).data
  const random = randomStream(127)
  const positions = [], colors = [], sizes = []
  function point(x,y,z,r,g,b,radius) {
    positions.push(x,y,z)
    colors.push(r,g,b)
    sizes.push(radius)
  }
  for (let i=0; i<480000; i++) {
    const x = random()-.63
    const y = .48-random()
    const radius = Math.hypot(x,y)
    if (radius > .47 || y < -.4+x*.32) continue
    const index = (Math.floor((.48-y)*size)*size + Math.floor((x+.63)*size))*4
    const r = pixels[index]/255, g = pixels[index+1]/255, b = pixels[index+2]/255
    const luminance = Math.max(r,g,b)
    if (random() > luminance*.92 || luminance < .045) continue
    const z = (random()+random()+random()-1.5)*(.34+1.18*Math.exp(-radius*14))
    const intensity = .36+.82*random()
    point(x*14,y*11,z, r*intensity,g*intensity,b*intensity,random()<.09 ? 8+random()*11 : .9+random()*2.2)
  }
  for (let i=0; i<6500; i++) {
    const a = random()*Math.PI*2
    const h = random()*2-1
    const radius = 19+random()*38
    const ring = Math.sqrt(1-h*h)*radius
    const v = .15+random()*.65
    point(ring*Math.cos(a),ring*Math.sin(a),radius*h,v*.8,v*.91,v,2+random()*6)
  }
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3))
  geo.setAttribute('tint',new THREE.Float32BufferAttribute(colors,3))
  geo.setAttribute('radius',new THREE.Float32BufferAttribute(sizes,1))
  const material = new THREE.ShaderMaterial({
    transparent:true, depthWrite:false, blending:THREE.AdditiveBlending,
    uniforms:{scale:{value:1}},
    vertexShader:`
      attribute vec3 tint;
      attribute float radius;
      uniform float scale;
      varying vec4 color;
      void main(){
        vec4 eye = modelViewMatrix * vec4(position,1.);
        gl_Position = projectionMatrix * eye;
        float size = scale * radius / max(2.,-eye.z);
        gl_PointSize = clamp(size,1.,38.);
        color = vec4(tint, min(size,1.) * (radius > 8. ? .19 : .98)
                 * smoothstep(.1,2.4,-eye.z));
      }`,
    fragmentShader:`
      varying vec4 color;
      void main(){
        vec2 d = gl_PointCoord * 2. - 1.;
        float glow = max(0.,1.-dot(d,d));
        gl_FragColor = vec4(color.rgb, color.a*glow*glow);
      }`
  })
  return new THREE.Points(geo,material)
}

// The original project illustrations supply the palette for each rocky surface.
function surface(image,seed) {
  const map = document.createElement('canvas')
  map.width = 512
  map.height = 256
  const ctx = map.getContext('2d')
  ctx.drawImage(image,0,0,512,256)
  const sample = ctx.getImageData(0,0,512,256).data
  const rgb = [0,0,0]
  let count = 0
  for (let i=0;i<sample.length;i+=4) {
    if (sample[i+3]<220 || Math.max(sample[i],sample[i+1],sample[i+2])<70) continue
    count++
    for (let j=0;j<3;j++) rgb[j] += sample[i+j]
  }
  const random = randomStream(81+seed)
  const grain = document.createElement('canvas')
  const brush = grain.getContext('2d')
  ctx.fillStyle = 'rgb('+rgb.map(v => Math.min(255,Math.round(v/Math.max(1,count)*1.32))).join(',')+')'
  ctx.fillRect(0,0,512,256)
  ctx.globalCompositeOperation = 'overlay'
  for (let n=8;n<=512;n*=2) {
    grain.width = n
    grain.height = n/2
    const data = brush.createImageData(n,n/2)
    for (let i=0;i<data.data.length;i+=4) {
      data.data.fill(random()*255,i,i+3)
      data.data[i+3] = 100
    }
    brush.putImageData(data,0,0)
    ctx.drawImage(grain,0,0,512,256)
  }
  const texture = new THREE.CanvasTexture(map)
  texture.colorSpace = THREE.SRGBColorSpace
  texture.wrapS = THREE.RepeatWrapping
  return texture
}

export async function createUniverse(atlas,stars) {
  const image = new Image()
  image.src = 'assets/galaxy.webp'
  await Promise.all([image.decode(), ...stars.map(s => s.node.querySelector('img').decode())])
  const renderer = new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
  const canvas = renderer.domElement
  canvas.setAttribute('aria-hidden','true')
  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(47,1,.012,90)
  const cloud = galaxy(image)
  scene.add(cloud)
  const sun = new THREE.DirectionalLight(0xffe6c6,3)
  sun.position.set(-5,5,3)
  const rim = new THREE.DirectionalLight(0x71edff,2)
  rim.position.set(4,1,-3)
  scene.add(sun,rim,new THREE.HemisphereLight(0xffedd2,0x39435c,.55))
  const sphere = new THREE.SphereGeometry(.125,48,32)
  const ringed = ['ParTab','low-light-image-enhancement','AbaloneGame','BankAccount','Butterfly-Scape-VHDL']
  stars.forEach((star,i) => {
    const texture = surface(star.node.querySelector('img'),i)
    const planet = new THREE.Mesh(sphere,new THREE.MeshStandardMaterial({map:texture,bumpMap:texture,bumpScale:.006,roughness:.89}))
    planet.position.set(star.x*12,-star.y*10,.42+.45*Math.sin(i*2.7))
    if (ringed.includes(star.node.dataset.id)) {
      for (const [inner,outer] of [[.155,.188],[.195,.221],[.226,.23]]) {
        const ring = new THREE.Mesh(new THREE.RingGeometry(inner,outer,96),
          new THREE.MeshBasicMaterial({color:0xe6c6a0,side:THREE.DoubleSide,transparent:true,opacity:.66}))
        ring.rotation.set(1.22,.4,.12)
        planet.add(ring)
      }
    }
    star.planet = planet
    scene.add(planet)
  })
  const orientation = new THREE.Quaternion()
  const rotation = new THREE.Quaternion()
  const axis = new THREE.Vector3()
  const projected = new THREE.Vector3()
  let overview
  function rotate(dx,dy) {
    const length = Math.hypot(dx,dy)
    if (!length) return
    axis.set(dy,dx,0).normalize()
    orientation.multiply(rotation.setFromAxisAngle(axis,-length)).normalize()
  }
  function direction(angle) {
    return orientation.clone().premultiply(rotation.setFromAxisAngle(axis.set(0,0,1),angle))
  }
  function resize(w,h) {
    camera.aspect=w/h
    overview = Math.max(12.4,13.8/camera.aspect)
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.65))
    renderer.setSize(w,h)
    cloud.material.uniforms.scale.value = Math.min(18,Math.max(9,h/44))*renderer.getPixelRatio()
  }
  function render(view,angle,lift,shiftX,shiftY) {
    // Offset the optical center so the planet and its label clear the inspector.
    camera.projectionMatrix.elements[8] = -2 * shiftX
    camera.projectionMatrix.elements[9] = 2 * shiftY
    camera.quaternion.copy(direction(angle))
    const distance = overview / view.zoom + lift
    camera.position.set(0,0,distance).applyQuaternion(camera.quaternion)
    camera.position.x += view.x*10
    camera.position.y += view.y*10
    camera.position.z += view.z*10
    camera.updateMatrixWorld()
    for (const star of stars) {
      star.planet.visible = !star.node.hidden
      if (!star.planet.visible) continue
      projected.copy(star.planet.position).project(camera)
      star.u = projected.x/2
      star.v = -projected.y/2
      star.behind = projected.z < -1 || projected.z > 1
    }
    renderer.render(scene,camera)
  }
  atlas.prepend(canvas)
  atlas.classList.add('spatial')
  return {render, resize, rotate, orientation, direction, get overview(){return overview}}
}
