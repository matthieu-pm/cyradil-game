import {icon} from './icons.js'

const weapons = [
  {name: 'Ash staff', color: '#36d5bd', art: icon('staff')},
  {name: 'Longsword', color: '#adcfff', art: icon('longsword')},
  {name: 'Sun scepter', color: '#ffcb58', art: icon('scepter')},
  {name: 'Dirk', color: '#d8a5ff', art: icon('dirk')},
  {name: 'Yew bow', color: '#a3d759', art: icon('bow')}
]

function legendary(id, name, color) {
  const art = `<svg viewBox="0 0 64 64" width="100%" height="100%" aria-hidden="true">
    <image href="weapons/${id}.png" x="21" y="-6" width="22" height="76" preserveAspectRatio="none"
      transform="rotate(45 32 32)" style="filter:drop-shadow(0 0 2px ${color})"/>
  </svg>`
  return {name, color, art}
}

const swords = [
  legendary(5, 'Voidblade', '#38f29a'),
  legendary(6, 'Fate of the Wanderer', '#4cc8ff'),
  legendary(7, 'Tear of the Divine Dragon', '#3fe0ff'),
  legendary(8, 'Revenge of the Phoenix', '#ff4a2a'),
  legendary(9, 'Sword of Forgotten Dreams', '#46f0d8'),
  legendary(10, 'Twilight Blade', '#ff2e3c'),
  legendary(11, 'Aurora Radiance', '#a77bff')
]

const gear = await fetch('gear.json').then(response => response.json())
const {variants, ...armor} = gear
export {armor}
export const armory = [
  ...weapons.map((item, kind) => ({...item, kind})),
  ...swords.map(item => ({...item, kind: 1, legendary: true})),
  ...variants.flatMap((names, kind) => names.map(name => ({...weapons[kind], name, kind})))
]

export function weaponPicker(initial, onEquip) {
  const picker = document.querySelector('#weapon-picker')
  const trigger = picker.querySelector('summary')
  const choices = new Map()
  function equip(weapon) {
    for (const [item, button] of choices) button.setAttribute('aria-pressed', item === weapon)
    trigger.innerHTML = `${weapon.art}<span>${weapon.name}</span>`
    trigger.title = 'Preview weapon · ' + weapon.name
    trigger.setAttribute('aria-label', trigger.title)
    picker.open = false
    onEquip(weapon)
  }
  for (const [label, items] of [['Weapons', armory.slice(0,5)], ['Legendary swords', armory.slice(5,12)]]) {
    const group = document.createElement('section')
    group.innerHTML = `<h2>${label}</h2>`
    for (const item of items) {
      const button = document.createElement('button')
      button.innerHTML = `${item.art}<span>${item.name}</span>`
      button.onclick = () => {
        equip(item)
        trigger.focus()
      }
      group.append(button)
      choices.set(item, button)
    }
    picker.querySelector('.choices').append(group)
  }
  document.addEventListener('keydown', event => {
    if (picker.open && event.key === 'Escape') {
      picker.open = false
      trigger.focus()
    }
  })
  document.addEventListener('pointerdown', event => {
    if (!picker.contains(event.target)) picker.open = false
  })
  picker.onfocusout = event => {
    if (event.relatedTarget && !picker.contains(event.relatedTarget)) picker.open = false
  }
  equip(initial)
  return {picker, equip}
}
