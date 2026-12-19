import {armory, armor} from './weapons.js'
import {dress, paint, paintGear, hair, tones} from './heir.js?v=3'
import {wing} from './guild.js?v=2'
import {icon} from './icons.js?v=2'

const defaults = {
  level:8, stats:[0,0,0,8,0,0], name: 'Elara', Body: 1, Race: 0, Job: 0, Hair: 0, Color: 2, Tone: 1,
  Head: 1, Cape: 1, Torso: 1, Hands: 0, Feet: 0, Held: 0
}
export const identity = {
  Body: ['Male','Female'],
  Race: ['Human','Elf','Dwarf','Demonic','Dark elf'],
  Job: ['Mage','Warrior','Priest','Assassin','Archer'],
  Hair: ['Tousled','Long','Braid','Topknot','Windswept','Feathered'],
  Color: ['Chestnut','Raven','Honey','Copper','Silver','Indigo'],
  Tone: ['I','II','III','IV','V']
}
const labels = {Job:'Class', Hair:'Hair style', Color:'Hair color', Tone:'Skin tone', Head:'Headgear', Cape:'Cloak', Hands:'Gloves', Feet:'Boots', Held:'Weapon'}
export const pairs = [[0,2],[1,3],[2,0],[3,4],[4,3]]
const form = id => armory[id].kind
const key = 'guildkeeper.heir.v1'
const options = {...identity, ...armor, Held: armory.map(item => item.name)}
export const heir = {...defaults}
try {
  const saved = JSON.parse(localStorage.getItem(key))
  if (saved?.level === 1) Object.assign(heir,{level:1,stats:[0,0,0,0,0,0]})
  if (Array.isArray(saved?.stats) && saved.stats.length === 6 && saved.stats.every(n => Number.isInteger(n) && n >= 0)
    && saved.stats.reduce((a,b) => a+b,0) <= heir.level*5) heir.stats = saved.stats
  if (typeof saved?.name === 'string') heir.name = saved.name.slice(0,24)
  for (const [field, values] of Object.entries(options)) {
    if (Number.isInteger(saved?.[field]) && values[saved[field]]) heir[field] = saved[field]
  }
} catch {}

const starter = job => ({Head:3, Cape:3, Torso:0, Hands:0, Feet:0, Held:job})
const novice = () => ({...defaults,...starter(0),level:1,stats:[0,0,0,0,0,0]})
export const catalog = await fetch('stats.json').then(response => response.json())
const attributes = [
  ['Vitality','heart',n => (100+n*5)+' max HP'],
  ['Intelligence','mana',n => '+'+n*5+'% spell damage'],
  ['Agility','stamina',n => '+'+n+'% speed · +'+n*3+'% bow'],
  ['Strength','longsword',n => '+'+n*5+'% melee damage'],
  ['Luck','coins',n => '+'+n*5+'% loot and rarity'],
  ['Charm','mend',n => '+'+n*5+'% negotiation']
]
const skills = ['Ember bolt','Cleave','Sunstrike','Quick stab','Piercing arrow']
const slots = ['Held','Head','Cape','Torso','Hands','Feet']
const choiceArt = (field,i) => field === 'Job' ? armory[i].art : '<canvas width="48" height="52"></canvas>'
function choices(field, caption, style) {
  return `<div class="choice ${style}" data-field="${field}" role="group" aria-label="${caption}">
    <div class="field-title">${caption}<span></span></div>
    <div class="choices-row">${identity[field].map((value,i) =>
      `<button type="button" aria-label="${value}" title="${value}" data-index="${i}">${style === 'swatches' || field === 'Body' ? '' : choiceArt(field,i)}${['Job','Race','Body'].includes(field) ? '<span>'+value+'</span>' : ''}</button>`
    ).join('')}</div>
  </div>`
}
const arrow = (label,direction) => `<button type="button" aria-label="${label}" data-step="${direction}">${direction === 1 ? '▸' : '◂'}</button>`
function creatorView() {
  return `<div class="gallery">
    <div class="creator-top">
      <button type="button" class="leave">‹ Back</button>
      <h2>${wing}Heir to the Guild${wing}</h2>
      <button type="button" class="shuffle"><svg viewBox="0 0 16 16" aria-hidden="true" shape-rendering="crispEdges"><path fill="#ffe397" d="M2 1h12v1h1v12h-1v1H2v-1H1V2h1Z"/><path fill="#694033" d="M3 3h2v2H3zm8 0h2v2h-2zM7 7h2v2H7zm-4 4h2v2H3zm8 0h2v2h-2z"/></svg>Randomize</button>
    </div>
    <div class="stage">
      <canvas class="figure" width="216" height="286" aria-label="Character preview"></canvas>
      <div class="orbit">${arrow('Turn left',-1)}<button type="button" class="zoom" aria-pressed="false">Close-up</button>${arrow('Turn right',1)}</div>
      <button class="enter" type="button">Enter hall <span>▸</span></button>
      <output role="status"></output>
    </div>
    <section class="pack-frame creation-left">
      <h3>Appearance</h3>
      <div class="creation-fields">
        <label class="field-title">Name<input aria-label="Character name" maxlength="24" required placeholder="Name your heir" autocomplete="off"></label>
        ${choices('Body','Body','body-choice')}
        ${choices('Race','Race','faces')}
        ${choices('Hair','Hair style','cuts')}
        ${choices('Color','Hair color','swatches')}
        ${choices('Tone','Skin tone','swatches')}
      </div>
    </section>
    <section class="pack-frame creation-right">
      <h3>Class <small></small></h3>
      <div class="creation-fields">
        ${choices('Job','Class','classes')}
        <div class="attack-summary"></div>
        <div class="filters"><button type="button" class="show-stats">Stats <b></b></button><button type="button" class="show-gear">Equipment</button></div>
        <div class="attributes">
          <div class="field-title"><strong></strong><button type="button" class="refund">Reset points</button></div>
          ${attributes.map(([label,art]) => `<div class="attribute">${icon(art)}<div>${label}<small></small></div>
            <button type="button" aria-label="Decrease ${label}">−</button><b></b><button type="button" aria-label="Increase ${label}">+</button></div>`).join('')}
        </div>
        <div class="outfit" hidden>
          <div class="field-title">Gear preview <button type="button" class="kit">Starter gear</button></div>
          ${slots.map(slot => `<div class="outfit-slot"><span></span>${arrow('Previous '+(labels[slot] || slot),-1)}
            <label>${labels[slot] || slot}<select name="${slot}"></select></label>${arrow('Next '+(labels[slot] || slot),1)}</div>`).join('')}
        </div>
      </div>
    </section>
    <button class="start-over" type="button">New heir</button>
  </div>`
}

export function characterEditor(frame, equip) {
  const dialog = document.createElement('dialog')
  dialog.className = 'heir-editor'
  dialog.setAttribute('aria-label','Character creation')
  dialog.innerHTML = creatorView()
  document.body.append(dialog)
  const find = selector => dialog.querySelector(selector)
  const all = selector => Array.from(dialog.querySelectorAll(selector))
  const name = find('input')
  const figure = find('.figure')
  const edit = frame.querySelector('.g-head')
  const title = frame.querySelector('.g-name strong')
  const portrait = frame.querySelector('.g-face canvas')
  const hero = frame.querySelector('.avatar')
  const fields = all('.choice')
  const rows = all('.attribute')
  const gear = all('.outfit-slot')
  let creating, draft, angle, closeup, parts, revision = 0, renderId = 0
  let pending = false

  function updateWeapon(weapon) {
    heir.Held = armory.indexOf(weapon)
    if (!pairs[heir.Job].includes(weapon.kind)) heir.Job = weapon.kind
    title.textContent = title.title = heir.name
    title.parentElement.classList.toggle('long-name', heir.name.length > 6)
    edit.setAttribute('aria-label','Edit character and equipment for '+heir.name)
    frame.querySelector('.g-level').textContent = 'Lv. '+heir.level
    try { localStorage.setItem(key, JSON.stringify(heir)) } catch {}
    const request = ++renderId
    dress(heir).then(model => {
      if (request !== renderId) return
      paint(portrait,model,heir,true)
      paint(hero,model,heir,false)
    }).catch(error => { edit.title = error.message })
  }

  function draw() {
    if (!parts || pending) return
    pending = true
    requestAnimationFrame(() => {
      pending = false
      if (parts) paint(figure,closeup ? parts.filter(p => !p.weapon) : parts,draft,closeup,angle)
    })
  }
  async function renderModel() {
    const version = ++revision
    const model = await dress(draft)
    if (version !== revision) return
    parts = model
    draw()
  }
  async function thumbnail(canvas,field,i,version) {
    const look = {...draft,Head:3,[field]:i}
    const model = await dress(look)
    if (version === revision) paint(canvas,model.filter(p => !p.weapon),look,true,field === 'Hair' ? .85 : .2)
  }
  function showError(error) { find('output').textContent = error.message }
  function effects() {
    const remaining = draft.level*5-draft.stats.reduce((a,b) => a+b,0)
    find('.show-stats b').textContent = remaining
    find('.attributes strong').textContent = remaining+(remaining === 1 ? ' point' : ' points')+' left'
    find('.refund').disabled = remaining === draft.level*5
    rows.forEach((row,i) => {
      row.querySelector('b').textContent = draft.stats[i]
      row.querySelector('small').textContent = attributes[i][2](draft.stats[i])
      const [minus,plus] = row.querySelectorAll('button')
      minus.disabled = !draft.stats[i]
      plus.disabled = !remaining || draft.stats[i] >= 100
    })
    const kind = form(draft.Held)
    const power = slots.reduce((total,slot) => total+catalog[slot][draft[slot]][0],0)
    const bonus = kind === 4 ? 3*draft.stats[2] : 5*draft.stats[[0,2].includes(kind) ? 1 : 3]
    const damage = Math.round(([36,30,26,19,24][draft.Job]+power)*(100+bonus)/100)
    find('.attack-summary').innerHTML = '<strong>'+skills[[0,2].includes(kind) ? draft.Job : kind]+'</strong><span>'+damage+' dmg · '+[7.4,2.1,5.5,1.7,8.5][kind]+' m</span>'
  }
  function sync() {
    find('output').textContent = ''
    find('h3 small').textContent = 'Lv. '+draft.level
    renderModel().catch(showError)
    for (const group of fields) {
      const field = group.dataset.field
      group.querySelector('.field-title span').textContent = identity[field][draft[field]]
      group.querySelectorAll('button').forEach((button,i) => {
        button.setAttribute('aria-pressed',draft[field] === i)
        if (field === 'Color' || field === 'Tone') button.style.setProperty('--swatch','#'+(field === 'Color' ? hair : tones(draft.Race))[i])
        if (field === 'Race' || field === 'Hair') thumbnail(button.querySelector('canvas'),field,i,revision).catch(showError)
      })
    }
    for (const row of gear) {
      const select = row.querySelector('select')
      const slot = select.name
      if (!select.length || slot === 'Held') {
        select.replaceChildren()
        options[slot].forEach((value,i) => {
          if (slot !== 'Held' || pairs[draft.Job].includes(form(i))) select.add(new Option(value,i))
        })
      }
      select.value = draft[slot]
      const art = row.querySelector('span')
      if (slot === 'Held') art.innerHTML = armory[draft.Held].art
      else if ((slot === 'Head' || slot === 'Cape') && draft[slot] === 3) art.textContent = '–'
      else {
        const canvas = document.createElement('canvas')
        canvas.width = canvas.height = 42
        art.replaceChildren(canvas)
        paintGear(canvas,slot,draft[slot],draft.Body).catch(showError)
      }
    }
    effects()
  }
  function tab(stats) {
    find('.attributes').hidden = !stats
    find('.outfit').hidden = stats
    find('.show-stats').setAttribute('aria-pressed',stats)
    find('.show-gear').setAttribute('aria-pressed',!stats)
  }
  function zoom(enabled) {
    closeup = enabled
    find('.zoom').textContent = enabled ? 'Full body' : 'Close-up'
    find('.zoom').setAttribute('aria-pressed',enabled)
    figure.classList.toggle('closeup',enabled)
    figure.width = enabled ? 104 : 216
    figure.height = enabled ? 114 : 286
    draw()
  }
  function setup(create) {
    creating = create
    draft = create ? novice() : {...heir,stats:[...heir.stats]}
    name.value = draft.name
    name.setCustomValidity('')
    angle = .32
    parts = null
    zoom(false)
    tab(true)
    find('.start-over').textContent = create ? 'Reset heir' : 'New heir'
    find('.start-over').onclick = () => { setup(true); dialog.scrollTop = 0 }
    sync()
    history.replaceState(null,'',create ? '#guildkeeper/create' : '#guildkeeper/character')
  }
  function open(create = true) {
    setup(create)
    dialog.showModal()
    dialog.scrollTop = 0
  }
  edit.onclick = () => open(false)
  edit.onkeydown = event => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      open(false)
    }
  }
  find('.leave').onclick = () => dialog.close()
  dialog.onclose = () => {
    if (!dialog.open && ['#guildkeeper/create','#guildkeeper/character'].includes(location.hash)) history.replaceState(null,'','#guildkeeper')
  }
  name.oninput = () => name.setCustomValidity('')
  find('.enter').onclick = () => {
    name.setCustomValidity(name.value.trim() ? '' : 'Give your heir a name.')
    if (!name.reportValidity()) {
      name.scrollIntoView({block:'center'})
      return
    }
    Object.assign(heir,draft,{name:name.value.trim()})
    equip(armory[heir.Held],creating)
    dialog.close()
  }
  for (const group of fields) {
    group.onclick = event => {
      const choice = event.target.closest('button')
      if (!choice) return
      const field = group.dataset.field
      const value = Number(choice.dataset.index)
      if (draft[field] === value) return
      draft[field] = value
      if (field === 'Job' && (creating || !pairs[value].includes(form(draft.Held)))) draft.Held = value
      sync()
    }
  }
  find('.shuffle').onclick = () => {
    for (const field of ['Body','Race','Hair','Color','Tone']) draft[field] = Math.floor(Math.random()*identity[field].length)
    sync()
  }
  find('.show-stats').onclick = () => tab(true)
  find('.show-gear').onclick = () => tab(false)
  find('.refund').onclick = () => { draft.stats.fill(0); effects() }
  rows.forEach((row,i) => row.querySelectorAll('button').forEach((button,j) => {
    button.onclick = () => { draft.stats[i] += j ? 1 : -1; effects() }
  }))
  find('.kit').onclick = () => { Object.assign(draft,starter(draft.Job)); sync() }
  for (const row of gear) {
    const select = row.querySelector('select')
    select.onchange = () => {
      draft[select.name] = Number(select.value)
      sync()
    }
    for (const button of row.querySelectorAll('button')) button.onclick = () => {
      select.selectedIndex = (select.selectedIndex+Number(button.dataset.step)+select.length)%select.length
      select.onchange()
    }
  }
  for (const button of all('.orbit [data-step]')) button.onclick = () => {
    angle += Number(button.dataset.step)*Math.PI/4
    draw()
  }
  find('.zoom').onclick = () => { angle = .32; zoom(!closeup) }
  let start
  figure.onpointerdown = event => {
    start = {x:event.clientX,angle}
    figure.setPointerCapture(event.pointerId)
  }
  figure.onpointermove = event => {
    if (!start) return
    angle = start.angle+(event.clientX-start.x)*.02
    draw()
  }
  figure.onlostpointercapture = () => { start = null }
  return {open,close:() => dialog.close(),updateWeapon}
}
