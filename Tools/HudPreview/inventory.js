import {heir, identity, pairs, catalog as stats} from './character.js?v=4'
import {dress, paint, paintGear} from './heir.js?v=3'
import {armor, armory} from './weapons.js'
import {wing} from './guild.js?v=2'

const slots = {Head:'Head', Torso:'Torso', Feet:'Feet', Held:'Weapon', Cape:'Cloak', Hands:'Hands'}
const optional = slot => slot === 'Head' || slot === 'Cape'
const tiers = ['Common','Uncommon','Rare','Epic','Legendary']
const colors = ['#d3c8b7','#78e7a1','#69c8ff','#d7a1ff','#ffbf58']
const starter = {
  Head:[5,8,3], Cape:[20,25,15], Torso:[60,30,180], Hands:[10,3,30], Feet:[20,10,40],
  Held:[30,50,25,10,20,60,40,80,60,40,50,50]
}
const base = {Head:8,Cape:20,Torso:70,Hands:12,Feet:22}
const kg = value => (value/10).toFixed(1)+' kg'
const signed = value => value > 0 ? '+'+value : String(value)
const statLabels = ['Damage','Haste','Speed']
const maxHealth = () => 100+heir.stats[0]*5

function gear(slot,id) {
  if (optional(slot) && id === 3) return null
  const weapon = slot === 'Held' && armory[id]
  const [damage,haste,speed,tier] = stats[slot][id]
  const weight = base[slot] ?? starter.Held[weapon.kind]
  return {
    slot,id,name:weapon ? weapon.name : armor[slot][id], group:'Gear',count:1,
    values:[damage,haste,speed],tier:weapon.legendary ? 4 : tier,
    weight:starter[slot][id] ?? Math.max(1,Math.floor(weight*(100-4*speed)/100))
  }
}

function samplePack() {
  const items = [
    ['Head',23],['Held',5],['Torso',25],['Feet',20],['Cape',17],['Hands',21],
    ['Held',2],['Head',28],['Held',4],['Cape',2],['Held',3],['Held',41]
  ].map(([slot,id]) => gear(slot,heir[slot] === id ? 0 : id))
  return items.concat([
    {group:'Potions',name:'Minor health potion',icon:'potion',heal:30,count:2,weight:3,tier:0},
    {group:'Potions',name:'Greater health potion',icon:'potion',heal:60,count:1,weight:5,tier:1},
    {group:'Materials',name:'Goblin tooth',icon:'tooth',count:6,weight:1,tier:0},
    {group:'Materials',name:'Iron band',icon:'band',count:2,weight:15,tier:0},
    {group:'Materials',name:'Wolf pelt',icon:'pelt',count:2,weight:20,tier:0}
  ])
}

export function inventory(frame, sample, refresh) {
  const {icon} = sample
  const bag = heir.level === 1 ? [] : samplePack()
  const modal = document.createElement('dialog')
  modal.className = 'inventory'
  modal.setAttribute('aria-label','Inventory')
  modal.innerHTML = `
    <div class="pack-frame">
      <div class="pack-title">
        <h2>${wing}Inventory${wing}</h2>
        <span class="gold">${icon('coins')}348</span>
        <span class="burden">${icon('bag')}<span></span></span>
        <button class="dismiss" aria-label="Close inventory" title="Close (Esc)">×</button>
      </div>
      <div class="pack-body">
        <section class="loadout" aria-label="Equipped gear">
          <div class="pack-name"><strong></strong><span></span></div>
          <div class="mannequin">
            <canvas width="186" height="270" aria-label="Equipped character"></canvas>
            <div class="worn"></div>
            <div class="turn">
              <button aria-label="Turn left">◂</button><span>◆</span><button aria-label="Turn right">▸</button>
            </div>
          </div>
          <div class="totals" aria-label="Equipped stats"></div>
        </section>
        <section class="contents" aria-label="Pack">
          <div class="filters">${['All','Gear','Potions','Materials'].map(g => '<button>'+g+'</button>').join('')}</div>
          <div class="items"></div>
          <div class="detail"></div>
        </section>
      </div>
      <div class="pack-foot">
        <span class="pack-hp">${icon('heart')}<span></span></span>
        <output role="status"></output><button class="undo" hidden>Undo drop</button>
        <button class="quick"><kbd>Q</kbd> Drink</button>
        <button class="exit"><kbd>Esc</kbd> Close</button>
      </div>
    </div>`
  document.body.append(modal)
  const find = selector => modal.querySelector(selector)
  const bagButton = frame.querySelector('[data-action=bag]')
  const potion = frame.querySelector('[data-action=potion]')
  frame.querySelectorAll('.g-dock button:not([data-action=potion])').forEach(button => button.inert = true)
  bagButton.title = 'Inventory (I)'
  const worn = Object.fromEntries(Object.keys(slots).map(slot => [slot,gear(slot,heir[slot])]))
  let selected = bag[0], filter = 'All', angle = .33, revision = 0, cooldown = 0, dropped
  const equipped = item => item && worn[item.slot] === item
  const visible = () => bag.filter(item => filter === 'All' || item.group === filter)
  const potions = () => bag.filter(item => item.heal)
  const canEquip = item => item.slot !== 'Held' || pairs[heir.Job].includes(armory[item.id].kind)
  function message(text) {
    find('output').textContent = text
  }
  async function drawCharacter() {
    const version = ++revision
    const parts = await dress(heir)
    if (version === revision) paint(find('.mannequin canvas'),parts,heir,false,angle)
  }
  find('.turn').querySelectorAll('button').forEach((button,i) => {
    button.onclick = () => {
      angle += (i ? 1 : -1)*Math.PI/4
      drawCharacter()
    }
  })

  function tile(item, slot) {
    const button = document.createElement('button')
    button.className = 'item'
    if (slot) button.dataset.label = slots[slot]
    if (!item) {
      button.disabled = true
      button.setAttribute('aria-label','Empty '+slots[slot])
      return button
    }
    button.style.setProperty('--tone',colors[item.tier])
    button.setAttribute('aria-label',(slot ? 'Equipped '+slots[slot]+' · ' : '')+item.name)
    button.title = item.name
    button.setAttribute('aria-pressed',selected === item)
    if (item.icon) button.innerHTML = icon(item.icon)
    else if (item.slot === 'Held') button.innerHTML = armory[item.id].art
    else {
      const canvas = document.createElement('canvas')
      canvas.width = canvas.height = 48
      button.append(canvas)
      paintGear(canvas,item.slot,item.id,heir.Body)
    }
    if (item.heal === 60) button.classList.add('greater')
    if (item.count > 1) button.insertAdjacentHTML('beforeend','<b>'+item.count+'</b>')
    button.onclick = () => {
      find('.item[aria-pressed=true]')?.setAttribute('aria-pressed',false)
      selected = item
      button.setAttribute('aria-pressed',true)
      message('')
      detail()
    }
    return button
  }

  function detail() {
    const pane = find('.detail')
    if (!selected) {
      pane.innerHTML = `<div class="empty">${bag.length ? 'No items in this category' : 'Your pack is empty'}</div>`
      return
    }
    const item = selected, {slot,name,tier,values,heal} = item
    const current = worn[slot]
    const wearing = equipped(item)
    const type = slot ? slots[slot] : heal ? 'Potion' : 'Material'
    const usable = canEquip(item)
    let info, action
    if (slot) {
      const comparison = current && !wearing
      info = values.map((value,i) => {
        const diff = comparison ? value-current.values[i] : 0
        return `<span>${statLabels[i]} <b>${signed(value)}${i ? '%' : ''}</b> ${diff ? '<em class="'+(diff>0?'gain':'loss')+'">('+signed(diff)+(i?'%':'')+')</em>' : ''}</span>`
      }).join('')
      action = wearing ? optional(slot) ? 'Remove' : '' : usable ? 'Equip' : ''
    } else {
      info = heal ? 'Restores '+heal+'% of max health' : 'Crafting material · '+item.count+' carried'
      action = heal ? 'Drink' : ''
    }
    const note = wearing ? 'Equipped' : current ? 'vs '+current.name : ''
    pane.style.setProperty('--tone',colors[tier])
    pane.innerHTML = `
      <div class="item-title"><strong>${name}</strong><span>${kg(item.weight*item.count)}</span></div>
      <div class="item-type"><span>${tiers[tier]}</span> · ${type}${usable ? '' : ' · <em class="loss">Other class</em>'}</div>
      <div class="changes">${info}</div>
      <div class="actions"><span>${note}</span>
        ${!wearing ? '<button class="drop">Drop</button>' : ''}
        ${action ? '<button class="primary">'+action+'</button>' : ''}
      </div>`
    if (action) find('.primary').onclick = () => heal ? drink(item) : swap(item)
    if (!wearing) find('.drop').onclick = () => {
      const index = bag.indexOf(item)
      dropped = {index, item}
      bag.splice(index,1)
      find('.undo').hidden = false
      selected = visible()[0]
      message('Dropped '+name)
      render()
    }
    updateCooldown()
  }

  function swap(item) {
    const {slot} = item
    const removing = equipped(item)
    if (removing) {
      bag.push(item)
      heir[slot] = 3
      worn[slot] = null
    } else {
      bag.splice(bag.indexOf(item),1,...(worn[slot] ? [worn[slot]] : []))
      heir[slot] = item.id
      worn[slot] = item
    }
    refresh()
    drawCharacter()
    message((removing ? 'Removed ' : 'Equipped ')+item.name)
    render()
  }

  function updateCooldown() {
    const left = Math.ceil((cooldown-Date.now())/1000)
    const disabled = sample.hp >= maxHealth() || left > 0 || !potions().length
    potion.classList.toggle('g-dim',disabled)
    potion.disabled = find('.quick').disabled = disabled
    potion.title = !potions().length ? 'No potions' : sample.hp >= maxHealth() ? 'Full health' : left > 0 ? left+'s cooldown' : 'Drink health potion (Q)'
    if (selected?.heal && find('.primary')) {
      find('.primary').disabled = disabled
      find('.primary').textContent = disabled ? potion.title : 'Drink'
    }
    return left
  }
  function drink(item) {
    if (updateCooldown() > 0 || sample.hp >= maxHealth() || !potions().length) return
    const choices = potions().sort((a,b) => a.heal-b.heal)
    item ??= choices.find(p => p.heal*maxHealth()/100 >= maxHealth()-sample.hp) || choices.at(-1)
    const gain = Math.min(maxHealth()-sample.hp,Math.round(item.heal*maxHealth()/100))
    sample.hp += gain
    if (!--item.count) {
      bag.splice(bag.indexOf(item),1)
      if (item === selected) selected = visible()[0]
    }
    cooldown = Date.now()+5000
    const clock = setInterval(() => { if (updateCooldown() <= 0) clearInterval(clock) },250)
    syncHealth()
    message('Restored '+gain+' HP')
    render()
  }
  function updatePotionCount() {
    sample.potions = potions().reduce((sum,item) => sum+item.count,0)
    potion.querySelector('.g-count').textContent = sample.potions
  }
  function syncHealth() {
    updatePotionCount()
    const health = frame.querySelector('.g-meter')
    health.setAttribute('aria-label','Health '+sample.hp+' of '+maxHealth())
    health.querySelector('.g-fill').style.setProperty('--value',sample.hp/maxHealth()*100+'%')
    health.querySelector('.g-value').textContent = sample.hp+' / '+maxHealth()
    const scene = frame.querySelector('.scene')
    scene.setAttribute('aria-label',scene.getAttribute('aria-label').replace(/Health \d+/,'Health '+sample.hp))
  }
  find('.undo').onclick = () => {
    selected = dropped.item
    bag.splice(dropped.index,0,selected)
    if (filter !== 'All') filter = selected.group
    dropped = null
    find('.undo').hidden = true
    message('')
    render()
  }
  const filters = find('.filters').querySelectorAll('button')
  for (const button of filters) button.onclick = () => {
    filter = button.textContent
    selected = visible()[0]
    message('')
    render()
  }
  function render() {
    for (const button of filters) button.setAttribute('aria-pressed',button.textContent === filter)
    find('.worn').replaceChildren(...Object.keys(slots).map(slot => tile(worn[slot],slot)))
    const items = visible().map(item => tile(item))
    while (items.length < 18) items.push(document.createElement('i'))
    find('.items').replaceChildren(...items)
    const outfit = Object.values(worn).filter(Boolean)
    find('.totals').innerHTML = statLabels.map((label,i) => {
      const sum = outfit.reduce((acc,item) => acc+item.values[i],0)
      return '<span>'+label+'<strong>'+signed(sum)+(i ? '%' : '')+'</strong></span>'
    }).join('')
    const weight = [...bag,...outfit].reduce((acc,item) => acc+item.weight*item.count,0)
    const capacity = 50+heir.stats[3]
    find('.burden span').textContent = (weight/10).toFixed(1)+' / '+capacity+' kg'
    find('.burden').classList.toggle('loss',weight > capacity*10)
    find('.pack-hp span').textContent = sample.hp+' / '+maxHealth()
    updatePotionCount()
    detail()
    if (!selected) updateCooldown()
  }
  function toggle() {
    if (modal.open) return modal.close()
    find('.gold').innerHTML = icon('coins')+(heir.level === 1 ? 0 : 348)
    for (const slot in slots) {
      if (worn[slot]?.id !== heir[slot]) worn[slot] = gear(slot,heir[slot])
    }
    if (!equipped(selected) && !bag.includes(selected)) selected = visible()[0]
    find('.pack-name strong').textContent = heir.name
    find('.pack-name span').textContent = 'Lv. '+heir.level+' · '+identity.Job[heir.Job]
    message('')
    render()
    drawCharacter()
    modal.showModal()
    history.replaceState(null,'','#guildkeeper/inventory')
  }
  bagButton.onclick = toggle
  potion.onclick = find('.quick').onclick = () => drink()
  find('.dismiss').onclick = find('.exit').onclick = () => modal.close()
  modal.onclose = () => {
    if (!modal.open && location.hash === '#guildkeeper/inventory') history.replaceState(null,'','#guildkeeper')
  }
  modal.onclick = event => { if (event.target === modal) modal.close() }
  function enterHall(creating) {
    if (creating) {
      bag.length = 0
      selected = dropped = null
      filter = 'All'
      find('.undo').hidden = true
      cooldown = 0
      sample.xp = 0
      frame.querySelector('.g-name .g-fill').style.setProperty('--value','0%')
      frame.querySelector('.g-name .g-track').setAttribute('aria-label','0% experience')
    }
    sample.hp = maxHealth()
    syncHealth()
    updateCooldown()
  }
  syncHealth()
  updateCooldown()
  return {toggle,drink,enterHall,close:() => modal.close(),get open(){return modal.open}}
}
