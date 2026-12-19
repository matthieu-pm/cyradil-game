const styles = `
.astral {
  --gold: #f3d9a1;
  --ivory: #fff9e6;
  position: absolute;
  inset: 0;
  pointer-events: none;
  color: var(--ivory);
  font: 500 15px/1 system-ui,sans-serif;
  font-variant-numeric: tabular-nums;
  text-shadow: 0 2px 3px #0e061e, 0 0 8px #0e061e;
  background:
    radial-gradient(ellipse 500px 225px at 12% 89%, #100922fa 3%, #130b29db 40%, transparent 76%),
    radial-gradient(ellipse 590px 330px at 91% 100%, #100a22f2, #12082699 46%, transparent 82%);
}
.astral .instrument { position:absolute; left: 18px; bottom: 14px; width: 424px; height: 222px }
.astral .dial, .astral .orbits { position:absolute; inset:0; filter: drop-shadow(0 2px 3px #080415) }
.astral .a-name, .astral .readout, .astral .experience {
  position:absolute; left: 216px; width: 176px;
  display:flex; align-items:center; justify-content:space-between;
}
.astral .a-name { top:27px; color:var(--gold); font: 600 12px/1 system-ui; letter-spacing:1.6px }
.astral .a-name strong { color:var(--ivory); font: 550 25px/1.3 Cinzel, Georgia, serif; letter-spacing:1px }
.astral .readout { height:26px; gap:9px; font-size:14px; color: #e8e2fa }
.astral .readout svg { width:17px }
.astral .readout b { margin-left:auto; font-size:17px; color:var(--light) }
.astral .readout small { font-size:12px; color:#bdb2d5 }
.astral .experience { top:157px; gap:9px; color:#e7d6ff; font-size:12px; font-weight:650; letter-spacing:.5px }
.astral .experience i { flex:1; height:4px; background:#4d3e64; transform:skew(-35deg) }
.astral .experience i::before {
  content:""; display:block; height:100%; width:var(--xp);
  background:linear-gradient(90deg, #8652e7,#dcb5ff 94%,white);
  box-shadow:0 0 9px #b977ff99;
}
.astral .firmament { position:absolute; right:0; bottom:0; width:502px; height:300px }
.astral .orb {
  position:absolute; display:grid; place-items:center;
  width:84px; height:84px; margin:-42px;
  cursor:pointer; pointer-events:auto; border-radius:50%;
  color:var(--ivory);
  background: radial-gradient(circle at 50% 65%, color-mix(in srgb,var(--hue) 36%,#251443), #100922 64%);
  box-shadow:0 4px 14px #060214c9, inset 0 0 0 2px #e6c88c, inset 0 0 0 5px #221431, inset 0 0 12px 6px #67449b77;
  transition:transform .15s,filter .15s;
}
.astral .orb .rim { position:absolute; top:-12%; left:-12%; width:124%; height:124%; overflow:visible; pointer-events:none }
.astral .orb .sigil { position:absolute; inset:20% 20% 22%; filter:drop-shadow(0 2px 3px #080218) drop-shadow(0 0 7px color-mix(in srgb,var(--hue) 40%, transparent)) }
.astral .orb kbd {
  position:absolute; bottom:-12px; width:28px; height:28px; display:grid; place-items:center;
  border-radius:50%; font:700 16px/1 system-ui; color:var(--ivory);
  background:linear-gradient(155deg,#392753,#100920 75%); border:1.5px solid var(--gold);
  box-shadow:0 0 0 2px #160c25,0 2px 8px #0f0420;
}
.astral .orb[data-action] { width:58px; height:58px; margin:-29px }
.astral .orb[data-action] kbd { font-size:13px; width:22px; height:22px }
.astral .stock { position:absolute; right:-8px; top:0; font-size:15px; font-weight:700; padding:3px 6px; background:#211132; border-radius:12px; box-shadow:0 0 0 1px #e8c794 }
.astral .orb:hover, .astral .orb:focus-visible { transform:scale(1.09); filter:brightness(1.28) drop-shadow(0 0 8px #bc83ff99); outline:none }
.astral .orb:active { transform:scale(.94) }
.astral .depleted .sigil { filter:grayscale(.85); opacity:.38 }
.astral .remaining { position:relative; font:650 25px/1 system-ui; text-shadow:0 1px 5px #09031b }
`

function star(x, y, size, color = '#ffedb9') {
  return `<path transform="translate(${x} ${y}) scale(${size / 10})" stroke="none" fill="${color}" d="M0-10Q1-1 8 0Q1 1 0 10Q-1 1-8 0Q-1-1 0-10Z"/>`
}

function polar(radius, degrees) {
  const angle = degrees * Math.PI / 180
  return [radius * Math.cos(angle), radius * Math.sin(angle)].map(n => +n.toFixed(2))
}

function gauge({ radius, start, end, value, tone, light }) {
  const [x,y] = polar(radius, start)
  const sweep = start + 360 - end
  const path = `M${x} ${y} A${radius} ${radius} 0 1 0 ${polar(radius, end)}`
  const [tipX,tipY] = polar(radius, start - sweep * value / 100)
  return `<path d="M${x} ${y}H102" stroke="${light}" opacity=".72"/>
    <path d="${path}" stroke="#3b2b4a" stroke-width="10"/>
    <path d="${path}" pathLength="100" stroke="${tone}" stroke-width="9" stroke-dasharray="${value} 101"/>
    <path d="${path}" pathLength="100" stroke="${light}" stroke-width="3" stroke-dasharray="${value} 101" opacity=".65"/>
    ${value > 0 ? `<circle cx="${tipX}" cy="${tipY}" r="4.3" fill="${light}"/><circle cx="${tipX}" cy="${tipY}" r="2.4" fill="white"/>` : ''}
    <path d="M${x-4} ${y}l4-6 4 6-4 6Z" fill="${light}" stroke="#1b102d"/>`
}

function dial(stats) {
  const ticks = Array.from({length: 72}, (_, i) =>
    i < 6 || i > 66 ? '' : `<path transform="rotate(${i * 5})" d="M87 0H${i%3 ? 90 : 94}" />`
  ).join('')
  return `<svg class="dial" width="424" height="222" viewBox="-111 -111 424 222" aria-hidden="true" fill="none">
    <defs>
      <radialGradient id="astral-sky">
        <stop stop-color="#aa79ff"/><stop offset=".23" stop-color="#46248c"/>
        <stop offset=".4" stop-color="#1b1035"/><stop offset="1" stop-color="#0e091c"/>
      </radialGradient>
      <linearGradient id="astral-moon" x2="0" y2="1">
        <stop stop-color="#fffdec"/><stop offset="1" stop-color="#c1a0ff"/>
      </linearGradient>
    </defs>
    <circle r="95" fill="url(#astral-sky)"/>
    <g stroke="#e9c987">
      <path d="M82 -49 A95 95 0 1 0 82 49 M72 -45 A85 85 0 1 0 72 45" opacity=".8"/>
      <path d="M82 -49H300M82 49H93L99 41H293" opacity=".58"/>
      ${ticks}
      <circle r="38" opacity=".7"/>
      <circle r="34" opacity=".5" stroke-dasharray="1 4"/>
    </g>
    ${[90,135,180,225,270].map(a=>`<g transform="rotate(${a})">
      <path d="M83 0 95 -8 110 0 95 8Z" stroke="#f6db9d" fill="#291a41"/>
      ${star(95,0,8,'#eedaff')}
    </g>`).join('')}
    ${star(82,-49,7)}${star(82,49,7)}${star(299,-49,6)}${star(293,41,5)}
    ${stats.map(gauge).join('')}
    <path fill="url(#astral-moon)" d="M-5-27A27 27 0 1 0 26 6A24 24 0 0 1-5-27Z"/>
    ${star(6,-6,19,'#fff6dc')}${star(21,-16,5)}${star(-8,7,5,'#fff')}
    <circle cx="18" cy="0" r="1" fill="#fff"/><circle cx="-5" cy="-15" r="1" fill="#fff"/>
  </svg>`
}

function onOrbit(radius, degrees) {
  const [x,y] = polar(radius, 90 - degrees)
  return [85+x, y-276]
}

function sky() {
  const arcs = [427,434,500,553].map(r =>
    `<path d="M${onOrbit(r,-7)} A${r} ${r} 0 0 0 ${onOrbit(r,46)}" opacity="${r===434 ? .38 : .8}"/>`
  ).join('')
  const moons = Array.from({length:7},(_,i)=>{
    const [x,y] = onOrbit(427, 3+i*5.4)
    return `<g transform="translate(${x} ${y}) scale(${i>3?-1:1} 1)">
      <circle r="9" fill="#1e1234" stroke="#ab8cce"/>
      <path fill="#f3dcff" stroke="none" d="M0 -8 A8 8 0 0 1 0 8 A${[6,0,5,8,5,0,6][i]} 8 0 0 ${i===0||i===6 ? 0 : 1} 0 -8"/>
    </g>`
  }).join('')
  return `<svg class="orbits" width="502" height="300" fill="none" stroke="#efcf91" aria-hidden="true">
    ${arcs}${moons}
    ${[-7,46].map(a=>star(...onOrbit(427,a),10)).join('')}
    ${[6.4,19.2,32,45].map(a=>star(...onOrbit(500,a),8)).join('')}
    ${[0,12.8,25.6,38.4].map(a=>star(...onOrbit(553,a),5,'#e1c4ff')).join('')}
    ${star(460,155,10,'#eedaff')}${star(474,141,4)}${star(50,127,5,'#eedaff')}
  </svg>`
}

const rim = `<svg class="rim" viewBox="-52 -52 104 104" aria-hidden="true" fill="none" stroke="#eed398">
  <circle r="36" stroke-opacity=".62"/>
  <circle r="45" stroke-dasharray="1 4" opacity=".85"/>
  <path d="M-44 0 Q-44-35 0-46Q44-35 44 0M-44 0Q-44 33 0 43Q44 33 44 0"/>
  <path d="M0-53 10-42 0-32 -10-42Z" fill="#27143f"/>
  ${star(0,-42,10,'#f6e5ff')}${star(44,0,7)}${star(-44,0,7)}
</svg>`

export default function render({hp,mana,stamina,xp,potions,spells,icon}) {
  const stats = [
    { label:'Health', id:'heart', value:hp, radius:76, start:-20, end:36, tone:'#f24872', light:'#ffaabe' },
    { label:'Mana', id:'mana', value:mana, radius:62, start:0, end:46, tone:'#438fff', light:'#a2dcff' },
    { label:'Stamina', id:'stamina', value:stamina, radius:48, start:33, end:64, tone:'#40ce98', light:'#a0ffcf' }
  ]
  function button({id, name, color, cooldown, cost}, index) {
    const utility = index === undefined
    const [x,y] = utility ? [id==='book'?436:350,240] : onOrbit(500,index*12.8)
    const key = utility ? id==='book'?'B':'Q' : index+1
    const unavailable = cooldown > 0 || mana < cost || (id==='potion' && !potions)
    return `<button type="button" class="orb ${unavailable?'depleted':''}" aria-label="${name} (${key})"
      ${utility ? `data-action="${id}"` : `data-slot="${index}"`} style="left:${x}px; top:${y}px; --hue:${color}">
      ${rim}<span class="sigil">${icon(id)}</span>
      ${cooldown>0?`<span class="remaining">${Math.ceil(cooldown)}</span>`:''}
      ${id==='potion'?`<span class="stock">${potions}</span>`:''}
      <kbd>${key}</kbd>
    </button>`
  }
  return `<div class="astral">
    <style>${styles}</style>
    <div class="instrument">
      ${dial(stats)}
      <div class="a-name"><strong>Elara</strong> MAGE · LV 8</div>
      ${stats.map(({id,value,light,label},i)=>`<div class="readout" style="top:${72+i*26}px;--light:${light}">
        ${icon(id)}${label}<b>${Math.round(value)}</b><small>/ 100</small>
      </div>`).join('')}
      <div class="experience">XP<i style="--xp:${xp}%"></i>${Math.round(xp)}%</div>
    </div>
    <div class="firmament">
      ${sky()}
      ${spells.map(button).join('')}
      ${button({id:'potion',name:'Health potion',color:'#f36'})}
      ${button({id:'book',name:'Spellbook',color:'#c29aff'})}
    </div>
  </div>`
}
