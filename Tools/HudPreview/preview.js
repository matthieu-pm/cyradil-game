import {heir, characterEditor} from './character.js?v=4'
import {armory, weaponPicker} from './weapons.js'
import {encounter, enableHints} from './encounter.js?v=3'
import {icon} from './icons.js?v=2'
import guild from './guild.js?v=2'
import {inventory} from './inventory.js?v=4'
import relic from './relic.js'
import wisp from './wisp.js'
import vellum from './vellum.js'
import astral from './astral.js'

const designs = [
  ['Guildkeeper', guild],
  ['Relic', relic],
  ['Wisp', wisp],
  ['Vellum', vellum],
  ['Astral', astral]
]
const sample = {
  hp: heir.level === 1 ? 100+heir.stats[0]*5 : 82, mana: 64, stamina: 91, xp: heir.level === 1 ? 0 : 46, potions: heir.level === 1 ? 0 : 3, icon, weapon: armory[heir.Held],
  spells: [
    {id: 'ember', name: 'Ember Bolt', color: '#ff722f', cost: 12, cooldown: 0},
    {id: 'frost', name: 'Ice Lance', color: '#57c5ff', cost: 16, cooldown: 0},
    {id: 'blink', name: 'Blink', color: '#b687ff', cost: 20, cooldown: 0},
    {id: 'mend', name: 'Mend', color: '#61e693', cost: 24, cooldown: 0}
  ]
}

const nav = document.querySelector('nav')
const compare = document.querySelector('#compare')
const main = document.querySelector('main')
const scale = new ResizeObserver(entries => {
  for (const {target, contentRect} of entries)
    target.style.setProperty('--scale', Math.min(contentRect.width / 990, contentRect.height / 810))
})
let current = 0

const frames = designs.map(([name, render], i) => {
  const title = `<small>0${i + 1}</small>${name}`
  const tab = document.createElement('button')
  tab.innerHTML = title
  tab.onclick = () => show(i)
  nav.append(tab)
  const frame = document.createElement('div')
  frame.className = 'frame'
  frame.innerHTML = `
    <div class="scene" role="img" aria-label="${name} HUD in the guild hall. Health 82, mana 64, stamina 91. Equipped spells include Ember Bolt, Ice Lance, Blink and Mend.">
      <div class="hud">
        ${render === guild ? encounter() : ''}
        <div class="overlay" ${render === guild ? '' : 'inert'}>${render(sample)}</div>
      </div>
    </div>
    <div class="caption">${title}</div>`
  const scene = frame.querySelector('.scene')
  if (render === guild) enableHints(scene)
  scale.observe(scene)
  return frame
})

const guildFrame = frames[0]
const creator = characterEditor(guildFrame, (weapon,creating) => {
  equip(weapon)
  pack.enterHall(creating)
})
const {picker, equip} = weaponPicker(sample.weapon, weapon => {
  const attack = guildFrame.querySelector('[data-action=attack]')
  attack.querySelector('.g-tile').innerHTML = weapon.art
  attack.style.setProperty('--glow', weapon.color)
  attack.setAttribute('aria-label', 'Basic attack · ' + weapon.name + ' (Space)')
  creator.updateWeapon(weapon)
  guildFrame.querySelector('.scene').setAttribute('aria-description', 'Basic attack with ' + weapon.name + ' (Space)')
})

const pack = inventory(guildFrame, sample, () => equip(armory[heir.Held]))
function show(index, grid = false) {
  creator.close()
  pack.close()
  current = (index + designs.length) % designs.length
  picker.hidden = grid || current !== 0
  picker.open = false
  main.classList.toggle('grid', grid)
  compare.setAttribute('aria-pressed', grid)
  frames.forEach((frame, i) => {
    nav.children[i].setAttribute('aria-pressed', !grid && current === i)
    frame.querySelector('.caption').hidden = !grid
    const scene = frame.querySelector('.scene')
    const layer = scene.querySelector('.encounter')
    if (layer) {
      layer.inert = grid
      frame.querySelector('.overlay').inert = grid
      scene.setAttribute('role', grid ? 'img' : 'group')
    }
    if (grid) {
      frame.setAttribute('role', 'button')
      frame.tabIndex = 0
      frame.onclick = () => show(i)
      frame.onkeydown = event => {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault()
          show(i)
          nav.children[i].focus()
        }
      }
    } else {
      frame.removeAttribute('role')
      frame.removeAttribute('tabindex')
      frame.onclick = frame.onkeydown = null
    }
  })
  main.replaceChildren(...(grid ? frames : [frames[current]]))
  window.scrollTo(0, 0)
  history.replaceState(null, '', '#' + (grid ? 'compare' : designs[current][0].toLowerCase()))
}
compare.onclick = () => show(current, !main.classList.contains('grid'))
document.addEventListener('keydown', event => {
  if (picker.open || event.metaKey || event.altKey || event.ctrlKey || document.querySelector('.heir-editor[open]')) return
  if (current === 0 && !main.classList.contains('grid') && !event.repeat) {
    if (event.key.toLowerCase() === 'c' && !pack.open) creator.open()
    if (event.key.toLowerCase() === 'i') pack.toggle()
    if (event.key.toLowerCase() === 'q') pack.drink()
  }
  if (pack.open) return
  if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
    show(current + (event.key === 'ArrowRight' ? 1 : -1))
    nav.children[current].focus()
  }
  if (event.key === 'Escape' && main.classList.contains('grid')) show(current)
  if (event.key.toLowerCase() === 'g') compare.click()
})
function openDesign() {
  if (['#guildkeeper/create','#guildkeeper/character'].includes(location.hash)) {
    const create = location.hash === '#guildkeeper/create'
    show(0)
    creator.open(create)
    return
  }
  if (location.hash === '#guildkeeper/inventory') {
    show(0)
    pack.toggle()
    return
  }
  const index = designs.findIndex(([name]) => name.toLowerCase() === location.hash.slice(1))
  show(Math.max(0, index), location.hash === '#compare')
}
window.addEventListener('hashchange', openDesign)
openDesign()
