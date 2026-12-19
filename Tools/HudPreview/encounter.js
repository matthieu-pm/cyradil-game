const targets = [
  {name: 'Mira', x: 329, y: 555, w: 94, h: 190, key: 'E', action: 'Talk to Mira',
    side: 'Normal', level: 2, hp: 100, max: 100},
  {name: 'Aldric', x: 579, y: 480, w: 102, h: 191, key: 'E', action: 'Recruit Aldric',
    side: 'Recruitable', level: 5, hp: 105, max: 120},
  {name: 'Rowan', x: 439, y: 722, w: 138, h: 214, key: 'E', action: 'Talk to Rowan',
    side: 'Recruited', level: 7, hp: 94, max: 110},
  {name: 'Knuckle', x: 824, y: 565,
    side: 'Enemy', level: 6, hp: 84, max: 140, elite: true},
  {name: 'Thorn', x: 1046, y: 704,
    side: 'Enemy', level: 3, hp: 16, max: 42},
  {name: 'Training dummy', placement: 'left', x: 1124, y: 431, w: 154, h: 188, key: 'Space', action: 'Practice attack'},
  {name: 'Loot bag', x: 886, y: 929, w: 92, h: 81, key: 'E', action: 'Open loot bag'}
]

const badges = {
  Normal: '<path fill="#ffda54" d="M1 2h14v10H8l-5 3v-3H1Z"/><path fill="#744919" d="M4 6h2v2H4Zm3 0h2v2H7Zm3 0h2v2h-2Z"/>',
  Recruitable: '<path fill="#59b5ff" d="M5 1h6v4h4v6h-4v4H5v-4H1V5h4Z"/><path fill="#d2f3ff" d="M7 3h2v4h4v2H9v4H7V9H3V7h4Z"/>',
  Recruited: '<path fill="#79ffb0" d="M2 2h12v8h-2v2h-2v2H6v-2H4v-2H2Z"/><path fill="#175541" d="M7 4h2v2h2v2H9v2H7V8H5V6h2Z"/>',
  Enemy: '<path fill="#ff7469" d="M4 1h8v2h2v8h-3v3H5v-3H2V3h2Z"/><path fill="#37172a" d="M4 6h3v3H4ZM9 6h3v3H9ZM7 11h2v3H7Z"/>',
  Elite: '<path fill="#ffcd55" d="M1 3h2v2h2v2h1V4h1V1h2v3h1v3h1V5h2V3h2v6h-1v4H2V9H1Z"/><path fill="#fff3a7" d="M2 10h12v1H2Z"/><path fill="#ad3537" d="M7 7h2v2H7Z"/>'
}

function health(target) {
  const {name, side, level, hp, max, elite} = target
  return `<span class="overhead ${side.toLowerCase()} ${elite ? 'elite' : ''}">
    <span class="identity">
      <svg viewBox="0 0 16 16" shape-rendering="crispEdges">${badges[elite ? 'Elite' : side]}</svg>
      ${name}<span>Lv. ${level}</span>
    </span>
    <span class="life"><span style="width:${hp / max * 100}%"></span></span>
  </span>`
}

export function encounter() {
  return `<div class="encounter"><canvas class="avatar" width="420" height="476" aria-hidden="true"></canvas>${targets.map(t => {
    const label = t.side ? `${t.name}, ${t.elite ? 'Elite ' : ''}${t.side}, level ${t.level}, ${t.hp} of ${t.max} HP` : t.name
    if (!t.action) {
      return `<div role="img" aria-label="${label}" style="position:absolute;left:${t.x}px;top:${t.y}px">${health(t)}</div>`
    }
    return `<button type="button" class="target ${t.side ? 'person' : 'object'}"
      style="left:${t.x}px;top:${t.y}px;width:${t.w}px;height:${t.h}px"
      aria-label="${label}" aria-describedby="hint-${t.x}">
      ${t.side ? health(t) : '<span class="spark"></span>'}
      <span class="hint hint-${t.placement || 'above'}" role="tooltip" id="hint-${t.x}">
        <kbd>${t.key}</kbd>${t.action}
      </span>
    </button>`
  }).join('')}</div>`
}

export function enableHints(scene) {
  const layer = scene.querySelector('.encounter')
  const targets = layer.querySelectorAll('.target')
  let active
  function select(button) {
    active?.classList.remove('show-hint')
    active = button
    active?.classList.add('show-hint')
  }
  select(targets[targets.length - 1])
  for (const target of targets) {
    target.onpointerenter = e => {
      if (e.pointerType === 'mouse') select(target)
    }
    target.onpointerleave = e => {
      if (e.pointerType === 'mouse' && active === target) select()
    }
    target.onfocus = target.onclick = () => select(target)
    target.onblur = () => {
      if (active === target) select()
    }
  }
  scene.addEventListener('pointerdown', e => {
    if (!e.target.closest('.target')) select()
  })
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') select()
  })
}
