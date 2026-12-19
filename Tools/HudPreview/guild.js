const palette = {
  K: '#121329', D: '#212444', B: '#343e6a', V: '#5369a1', L: '#89a9d8',
  A: '#482336', R: '#a43848', r: '#ee5451',
  O: '#6f3632', o: '#b56540', G: '#f5ae4b', Y: '#fff3a2',
  H: '#924537', h: '#dc7942', g: '#ffb759', y: '#ffe28b',
  s: '#ba6050', f: '#f39661', F: '#ffd198', W: '#fffbe2',
  T: '#247082', t: '#4af3ec',
}

function sprite(grid) {
  const rows = grid.trim().split('\n')
  const paths = {}
  rows.forEach((row, y) => {
    for (const {index, 0: run} of row.matchAll(/([^.])\1*/g)) {
      paths[run[0]] = (paths[run[0]] || '') + `M${index} ${y}h${run.length}v1h-${run.length}Z`
    }
  })
  return `<svg aria-hidden="true" viewBox="0 0 ${Math.max(...rows.map(r => r.length))} ${rows.length}" shape-rendering="crispEdges">
    ${Object.entries(paths).map(([key, path]) => `<path fill="${palette[key]}" d="${path}"/>`).join('')}
  </svg>`
}

export const wing = sprite(`
KKKK.............................
KYYGKKKK.........................
.KYGGGGGKKKKKK......KK...........
..KOGGYYYYYYYYKKKKKKYYK..........
...KKOOOGGGGGGGGGGOGYYGK.........
.....KKKOOOOOOOOOOGYGGGOK........
....KYYGKKKKKKKKKGYGTtTGOK.......
.....KYGGGGGGGGOGYGTtWWTGOK......
......KOOOGGGGOGYGTttttTTGOK.....
........KKOOOOKOGGTTTTTTTGOK.....
..........KKKKDKOGGTTTTTGOK......
..........KYYGGDKOGGTTTGOK.......
...........KOGGGoKOGGGGOK........
............KKooOOKOGGOK.........
..............KKKKDKOOK..........
..................KKKK...........
`)

function steppedBox(x, y, w, h, cut, fill) {
  return `<path fill="${fill}" d="M${x + 2 * cut} ${y}H${x+w-2*cut}v${cut}h${cut}v${cut}h${cut}V${y+h-2*cut}h-${cut}v${cut}h-${cut}v${cut}H${x+2*cut}v-${cut}h-${cut}v-${cut}h-${cut}V${y+2*cut}h${cut}v-${cut}h${cut}Z"/>`
}

function plate(width, height, face, bright = false) {
  const layer = (i, cut, color, depth = 0) => steppedBox(i, i, width-2*i, height-2*i-depth, cut, color)
  return `<svg class="g-plate" viewBox="0 0 ${width} ${height}" aria-hidden="true" shape-rendering="crispEdges">
    ${layer(0, 6, '#130f1d')}
    ${layer(3, 5, '#582e2b')}
    ${layer(3, 5, bright ? '#ffe798' : '#dfa456', 4)}
    ${layer(5, 4, bright ? '#d38c38' : '#925035', 4)}
    ${layer(8, 3, '#241522', 4)}
    ${layer(10, 2, face, 4)}
    <path d="M17 3h${width-34}v2H17Z M8 8h5v5H8Z M${width-13} 8h5v5h-5Z" fill="${bright ? '#fff8c4' : '#ffda82'}"/>
    <path d="M17 10h${width-34}v3H17Z" fill="#06091b" opacity=".55"/>
    <path d="M17 ${height-16}h${width-34}v2H17Z" fill="#ffdda0" opacity=".22"/>
  </svg>`
}

const styles = `
.guild {
  position:absolute; inset:0; pointer-events:none; user-select:none;
  font:700 18px/1 Pixel,monospace; color:#fff9de;
  --ink:#100d1c;
  text-shadow:0 2px var(--ink), 1px 1px var(--ink), -1px 1px var(--ink), 1px -1px var(--ink), -1px -1px var(--ink);
}
.guild .g-plate {position:absolute;inset:0;width:100%;height:100%;z-index:-1}
.guild .g-info,.guild .g-dock {
  position:absolute; isolation:isolate;
  filter:drop-shadow(0 3px 0 #100919ad) drop-shadow(0 6px 6px #10091966);
}
.guild .g-info {left:32px;top:32px;width:374px;height:138px;padding:12px 19px 0 124px}
.guild .g-head {
  position:absolute;left:-6px;top:-3px;width:126px;height:144px;isolation:isolate;
}
.guild .g-face {
  position:absolute;top:11px;left:11px;width:104px;height:114px;
  background:radial-gradient(ellipse at 52% 70%,#ffb255,#a65741 55%,#472439);
  clip-path:polygon(5% 0,95% 0,95% 4%,100% 4%,100% 96%,95% 96%,95% 100%,5% 100%,5% 96%,0 96%,0 4%,5% 4%);
}
.guild .g-face canvas {width:104px;height:114px;image-rendering:pixelated;filter:drop-shadow(0 2px 0 #140e26)}
.guild .g-head {pointer-events:auto;cursor:pointer}
.guild .g-head:hover {filter:brightness(1.13)}
.guild .g-head:focus-visible {outline:3px solid #fff3a2}
.guild .g-name strong {overflow:hidden;white-space:nowrap;text-overflow:ellipsis;line-height:1.3}
.guild .g-name .g-track {flex:none}
.guild .g-level {pointer-events:none}
.guild .g-edit {position:absolute;bottom:15px;right:4px;width:23px;height:23px;background:#28213a;border:2px solid #ffcc77;box-shadow:0 0 0 2px #1c1425;padding:2px}
.guild .g-level,.guild .g-key {
  position:absolute;left:50%;transform:translateX(-50%);display:grid;place-items:center;
  border:2px solid #ffc96a;background:#342033;color:#ffdf89;
  box-shadow:0 0 0 3px var(--ink), inset 0 -3px #643534, inset 0 2px #834a3b, 0 4px var(--ink);
}
.guild .g-level {width:70px;height:26px;bottom:-3px;letter-spacing:1px}
.guild .g-name {height:33px;display:flex;align-items:center;gap:8px;font-size:24px;color:#ffe9af}
.guild .g-xp {margin-left:auto;font-size:15px;color:#f5be71}
.guild .g-track {position:relative;background:#100e1e;box-shadow:0 2px #4e4050;padding:3px}
.guild .g-fill {
  height:100%;width:var(--value);background:var(--color);
  box-shadow:inset 0 3px #ffffff45,inset 0 -4px #3206304a,inset -3px 0 #fffa;
}
.guild .g-name .g-track {width:102px;height:12px}
.guild .g-name.long-name strong {font-size:18px}
.guild .g-name.long-name .g-track {width:54px}
.guild .g-name .g-fill {background:#ffc54b;box-shadow:inset 0 2px #fff3a2}
.guild .g-meter {display:flex;align-items:center;gap:5px;height:26px}
.guild .g-meter .g-track {flex:1;height:23px}
.guild .g-meter .g-track:after {
  content:"";position:absolute;inset:3px;
  background:repeating-linear-gradient(90deg,transparent 0 calc(10% - 2px),#17072140 calc(10% - 2px) 10%);
}
.guild .g-value {position:absolute;inset:0;display:grid;place-items:center;z-index:1;font-size:16px;color:#fff}
.guild .g-icon {width:24px;height:24px;filter:drop-shadow(0 2px #0e0a1e)}
.guild .g-dock {
  left:50%;bottom:27px;transform:translateX(-50%);display:flex;align-items:center;gap:8px;
  height:108px;padding:0 15px 6px;
}
.guild .g-wing {position:absolute;width:66px;left:-46px;top:32px}
.guild .g-wing:last-child {left:auto;right:-46px;transform:scaleX(-1)}
.guild button {
  position:relative;isolation:isolate;pointer-events:auto;cursor:pointer;display:grid;
  place-items:center; width:80px;height:84px;font:inherit;color:inherit;text-shadow:inherit;
  padding:0 0 6px;background:none;border:0;
}
.guild button > * {pointer-events:none}
.guild .g-pack {position:absolute;bottom:45px;right:36px}
.guild button.utility {width:68px;height:72px}
.guild button[data-action=book] {margin-right:8px}
.guild button[data-action=potion] {margin-left:8px}
.guild .g-tile {
  display:block;position:relative;width:60px;height:60px;
  background:linear-gradient(0deg,color-mix(in srgb,var(--glow) 42%,transparent),transparent 90%),
    radial-gradient(color-mix(in srgb,var(--glow) 24%,transparent),transparent 75%);
  box-shadow:inset 0 -3px color-mix(in srgb,var(--glow) 75%,transparent);
}
.guild .g-tile svg {filter:drop-shadow(0 3px 0 #0c0819a8)}
.guild button.utility .g-tile {width:48px;height:48px}
.guild .g-key {bottom:-6px;width:24px;height:25px;font-size:18px;background:#1f182c;color:#fff1b7}
.guild [data-action=attack] .g-key {width:62px;font-size:16px}
.guild .g-count {position:absolute;bottom:10px;right:5px;font-size:18px}
.guild .g-cd {position:absolute;inset:9px 9px 14px;display:grid;place-items:center;background:#100c24a6;font-size:26px}
.guild .g-dim .g-tile {filter:saturate(.25) brightness(.65)}
.guild button:is(:hover,:focus-visible) {
  transform:translateY(-5px);filter:brightness(1.25) drop-shadow(0 0 5px var(--glow));outline:none;
}
.guild button:active {transform:translateY(2px);filter:brightness(1.5)}
`

export default function render({hp, mana, stamina, xp, potions, spells, icon, weapon}) {
  const meter = (id, label, value, color) => `
    <div class="g-meter" aria-label="${label} ${Math.round(value)} of 100">
      <div class="g-icon">${icon(id)}</div>
      <div class="g-track">
        <div class="g-fill" style="--value:${value}%;--color:${color}"></div>
        <span class="g-value">${Math.round(value)} / 100</span>
      </div>
    </div>`

  function slot({id, name, color, cooldown, cost, artwork}, index) {
    const spell = index !== undefined
    const key = spell ? index+1 : {book:'B', attack:'Space', potion:'Q', bag:'I'}[id]
    const primary = spell || id === 'attack'
    const unavailable = spell ? mana < cost || cooldown > 0 : id === 'potion' && potions === 0
    return `<button type="button" ${spell ? `data-slot="${index}"` : `data-action="${id}"`}
      style="--glow:${color}" aria-label="${name} (${key})" class="${primary ? '' : 'utility'} ${unavailable ? 'g-dim' : ''}">
      ${plate(primary ? 80 : 68, primary ? 84 : 72, '#18172b', primary)}
      <span class="g-tile">${artwork || icon(id)}</span>
      ${cooldown > 0 ? `<span class="g-cd">${Math.ceil(cooldown)}</span>` : ''}
      ${id === 'potion' ? `<span class="g-count">${potions}</span>` : ''}
      <span class="g-key">${key}</span>
    </button>`
  }

  return `<div class="guild">
    <style>${styles}</style>
    <div class="g-info">
      ${plate(374,138,'#212136')}
      <div class="g-head" role="button" aria-label="Edit character and equipment" title="Edit character and equipment" tabindex="0">
        ${plate(126,144,'#281629',true)}
        <div class="g-face"><canvas width="52" height="57"></canvas></div>
        <svg class="g-edit" viewBox="0 0 16 16" aria-hidden="true"><path fill="#ffe5a0" d="m1 15 1-4 8-8 3 3-8 8Zm10-13 2-2 3 3-2 2Z"/></svg>
        <span class="g-level">Lv. 8</span>
      </div>
      <div class="g-name"><strong></strong>
        <span class="g-xp">XP</span>
        <div class="g-track" aria-label="${Math.round(xp)}% experience">
          <div class="g-fill" style="--value:${xp}%"></div>
        </div>
      </div>
      ${meter('heart','Health',hp,'#f14354')}
      ${meter('mana','Mana',mana,'#298af5')}
      ${meter('stamina','Stamina',stamina,'#55cc71')}
    </div>
    <div class="g-pack">${slot({id:'bag',name:'Inventory',color:'#f9bc4f'})}</div>
    <div class="g-dock">
      ${plate(630,108,'#543036')}
      <span class="g-wing">${wing}</span>
      ${slot({id:'book',name:'Spellbook',color:'#b887ff'})}
      ${slot({id:'attack',name:'Basic attack · '+weapon.name,color:weapon.color,artwork:weapon.art})}
      ${spells.map(slot).join('')}
      ${slot({id:'potion',name:'Health potion',color:'#e84861'})}
      <span class="g-wing">${wing}</span>
    </div>
  </div>`
}
