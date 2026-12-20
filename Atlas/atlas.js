const $ = (s) => document.querySelector(s)
const icons = {
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  layers: 'M2 8l10-5 10 5-10 5zM2 12l10 5 10-5M2 16l10 5 10-5',
  book: 'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
  export: 'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  fit: 'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6',
  world:
    'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-10 10 0 20 10-10 0-20',
  home: 'M4 5l8-3 8 3v7q0 5-8 10-8-5-8-10zM12 6v11m-4-6h8',
}
function icon(name) {
  return (
    '<svg fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" width="18" height="18" viewBox="0 0 24 24"><path d="' +
    icons[name] +
    '"/></svg>'
  )
}
document
  .querySelectorAll('[data-icon]')
  .forEach((n) => (n.innerHTML = icon(n.dataset.icon)))
const canvas = $('canvas'),
  g = canvas.getContext('2d'),
  panel = $('#panel'),
  search = $('input'),
  results = $('#results'),
  tip = $('#tip')
const kinds =
  'capital port village town home fort guild pass shrine dungeon mine monster ruin boss secret wild quest'.split(
    ' ',
  )
const types = {
  home: 'Guild seat',
  quest: 'Quest giver',
  guild: 'Guild outpost',
  monster: 'Monster territory',
  boss: 'World boss',
  wild: 'Landmark',
  secret: 'Secret',
  under: 'Underground',
  sea: 'Maritime',
  trail: 'Trail',
}
const kind = (p) => types[p.kind] || p.kind[0].toUpperCase() + p.kind.slice(1)
const layers = {
  geography: true,
  biomes: true,
  'political borders': false,
  factions: false,
  settlements: true,
  roads: true,
  'maritime routes': true,
  'danger levels': false,
  quests: true,
  mines: true,
  'monster territories': true,
  dungeons: true,
  secrets: false,
}
const group = (p) =>
  ({
    under: 'dungeons',
    sea: 'maritime routes',
    road: 'roads',
    trail: 'roads',
    secret: 'secrets',
    dungeon: 'dungeons',
    boss: 'danger levels',
    monster: 'monster territories',
    quest: 'quests',
    mine: 'mines',
    pass: 'geography',
    wild: 'geography',
    ruin: 'dungeons',
    shrine: 'geography',
  })[p.kind] || 'settlements'
const folio = document.createElement('div')
folio.id = 'folio'
folio.innerHTML =
  $('.brand svg').outerHTML +
  '<strong>Cyradil</strong><small>WORLD SURVEY</small>'
const directory = document.createElement('div')
directory.id = 'directory'
$('main').insertBefore(folio, panel)
$('main').insertBefore(directory, panel)
const names = atlas.continents.map((c) => c.name)
const views = ['World', ...names, 'Briarwell']
directory.innerHTML =
  '<div>' +
  names
    .map(
      (n, i) =>
        '<button><span>' +
        ['I', 'II', 'III', 'IV'][i] +
        '</span>' +
        n +
        '</button>',
    )
    .join('') +
  '</div><button style="margin:auto">✧ &nbsp; Survey Briarwell</button><em>Pinch the chart to explore</em>'
directory
  .querySelectorAll('button')
  .forEach((el, i) => (el.onclick = () => go(i + 1)))
const library = [...atlas.places, ...village, ...atlas.routes]
const images = {}
for (const key of ['vellum', 'wash', 'relief', 'margins', 'marks', 'vale']) {
  const img = (images[key] = new Image())
  img.onload = () => schedule()
  img.src = key + (key === 'marks' ? '.png' : '.webp')
}
let width,
  height,
  dpr,
  view = 0,
  local = false,
  camera,
  fitZoom,
  frame,
  animation,
  hits = [],
  selected,
  routeHits = []
const xy = (x, y) => [
  (x - camera.x) * camera.z + width / 2,
  (y - camera.y) * camera.z + height / 2,
]
const from = (x, y) => [
  (x - width / 2) / camera.z + camera.x,
  (y - height / 2) / camera.z + camera.y,
]
function schedule() {
  if (!frame)
    frame = requestAnimationFrame(() => {
      frame = null
      render()
    })
}
function resize() {
  if (canvas.clientWidth < 80 || canvas.clientHeight < 110) return
  width = canvas.clientWidth
  height = canvas.clientHeight
  dpr = Math.min(devicePixelRatio, 2)
  canvas.width = width * dpr
  canvas.height = height * dpr
  const last = camera
  const factor = last?.z / fitZoom
  go(view, false)
  if (last && Number.isFinite(factor) && factor > 1.18) {
    camera = { ...last, z: Math.min(local ? 42 : 19, fitZoom * factor) }
    if (selected) details(selected, false)
  }
}
function move(target, smooth = true) {
  cancelAnimationFrame(animation)
  if (!smooth || matchMedia('(prefers-reduced-motion: reduce)').matches) {
    camera = target
    return schedule()
  }
  const start = camera,
    time = performance.now()
  function tick(now) {
    const t = Math.min(1, (now - time) / 450),
      u = 1 - (1 - t) ** 3
    camera = {
      x: start.x + (target.x - start.x) * u,
      y: start.y + (target.y - start.y) * u,
      z: start.z * (target.z / start.z) ** u,
    }
    schedule()
    if (t < 1) animation = requestAnimationFrame(tick)
  }
  animation = requestAnimationFrame(tick)
}
function go(i, smooth = true) {
  const wasLocal = local
  view = i
  local = i === 5
  fitZoom = Math.min(
    (width - 28) / (local ? 450 : 1600),
    (height - 42) / (local ? 350 : 940),
  )
  const [x, y, w, h] = local
    ? [-225, -175, 450, 350]
    : i
      ? atlas.continents[i - 1].frame
      : [0, 0, 1600, 940]
  const z = i ? Math.min((width - 44) / w, (height - 90) / h) : fitZoom
  move(
    { x: x + w / 2, y: y + h / 2 + (i ? 25 : 10) / z, z },
    smooth && wasLocal === local,
  )
  for (const [j, b] of [...$('nav').children].entries())
    b.classList.toggle('active', i === j)
  if (smooth) closePanel()
  if ($('nav').children[i])
    $('nav').children[i].scrollIntoView({ block: 'nearest', inline: 'nearest' })
}
views.forEach((v, i) => {
  const b = document.createElement('button')
  b.innerHTML = (i === 0 ? icon('world') : i === 5 ? icon('home') : '') + v
  b.onclick = () => go(i)
  $('nav').append(b)
})
function zoom(f, x = width / 2, y = height / 2, smooth = false) {
  const [a, b] = from(x, y)
  const z = Math.min(local ? 42 : 19, Math.max(fitZoom * 0.96, camera.z * f))
  move({ x: a - (x - width / 2) / z, y: b - (y - height / 2) / z, z }, smooth)
}
function stroke(path, color, w, dashes = []) {
  g.beginPath()
  path.forEach(([x, y]) => g.lineTo(...xy(x, y)))
  g.strokeStyle = color
  g.lineWidth = w
  g.setLineDash(dashes)
  g.stroke()
  g.setLineDash([])
}
function title(
  x,
  y,
  t,
  size,
  color = '#38271c',
  style = 'bold',
  halo = '#f7e5bad9',
  spacing = 0,
) {
  g.textAlign = 'center'
  g.textBaseline = 'middle'
  g.font = style + ' ' + size + 'px Baskerville, Georgia, serif'
  g.letterSpacing = spacing + 'px'
  g.strokeStyle = halo
  g.lineJoin = 'round'
  g.lineWidth = Math.max(2.8, size * 0.16)
  g.strokeText(t, x, y)
  g.fillStyle = color
  g.fillText(t, x, y)
  g.letterSpacing = '0px'
}
function render() {
  if (!camera) return
  const { z } = camera
  if (!selected) {
    camera.x = Math.max(
      local ? -225 : 0,
      Math.min(local ? 225 : 1600, camera.x),
    )
    camera.y = Math.max(local ? -175 : 0, Math.min(local ? 175 : 940, camera.y))
  }
  const portrait =
    width < 760 &&
    !local &&
    view === 0 &&
    height - 940 * z > 482 &&
    Math.abs(camera.y - 470) * z < 24
  $('main').classList.toggle('portrait', portrait)
  directory.hidden = folio.hidden = !portrait
  const [a, b] = xy(0, 0)
  const overview = !local && z < Math.max(1.38, fitZoom * 1.14) && view === 0
  g.setTransform(dpr, 0, 0, dpr, 0, 0)
  const paper = g.createRadialGradient(
    width * 0.46,
    height * 0.53,
    0,
    width * 0.46,
    height * 0.53,
    Math.hypot(width, height) * 0.58,
  )
  paper.addColorStop(0, '#f3e5be')
  paper.addColorStop(0.8, '#dfcb9f')
  paper.addColorStop(1, '#b49565')
  g.fillStyle = paper
  g.fillRect(0, 0, width, height)
  if (local && a - 225 * z > 148) {
    for (const [x, side] of [
      [(a - 225 * z) / 2, 0],
      [(width + a + 225 * z) / 2, 1],
    ]) {
      if (x < 62 || x > width - 62) continue
      title(x, height / 2 - 44, side ? 'N' : '✧', 24)
      title(x, height / 2, side ? 'The Mere' : 'Briarwell', 19)
      title(
        x,
        height / 2 + 26,
        side ? 'Flows south' : '120 plots',
        14,
        '#5e3a23',
        'italic',
      )
    }
  }
  hits = []
  routeHits = []
  if (local) {
    g.save()
    g.translate(a, b)
    g.scale(z, z)
    drawVillage(g, layers, z)
    g.restore()
  } else {
    for (const key of [
      'vellum',
      ...(layers.biomes ? ['wash'] : []),
      ...(layers.geography ? ['relief', 'margins'] : []),
    ]) {
      const img = images[key]
      if (img.naturalWidth) g.drawImage(img, a, b, 1600 * z, 940 * z)
    }
    if (
      z > 3 &&
      layers.geography &&
      layers.biomes &&
      images.vale.naturalWidth
    ) {
      g.globalAlpha = Math.min(1, (z - 3) / 2)
      g.drawImage(images.vale, ...xy(204, 186), 192 * z, 144 * z)
      g.globalAlpha = 1
    }
    if (layers['political borders']) {
      g.save()
      g.beginPath()
      for (const c of atlas.continents)
        for (const ring of [c.coast, ...c.lakes]) {
          g.moveTo(...xy(...ring[0]))
          for (const p of ring) g.lineTo(...xy(...p))
        }
      g.clip('evenodd')
      for (const l of atlas.borders) {
        stroke(l, '#ffecbbbc', 4)
        stroke(l, '#922f27', 2, [7, 4])
      }
      g.restore()
    }
    for (const l of atlas.routes) {
      if (
        !layers[group(l)] ||
        (overview && l.kind !== 'sea' && selected !== l && l.kind !== 'road')
      )
        continue
      const color = {
        sea: '#234e5c',
        trail: '#753e20',
        road: '#934729',
        under: '#512c5d',
      }[l.kind]
      const w =
        selected === l
          ? 4
          : overview && l.kind === 'road'
            ? 0.75
            : Math.min(3, 1.3 + z * 0.18)
      const dash = { sea: [2, 6], trail: [5, 4], road: [], under: [2, 4] }[
        l.kind
      ]
      g.lineCap = 'round'
      if (!overview || l.kind === 'sea')
        stroke(l.points, '#fff0bf93', w + 1.6, dash)
      stroke(l.points, color, w, dash)
      routeHits.push(l)
    }
  }
  const occupied = []
  function reserve(x, y, w, h, force = false) {
    if (
      !force &&
      (x - w < 6 ||
        x + w > width - 6 ||
        y - h < 6 ||
        y + h > height - 6 ||
        occupied.some(
          ([u, v, r, t]) => Math.abs(u - x) < w + r && Math.abs(v - y) < h + t,
        ))
    )
      return false
    occupied.push([x, y, w, h])
    return true
  }
  const label = (u, v, t, s, color, style, halo, track = 0) => {
    const [x, y] = xy(u, v)
    if (reserve(x, y, t.length * (s * 0.35 + track * 0.5), s * 0.61))
      title(x, y, t, s, color, style, halo, track)
  }
  if (!local && z > 3 && layers.geography) {
    for (const [x, y, t] of [
      [282, 231, 'Head of the Mere'],
      [323, 259, 'The Lime Hills'],
      [270, 261, 'The Old Chase'],
      [307, 291, 'Barrow Haugh'],
      [276, 280, 'Gleaners’ Plain'],
      [211, 190, 'Rime Stair'],
      [391, 232, 'Ismel Heath'],
      [685, 282, 'Toll Teeth'],
      [1109, 350, 'Clay Waste'],
      [1258, 386, 'Pump Ridge'],
      [1356, 468, 'Drowned Stands'],
      [696, 766, 'Listening Wall'],
      [570, 706, 'Tablet Grass'],
      [139, 601, 'Open Seam'],
    ]) {
      label(x, y, t, 14, '#483923', 'italic', '#efdaaabd', 1)
    }
  }
  if (overview) {
    for (const [i, [u, v]] of [
      [455, 252],
      [1242, 309],
      [666, 663],
      [190, 588],
    ].entries()) {
      const [x, y] = xy(u, v)
      const s = Math.max(12, Math.min(39, z * [34, 37, 29, 25][i]))
      const track = s * 0.16
      const text = names[i].toUpperCase()
      title(x, y, text, s, '#3c271c', 'bold', '#fff0c9df', track)
      reserve(x, y, text.length * s * 0.446, s * 0.6, true)
      hits.push({
        x,
        y,
        w: text.length * s * 0.44,
        h: s * 0.6,
        p: { name: names[i], continent: i },
      })
    }
  }
  if (!local) {
    atlas.polities.forEach(([realm, faction, x, y, c], i) => {
      const both = layers.factions && layers['political borders']
      if (layers['political borders']) label(x, y - 9 / z, realm, 16, c)
      if (layers.factions)
        label(x, y + (both ? 10 : -8) / z, faction, 15, c, 'italic')
    })
    if (layers.geography && (!overview || z > 0.38)) {
      for (const [u, v, t] of [
        [919, 450, 'THE BENT SOUND'],
        [1166, 835, 'IVORY DEEP'],
        [426, 590, 'Mail Sea'],
        [923, 187, 'First Strait'],
        [510, 213, 'Sea of Names'],
      ]) {
        label(
          u,
          v,
          t,
          Math.min(23, Math.max(12, z * 16)),
          '#224c51',
          'italic',
          '#c8d7baad',
          1.8,
        )
      }
      if (overview && width > 850)
        label(
          1116,
          744,
          'The water sings at dusk.',
          Math.max(15, 21 * z),
          '#453626',
          'italic',
          '#d8d1a588',
        )
    }
  }
  const ordered = (local ? village : atlas.places).filter(
    (p) =>
      layers[group(p)] &&
      (p === selected ||
        local ||
        selected?.stops?.includes(p.name) ||
        p.rank < 2 ||
        (p.rank === 2 &&
          (!overview || ['danger levels', 'secrets'].includes(group(p)))) ||
        z >= 4),
  )
  ordered.sort(
    (p, q) =>
      Number(q === selected) - Number(p === selected) ||
      Number(!!selected?.stops?.includes(q.name)) -
        Number(!!selected?.stops?.includes(p.name)) ||
      p.rank - q.rank ||
      Number(q.kind === 'capital') - Number(p.kind === 'capital'),
  )
  const visible = []
  for (const p of ordered) {
    if (overview && z < 0.38 && p !== selected && p.kind !== 'capital') continue
    const [x, y] = xy(p.x, p.y)
    if (x < -25 || y < -25 || x > width + 25 || y > height + 25) continue
    const major = ['capital', 'home'].includes(p.kind)
    const s =
      overview && z < 0.38
        ? 15
        : (major ? 36 : 25) * (overview ? Math.min(1, Math.max(0.69, z)) : 1)
    if (
      !reserve(
        x,
        y - s * 0.13,
        s * 0.38,
        s * 0.39,
        p === selected || (p.kind === 'home' && !selected),
      )
    )
      continue
    if (p === selected) {
      g.beginPath()
      g.arc(x, y - 4, s * 0.61, 0, Math.PI * 2)
      g.strokeStyle = '#7d2a16'
      g.lineWidth = 2
      g.stroke()
    }
    if (images.marks.naturalWidth)
      g.drawImage(
        images.marks,
        kinds.indexOf(p.kind) * 160,
        0,
        160,
        160,
        x - s / 2,
        y - s * 0.66,
        s,
        s,
      )
    hits.push({ x, y: y - 3, w: s * 0.52, h: s * 0.55, p })
    visible.push({ x, y, p, s, major })
  }
  for (const { x, y, p, s, major } of visible) {
    if (overview && z < 0.38 && p !== selected) continue
    const t = p.name + (layers['danger levels'] ? ' · ' + p.level : '')
    const font = Math.max(13, Math.min(18, 12 + z * 2)) + (major ? 2 : 0)
    g.font = 'bold ' + font + 'px Baskerville, Georgia, serif'
    const w = g.measureText(t).width * 0.5 + 4
    for (const [u, v] of [
      [x, y + s * 0.32 + 8],
      [x, y - s * 0.62 - 9],
      [x - w - s * 0.4, y - 4],
      [x + w + s * 0.4, y - 4],
    ]) {
      if (reserve(u, v, w, font * 0.56)) {
        title(
          u,
          v,
          t,
          font,
          p.kind === 'home' ? '#812c1a' : '#342319',
          'bold',
          '#f9e9c2ed',
        )
        hits.push({ p, x: u, y: v, w, h: font * 0.56 })
        break
      }
    }
  }
  const factor = local ? 1 : 5
  const n =
    [0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]
      .filter((n) => (n * z) / factor < 116)
      .pop() || 1
  $('#scale').innerHTML =
    n +
    (local ? ' m' : ' km') +
    '<div style="width:' +
    (n * z) / factor +
    'px"></div>'
}
function closePanel() {
  panel.hidden = true
  results.hidden = true
  tip.hidden = true
  selected = null
  document
    .querySelectorAll('[data-panel]')
    .forEach((b) => (b.ariaExpanded = 'false'))
  schedule()
}
function show(html) {
  panel.innerHTML = '<button id="close" aria-label="Close">×</button>' + html
  panel.hidden = false
  panel.scrollTop = 0
  $('#close').onclick = closePanel
}
function details(p, animate = true) {
  closePanel()
  if (p.continent !== undefined) return go(p.continent + 1)
  if (!!p.local !== local) go(p.local ? 5 : p.points ? 0 : p.c + 1, false)
  selected = p
  layers[group(p)] = true
  let z, x, y
  if (p.points) {
    const xs = p.points.map((q) => q[0]),
      ys = p.points.map((q) => q[1])
    const w = Math.max(...xs) - Math.min(...xs),
      h = Math.max(...ys) - Math.min(...ys)
    x = Math.min(...xs) + w / 2
    y = Math.min(...ys) + h / 2
    z = Math.max(
      fitZoom,
      Math.min(
        12,
        (width > 760 ? width - 480 : width - 46) / (w + 8),
        (height - 150) / (h + 10),
      ),
    )
  } else {
    x = p.x
    y = p.y
    z = Math.max(
      camera.z,
      local ? 9 : p.rank === 3 ? 10 : p.kind === 'home' ? 7 : 3.3,
    )
  }
  move(
    {
      x: x + (width > 760 ? 162 : 0) / z,
      y: y - (width > 760 ? 0 : height * 0.2) / z,
      z,
    },
    animate,
  )
  const meta = p.local ? 'Briarwell' : p.points ? 'Passage' : names[p.c]
  const faction =
    p.f === undefined
      ? ''
      : '<hr><small>' +
        atlas.polities[p.f][0] +
        '</small><p>' +
        atlas.polities[p.f][1] +
        '</p>'
  const actions =
    p.kind === 'home'
      ? '<button class="action" id="survey">' +
        (local ? 'Explore the Vale' : 'Survey Briarwell') +
        ' ↗</button>'
      : ''
  const nearby = local
    ? []
    : p.stops
      ? p.stops.map((name) => atlas.places.find((site) => site.name === name))
      : atlas.routes.filter((route) => route.stops.includes(p.name))
  show(
    '<small>' +
      meta +
      ' · ' +
      kind(p) +
      '</small><h2>' +
      p.name +
      '</h2>' +
      (p.level ? '<small>Levels ' + p.level + '</small>' : '') +
      '<p>' +
      p.note +
      '</p>' +
      actions +
      faction +
      (nearby.length
        ? '<hr><small>' + (p.points ? 'Stops' : 'Connections') + '</small>'
        : '') +
      nearby
        .map(
          (q, i) =>
            '<button data-link="' +
            i +
            '">' +
            q.name +
            ' <small>' +
            (q.level ? q.level + ' ' : '') +
            '↗</small></button>',
        )
        .join(''),
  )
  panel
    .querySelectorAll('[data-link]')
    .forEach((b) => (b.onclick = () => details(nearby[b.dataset.link])))
  if ($('#survey'))
    $('#survey').onclick = () => (local ? details(atlas.places[0]) : go(5))
}
const legend = [
  ['home', 'Inherited guild hall'],
  ['capital', 'Capital, town or fort'],
  ['port', 'Trading port'],
  ['guild', 'Guild branch'],
  ['quest', 'Quest giver'],
  ['mine', 'Mine or quarry'],
  ['dungeon', 'Dungeon'],
  ['ruin', 'Ancient ruin'],
  ['boss', 'Boss or monster territory'],
  ['wild', 'Natural landmark'],
  ['secret', 'Pass or secret'],
]
document.querySelectorAll('[data-panel]').forEach(
  (button) =>
    (button.onclick = () => {
      const active = button.ariaExpanded === 'true'
      closePanel()
      if (active) return
      button.ariaExpanded = 'true'
      const type = button.dataset.panel
      let html =
        '<small>Cartographer’s desk</small><h2>' + button.title + '</h2>'
      if (type === 'layers')
        html +=
          Object.entries(layers)
            .map(
              ([k, v]) =>
                '<label>' +
                k[0].toUpperCase() +
                k.slice(1) +
                '<input type="checkbox" name="' +
                k +
                '" ' +
                (v ? 'checked' : '') +
                '></label>',
            )
            .join('') +
          '<p>Zoom in for roads and smaller sites. The Briarwell survey covers village features only.</p>'
      if (type === 'legend') {
        html += legend
          .map(
            ([k, t]) =>
              '<div class="row"><i style="background:url(marks.png) -' +
              28 * kinds.indexOf(k) +
              'px 0/' +
              28 * kinds.length +
              'px"></i>' +
              t +
              '</div>',
          )
          .join('')
        html +=
          '<hr>' +
          [
            ['#cf8854', 'Road'],
            ['#cf8854', 'Trail'],
            ['#c4a0de', 'Underground'],
            ['#85c9db', 'Sea passage'],
            ['#ed685b', 'Border'],
          ]
            .map(
              ([c, t], i) =>
                '<div class="row"><i style="height:0;border-top:3px ' +
                (i === 0 ? 'solid' : i === 1 || i === 4 ? 'dashed' : 'dotted') +
                ' ' +
                c +
                '"></i>' +
                t +
                '</div>',
            )
            .join('') +
          '<hr>'
        html +=
          [
            ['#ebd096', 'Grassland & steppe'],
            ['#dfa555', 'Desert'],
            ['#91aa6e', 'Woodland & rainforest'],
            ['#739689', 'Taiga & wetland'],
            ['#dee4da', 'Ice & alpine tundra'],
          ]
            .map(
              ([c, t]) =>
                '<div class="row"><i style="height:12px;background:' +
                c +
                '"></i>' +
                t +
                '</div>',
            )
            .join('') +
          '<p>Levels indicate risk, never entry requirements. The world scale is referenced at the equator. Village numbers mark surveyed plots.</p>'
      }
      if (type === 'prints')
        html +=
          '<p>Full-resolution illustrated plates · JPEG</p>' +
          ['Cyradil', ...names]
            .map(
              (n, i) =>
                '<a href="plates/' +
                n +
                '.jpg" download>' +
                (i ? n : 'Cyradil · World') +
                icon('export') +
                '</a>',
            )
            .join('') +
          '<hr><a href="README.md" download>Field notes and design guide ↗</a>'
      show(html)
      panel.querySelectorAll('input').forEach(
        (box) =>
          (box.onchange = () => {
            layers[box.name] = box.checked
            schedule()
          }),
      )
    }),
)
function find() {
  const q = search.value.toLowerCase().trim()
  const records = [
    ...names.map((name, continent) => ({ name, continent })),
    ...library,
  ]
  const categories = {
    quests: 'quest',
    mines: 'mine',
    dungeons: 'dungeon',
    'monster zones': 'monster',
    'monster territories': 'monster',
    bosses: 'boss',
  }
  const category = Object.hasOwn(categories, q) && categories[q]
  const matches = records.filter((p) =>
    category
      ? p.kind === category
      : [
          p.name,
          kindSafe(p),
          p.c === undefined ? '' : names[p.c],

          p.f === undefined ? '' : atlas.polities[p.f].slice(0, 2).join(' '),
          p.note || '',
        ]
          .join(' ')
          .toLowerCase()
          .includes(q),
  )
  function kindSafe(p) {
    return p.kind ? kind(p) : 'Continent'
  }
  matches.sort((p, r) =>
    category
      ? parseInt(p.level) - parseInt(r.level)
      : Number(r.name.toLowerCase().includes(q)) -
        Number(p.name.toLowerCase().includes(q)),
  )
  results.innerHTML =
    matches
      .map(
        (p, i) =>
          '<button data-key="' +
          i +
          '">' +
          p.name +
          '<small>' +
          (p.level ? p.level + ' · ' : '') +
          (category ? (p.local ? 'Briarwell' : names[p.c]) : kindSafe(p)) +
          '</small></button>',
      )
      .join('') || '<p>No matching entries</p>'
  results.hidden = false
  results.scrollTop = 0
  results.querySelectorAll('button').forEach(
    (b) =>
      (b.onclick = () => {
        search.value = ''
        search.blur()
        details(matches[b.dataset.key])
      }),
  )
}
search.oninput = find
search.onfocus = find
search.onkeydown = (e) => {
  if (e.key === 'Enter' || e.key === 'ArrowDown') {
    e.preventDefault()
    const first = results.querySelector('button')
    if (e.key === 'Enter') first?.click()
    else first?.focus()
  }
}
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#finder')) results.hidden = true
})
function hit(x, y) {
  const found = hits.find(
    (h) => Math.abs(h.x - x) <= h.w && Math.abs(h.y - y) <= h.h,
  )
  if (found) return found.p
  return routeHits.find((l) =>
    l.points.slice(1).some(([u, v], i) => {
      const [a, b] = xy(...l.points[i]),
        [c, d] = xy(u, v)
      const t = Math.max(
        0,
        Math.min(
          1,
          ((x - a) * (c - a) + (y - b) * (d - b)) /
            ((c - a) ** 2 + (d - b) ** 2),
        ),
      )
      return Math.hypot(x - a - t * (c - a), y - b - t * (d - b)) < 6
    }),
  )
}
const fingers = new Map()
let drag = false
canvas.onpointerdown = (e) => {
  cancelAnimationFrame(animation)
  tip.hidden = true
  canvas.setPointerCapture(e.pointerId)
  fingers.set(e.pointerId, [e.offsetX, e.offsetY])
  drag = fingers.size > 1
  canvas.style.cursor = 'grabbing'
}
canvas.onpointermove = (e) => {
  const x = e.offsetX,
    y = e.offsetY
  const last = fingers.get(e.pointerId)
  if (last) {
    const dx = x - last[0],
      dy = y - last[1]
    if (!drag && Math.hypot(dx, dy) < 4) return
    drag = true
    const other = [...fingers.values()].find((p) => p !== last)
    if (other) {
      const [u, v] = other
      zoom(
        Math.hypot(x - u, y - v) /
          Math.max(1, Math.hypot(last[0] - u, last[1] - v)),
        u,
        v,
      )
    } else {
      camera.x -= dx / camera.z
      camera.y -= dy / camera.z
      schedule()
    }
    fingers.set(e.pointerId, [x, y])
    return
  }
  const p = hit(x, y)
  canvas.style.cursor = p ? 'pointer' : 'grab'
  tip.hidden = !p
  if (!p) return
  tip.innerHTML =
    p.name +
    '<small>' +
    (p.kind ? kind(p) : 'View continent') +
    (p.level ? ' · Lv. ' + p.level : '') +
    '</small>'
  tip.style.left = Math.min(x + 15, width - tip.offsetWidth - 12) + 'px'
  tip.style.top = Math.max(8, y - tip.offsetHeight - 9) + 'px'
}
canvas.onpointerleave = () => (tip.hidden = true)
canvas.onpointercancel = (e) => fingers.delete(e.pointerId)
canvas.onpointerup = (e) => {
  fingers.delete(e.pointerId)
  if (!drag) {
    const p = hit(e.offsetX, e.offsetY)
    if (p) details(p)
    else closePanel()
  }
  canvas.style.cursor = 'grab'
}
canvas.onwheel = (e) => {
  e.preventDefault()
  tip.hidden = true
  zoom(
    Math.exp(
      -Math.max(-180, Math.min(180, e.deltaY * (e.deltaMode ? 16 : 1))) *
        (e.ctrlKey ? 0.009 : 0.0025),
    ),
    e.offsetX,
    e.offsetY,
  )
}
$('#plus').onclick = () => zoom(1.6, width / 2, height / 2, true)
$('#minus').onclick = () => zoom(1 / 1.6, width / 2, height / 2, true)
$('#fit').onclick = () => go(view)
document.onkeydown = (e) => {
  if (e.key === 'Escape') {
    search.blur()
    closePanel()
    return
  }
  if (e.target === search) return
  if (e.key === '/') {
    e.preventDefault()
    search.focus()
  }
  if (['+', '=', '-'].includes(e.key))
    zoom(e.key === '-' ? 0.77 : 1.3, width / 2, height / 2, true)
  if (e.key.startsWith('Arrow') && results.hidden) {
    e.preventDefault()
    camera.x +=
      ((e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0) * 70) /
      camera.z
    camera.y +=
      ((e.key === 'ArrowUp' ? -1 : e.key === 'ArrowDown' ? 1 : 0) * 70) /
      camera.z
    schedule()
  }
}
window.addEventListener('resize', resize)
resize()
