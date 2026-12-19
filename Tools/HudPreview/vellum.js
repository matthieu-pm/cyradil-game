const ink = '#58331c'
const gold = '#e2a849'
const grain = encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="146" height="146">
  <filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".41" numOctaves="3" stitchTiles="stitch"/></filter>
  <rect width="100%" height="100%" filter="url(#n)" opacity=".42"/>
</svg>`)

const star = '<path d="M0-10 2-2 8 0 2 2 0 10-2 2-8 0-2-2Z" fill="#edb442" stroke="#733718"/>'
const rose = `<g stroke="${ink}" stroke-width="1">
  ${Array.from({length: 6}, (_, i) => `<g transform="rotate(${i * 60})">
    <path d="M0 0 Q-10-12-3-10 Q0-15 3-10 Q10-12 0 0" fill="#a8362d"/>
    <path d="M-1-2Q-4-10 0-10L0-5 3-9" fill="#ec7d4a" stroke="none"/>
  </g>`).join('')}
  <circle r="4" fill="${gold}"/><circle r="1.6" fill="${ink}"/>
</g>`

function leaf(x, y, angle, color) {
  return `<g transform="translate(${x} ${y}) rotate(${angle})" stroke="${ink}" stroke-width="1">
    <path fill="${color}" d="M0 0Q-9-6-4-14Q-2-17-1-23C0-16 13-13 0 0Z"/>
    <path stroke="#fff1bc" stroke-width=".8" fill="none" d="M0-2Q1-9-1-16"/>
  </g>`
}

const vine = `<g>
  <path d="M0 0C-37 0-62-33-36-38C-21-41-22-20-32-25Q-37-28-32-32M-36-14Q-62-33-64-4"
    stroke="${ink}" stroke-width="1.7" fill="none"/>
  ${leaf(-16, -4, -14, '#6d8061')}
  ${leaf(-13, -2, -96, '#355b51')}
  ${leaf(-42, -20, -40, '#768453')}
  ${leaf(-55, -20, -90, '#c28a2f')}
  <circle cx="-64" cy="-5" r="4" fill="#a4352b" stroke="${ink}"/>
  <circle cx="-10" cy="-28" r="2" fill="${ink}"/>
  <g transform="translate(-59 -36) scale(.65)">${star}</g>
</g>`

const seal = `<svg class="seal" viewBox="0 0 92 129" aria-label="Level 8">
  <defs>
    <linearGradient id="vel-wax" x2=".28" y2="1">
      <stop stop-color="#ff9a68"/><stop offset=".18" stop-color="#c94635"/>
      <stop offset=".74" stop-color="#801527"/><stop offset="1" stop-color="#4a0f1b"/>
    </linearGradient>
  </defs>
  <path d="M24 50 8 121 29 109 40 127 49 69 67 120 74 99 90 106 64 43Z" fill="url(#vel-wax)" stroke="#401424" stroke-width="2"/>
  <path d="M28 52 15 112 31 102 37 113 43 70 M55 75 67 106 72 92 83 98 68 60" fill="none" stroke="${gold}" stroke-width="1.3"/>
  <path d="M48 4C60-1 67 9 73 12S80 23 85 30C92 39 86 43 88 55S77 67 74 75Q70 83 57 84C45 91 40 84 32 85S17 72 12 70C2 66 8 54 4 47S7 32 9 25 19 18 23 11 40 9 48 4Z" fill="url(#vel-wax)" stroke="#581d19" stroke-width="2"/>
  <g transform="translate(46 45)">
    <circle r="34" fill="#871a26" stroke="#5d121a" stroke-width="4"/>
    <circle r="34" fill="none" stroke="url(#vel-wax)" stroke-width="3"/>
    <circle r="29" fill="none" stroke="#ffb57a" stroke-width="2.4" stroke-dasharray="1.5 4.2"/>
    <circle r="25" fill="none" stroke="#f4975e"/>
    <g transform="translate(0 -17) scale(.52)">${star}</g>
    <text text-anchor="middle" y="12" font-family="Georgia, serif" font-weight="bold" font-size="33" fill="#ffe59c" style="text-shadow:0 2px #411312">8</text>
    <path d="M-11 16Q0 23 11 16Q0 26-11 16" fill="${gold}"/>
  </g>
</svg>`

const crest = `<svg class="crest" viewBox="0 0 128 66" aria-hidden="true">
  <g transform="translate(64 55)">
    <g transform="scale(.73 .78)">${vine}</g>
    <g transform="scale(-.73 .78)">${vine}</g>
    <path d="M-14-36A18 18 0 1 0 14-36A15 15 0 1 1-14-36" fill="${gold}" stroke="${ink}"/>
    <g transform="translate(0 -40)">${star}</g>
    <g transform="scale(.8)">${rose}</g>
  </g>
</svg>`

const styles = `
.vellum {
  position:absolute; inset:0; pointer-events:none; color:#422114;
  font:700 16px Georgia,serif; font-variant-numeric:lining-nums tabular-nums;
}
.vellum .sheet {position:absolute;filter:drop-shadow(0 3px 0 #53321a) drop-shadow(0 6px 6px #170f0b88)}
.vellum .paper {
  position:absolute; inset:0;
  background:url("data:image/svg+xml,${grain}"), radial-gradient(ellipse at 42% 42%,#fff5d5 3%,#f9dfac 65%,#c48647);
  background-blend-mode:multiply; box-shadow:inset 0 0 12px #92521f;
  clip-path:polygon(0 0,23% 1%,32% 0,76% 1%,83% 0,100% 1%,99% 18%,100% 33%,99% 36%,100% 60%,98% 62%,100% 62%,99.5% 90%,100% 100%,74% 99%,70% 97%,71% 100%,33% 99%,24% 100%,0 99%,1% 60%,0 42%,3% 39%,0 40%);
}
.vellum .paper::before {
  content:""; position:absolute; inset:8px; border:1px solid #883929;
  outline:1px solid #875a2b; outline-offset:3px;
  box-shadow:inset 0 0 0 2px #d5994577;
}
.vellum .ledger {top:32px;left:48px;width:345px;height:161px;}
.vellum .seal {position:absolute;left:-36px;top:-12px;width:80px;filter:drop-shadow(1px 3px 2px #330d0ba6)}
.vellum .illumination {position:absolute;top:5px;right:3px;width:68px}
.vellum .identity {
  position:absolute;left:60px;right:27px;top:15px;
  font:700 25px/1.3 Cinzel,Georgia,serif;
  display:flex;align-items:baseline;gap:10px;white-space:nowrap;
}
.vellum .identity i {font:italic 18px Georgia,serif;color:#822927}
.vellum .identity span {font:700 14px Georgia,serif;margin-left:4px;}
.vellum .xp {position:absolute;top:49px;left:58px;width:216px;height:5px;background:#a8784f66;border:1px solid #79502a}
.vellum .xp div {height:100%;background:#c78522}
.vellum .stats {position:absolute;inset:61px 24px auto 43px}
.vellum .stat {display:grid;grid-template-columns:26px 1fr 32px;align-items:center;gap:8px;height:28px;text-align:right;font-size:18px}
.vellum .stat svg {width:26px;height:26px}
.vellum .track {height:16px;background:#8358314d;border:2px solid #5b331e;box-shadow:0 1px #fff3c6,inset 0 2px 3px #64301155;transform:skewX(-12deg);position:relative}
.vellum .track div {height:100%;background:linear-gradient(to bottom,#ffffff50,transparent 35%,#1706283f),var(--paint);box-shadow:inset 0 -2px #38110a44;}
.vellum .track::after {content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 calc(10% - 1px),#582e1d77 calc(10% - 1px) 10%)}
.vellum .ribbon {top:calc(50% - 301px);right:34px;width:128px;height:582px}
.vellum .ribbon .paper {clip-path:polygon(50% 0,99% 3%,98% 16%,100% 28%,99% 50%,94% 52%,100% 51%,99% 79%,100% 94%,50% 100%,0 94%,1% 72%,0 62%,1% 34%,5% 33%,1% 33.4%,0 10%,1% 3%)}
.vellum .ribbon .paper::before {inset:25px 9px 40px;}
.vellum .crest {width:128px;position:absolute;top:10px;background:radial-gradient(ellipse at center,#f6dfad 30%,transparent 77%)}
.vellum .spells {position:absolute;inset:85px 0 auto;display:grid;justify-items:center;gap:28px;}
.vellum button {
  position:relative;display:grid;place-items:center;pointer-events:auto;
  width:74px;height:74px;cursor:pointer;border-radius:50%;
  border:2px solid #572918;outline:1px solid #8e632e;outline-offset:3px;
  background:radial-gradient(circle at 50% 64%,color-mix(in srgb,var(--tint) 48%,#362034),#201925 76%);
  box-shadow:inset 0 0 0 2px #ffcd72,inset 0 0 0 4px #a06b2c,0 3px 3px #46190c80;
  transition:transform .15s,filter .15s;
}
.vellum button:hover,.vellum button:focus-visible {transform:scale(1.09);filter:brightness(1.14);outline:2px solid #ffd378}
.vellum button:active {transform:scale(.97)}
.vellum button svg {width:52px;height:52px;filter:drop-shadow(0 2px 2px #190e23)}
.vellum .spent svg {opacity:.38;filter:grayscale(.74)}
.vellum kbd,.vellum .qty {
  position:absolute;bottom:-6px;left:-12px;background:#81242a;border:2px solid #f7c16e;border-radius:50%;
  width:30px;height:30px;display:grid;place-items:center;color:#fff4d2;
  box-shadow:0 0 0 2px #5a2a19,0 3px 3px #421c16aa; font:bold 19px Georgia,serif;
}
.vellum .timer {position:absolute;font:bold 29px Georgia,serif;color:#fff1c6;text-shadow:1px 2px 3px #21101d}
.vellum button .divider {width:104px;height:16px;position:absolute;bottom:-23px;left:-17px;filter:none;opacity:1;pointer-events:none}
.vellum .spells [data-action=book] {width:66px;height:66px;background:#79232a}
.vellum .tail {position:absolute;width:58px;left:35px;bottom:-19px}
.vellum .flask {position:absolute;left:54px;top:203px;filter:drop-shadow(0 5px 5px #22131999)}
.vellum .flask button {outline:2px solid #f3c980;outline-offset:0}
.vellum .qty {left:auto;right:-7px;background:#f9dda1;color:#471713;font-size:17px;width:27px;height:27px}
`

export default function render({hp,mana,stamina,xp,potions,spells,icon}) {
  const stat = (id, label, value, color) => `
    <div class="stat" aria-label="${label} ${Math.round(value)} out of 100">
      ${icon(id)}
      <div class="track"><div style="width:${value}%;--paint:${color}"></div></div>
      <span>${Math.round(value)}</span>
    </div>`

  return `<div class="vellum">
    <style>${styles}</style>
    <div class="sheet ledger">
      <div class="paper"></div>
      <svg class="illumination" viewBox="0 0 80 62" aria-hidden="true">
        <g transform="translate(65 13) scale(.8 -.96)">${vine}${rose}</g>
      </svg>
      <div class="identity">Elara <i>Mage</i><span>${Math.round(xp)}% XP</span></div>
      <div class="xp"><div style="width:${xp}%"></div></div>
      <div class="stats">
        ${stat('heart', 'Health', hp, '#c93632')}
        ${stat('mana', 'Mana', mana, '#237bbe')}
        ${stat('stamina', 'Stamina', stamina, '#489455')}
      </div>
      ${seal}
    </div>
    <div class="flask">
      <button data-action="potion" aria-label="Potion (Q), ${potions} remaining" class="${potions ? '' : 'spent'}" style="--tint:#d0354a">
        ${icon('potion')}<kbd>Q</kbd><span class="qty">${potions}</span>
      </button>
    </div>
    <div class="sheet ribbon">
      <div class="paper"></div>
      ${crest}
      <svg class="tail" viewBox="0 0 58 54" aria-hidden="true">
        <path d="M2 3H56L29 52Z" fill="#8f2525" stroke="${ink}" stroke-width="2"/>
        <path d="M9 5 29 42 49 5" fill="none" stroke="${gold}" stroke-width="2"/>
        <g transform="translate(29 24)">${star}</g>
      </svg>
      <div class="spells">
        ${spells.map(({id,name,color,cost,cooldown},i) => `
          <button data-slot="${i}" aria-label="${name} (${i+1}), ${cost} mana" style="--tint:${color}" class="${cooldown || mana < cost ? 'spent' : ''}">
            ${icon(id)}
            ${cooldown ? `<span class="timer">${Math.ceil(cooldown)}</span>` : ''}
            <kbd>${i+1}</kbd>
            <svg class="divider" viewBox="0 0 104 16" aria-hidden="true">
              <path d="M10 8H94" stroke="#94532b"/>
              <g transform="translate(52 8) scale(.7)">${star}</g>
              <circle cx="10" cy="8" r="2.5" fill="#822528"/><circle cx="94" cy="8" r="2.5" fill="#822528"/>
            </svg>
          </button>`).join('')}
        <button data-action="book" aria-label="Spellbook (B)">${icon('book')}<kbd>B</kbd></button>
      </div>
    </div>
  </div>`
}
