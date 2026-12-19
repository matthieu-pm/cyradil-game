const gold = 'url(#rel-gold)'
const steel = 'url(#rel-steel)'
const rim = 'url(#rel-rim)'
const brass = 'url(#rel-brass)'

function gradient(id, colors, direction = 'x1="0%" y1="0%" x2="0%" y2="100%"', type = 'linearGradient') {
  return `<${type} id="rel-${id}" ${direction}>${colors.split(' ').map((color, i, stops) =>
    `<stop offset="${i / (stops.length - 1)}" stop-color="${color}"/>`
  ).join('')}</${type}>`
}

const defs = `
  ${gradient('gold', '#fff2bf #d8aa63 #82542f #513524 #cca76b #f7dfa1 #916238')}
  ${gradient('rim', '#fff7d1 #b49056 #664327 #d4ae6e #603b23 #f7d892 #a78049', 'x2="90%" y2="50%"')}
  ${gradient('steel', '#827864 #524d49 #302a2a #171516 #413931 #24201f #100f10')}
  ${gradient('brass', '#fff1bb #c19760 #714931 #40281b', 'x2="20%" y2="100%"')}
  ${gradient('base', '#473d37 #211d1e #120f11 #1b1716 #100e0e')}
  ${gradient('green', '#1d633d #c3ffa1 #7ada71 #50af55 #155943 #0d3829')}
  ${gradient('xp', '#fff2bd #f4bc5b #b5712a')}
  ${gradient('ruby', '#ffbc73 #ff4d31 #e30d26 #9e031f #51051a #350416', 'cx="46%" cy="83%" r="80%"', 'radialGradient')}
  ${gradient('blue', '#87ffff #27adff #1959f0 #2224a4 #0a146f #0b0737', 'cx="46%" cy="83%" r="80%"', 'radialGradient')}
  ${gradient('glass', '#ffffff00 #ffffff00 #0300090d #09031280 #100310cf', 'cx="50%" cy="47%" r="54%"', 'radialGradient')}
  ${gradient('shine', '#fff9e6d9 #ffffff33 #ffffff00')}
  <clipPath id="rel-ball"><circle r="55"/></clipPath>
  <g id="rel-wing" stroke="#140f0b" stroke-width="2" stroke-linejoin="round">
    <path d="M-39 49Q-104 48 -139 -60Q-117 -36 -55 -27Z" fill="${steel}"/>
    ${[0,1,2,3,4].map(i => `
      <g transform="rotate(${-i * 13}) scale(${1 - i * .095})">
        <path d="M-54 2Q-110 8 -141 -66Q-123 -40 -86 -37Q-61 -34 -44 -14Z" fill="${brass}"/>
        <path d="M-61 -5Q-100 -6 -133 -54Q-118 -37 -85 -33Q-68 -31 -58 -16Z" fill="${steel}" stroke-width="1"/>
        <path d="M-67 -15Q-97 -17 -119 -40Q-98 -26 -70 -23L-61 -16Z" fill="${gold}" stroke="none"/>
        <path d="M-139 -62Q-121 -40 -91 -37" stroke="#fff4c2" stroke-width="1" fill="none"/>
      </g>`).join('')}
    <path d="M-24 64C-80 62 -94 10 -77 -15C-99 4 -119 -15 -114 -30C-102 -14 -91 -38 -67 -28L-48 -18Z" fill="${gold}"/>
    <path d="M-31 60C-82 48 -83 1 -66 -26C-88 -34 -103 -14 -111 -24Q-104 -7 -76 -22Q-85 28 -31 60Z" fill="${steel}" stroke-width="1"/>
    <path d="M-64 4Q-105 -6 -106 -47Q-96 -32 -73 -33L-51 -31Z" fill="${brass}"/>
    <path d="M-62 -3Q-90 -10 -101 -38Q-94 -30 -75 -29L-56 -27Z" fill="${steel}" stroke-width="1"/>
    <path d="M-66 -10L-92 -28L-66 -21Z" fill="${gold}" stroke="none"/>
  </g>
  <g id="rel-clasp" stroke="#1b110d" stroke-linejoin="round">
    <path d="M-42 -47Q-13 -63 0 -81Q13 -63 42 -47L21 -49L0 -41L-21 -49Z" fill="${gold}" stroke-width="2"/>
    <path d="M-27 -53L0 -72L27 -53L0 -47Z" fill="${steel}"/>
    <path d="M-9 -61L0 -78L9 -61L0 -44Z" fill="${rim}"/>
    <path d="M-5 -61L0 -72L5 -61L0 -50Z" fill="currentColor"/>
    <path d="M-4 -61L0 -70L1 -61L0 -56Z" fill="#fff9d6" stroke="none" opacity=".8"/>
  </g>`

function orb(kind, value, x, side) {
  const life = kind === 'ruby'
  const color = life ? '#ff4c42' : '#53dfff'
  const y = 55 - value * 1.1
  const wave = `M-59 ${y}q14 -4 30 0t30 0t30 0t30 0`
  return `
    <g transform="translate(${x} 105)" color="${color}">
      <use href="#rel-wing" transform="scale(${side} 1)"/>
      <circle r="67" fill="${gold}" stroke="#140e0c" stroke-width="3"/>
      <circle r="64" fill="${steel}" stroke="#423022" stroke-width="1.5"/>
      <circle r="61" fill="none" stroke="${rim}" stroke-dasharray="1 5" stroke-width="3"/>
      <circle r="58" fill="${rim}" stroke="#0f0b0a" stroke-width="1.5"/>
      <circle r="55" fill="#120f19" stroke="#140b0b" stroke-width="2"/>
      <g clip-path="url(#rel-ball)">
        <path d="${wave}V60H-59Z" fill="url(#rel-${kind})"/>
        <path d="${wave}" stroke="currentColor" fill="none" stroke-width="3"/>
        <path d="${wave}" stroke="#fff" opacity=".75" fill="none"/>
        ${Array.from({ length: 28 }, (_, i) => {
          const py = 50 - ((i * 19) % 93)
          return py < y ? '' : `<circle cx="${(i * 37) % 95 - 47}" cy="${py}" r="${i % 5 === 0 ? 1.5 : .8}" fill="#fffada" opacity="${.22 + i % 4 * .12}"/>`
        }).join('')}
        ${y < 27 ? `<path d="M-55 20Q-24 59 19 29Q39 15 56 24C30 19 2 69 -55 20Z" fill="#ffffff38"/>` : ''}
        <circle r="55" fill="url(#rel-glass)"/>
        <ellipse rx="39" ry="17" cy="-33" fill="url(#rel-shine)" transform="rotate(-16)" opacity=".55"/>
        <path d="M-41 -24Q-26 -50 2 -49Q-24 -44 -34 -25Z" fill="#fff" opacity=".77"/>
        <path d="M-48 14A49 49 0 0 0 46 16" stroke="currentColor" fill="none" stroke-width="2.3" opacity=".84"/>
        <path d="M32 -34Q48 -20 47 -1Q42 -20 32 -34" fill="#ffffff94"/>
        <ellipse cy="41" rx="14" ry="2" fill="#fff8d8" opacity=".43"/>
      </g>
      <use href="#rel-clasp"/>
      <use href="#rel-clasp" transform="scale(.89 -.99)"/>
      <use href="#rel-clasp" transform="rotate(${-90 * side}) scale(.7 1)"/>
      <g fill="#fff6e3" text-anchor="middle" class="rel-readout">
        <text y="-6" font-size="12" font-weight="700" letter-spacing="1.6">${life ? 'HEALTH' : 'MANA'}</text>
        <text y="17" font-size="23" font-weight="700">${value}<tspan font-size="15" font-weight="500"> / 100</tspan></text>
      </g>
    </g>`
}

function panel(hp, mana, stamina, xp) {
  const staminaWidth = 362 * stamina / 100
  return `
    <svg class="rel-art" width="1000" height="190" viewBox="0 0 1000 190" aria-hidden="true">
      <defs>${defs}</defs>
      <path d="M216 53H784V156L753 169H247L216 156Z" fill="${gold}" stroke="#160e0a" stroke-width="3"/>
      <path d="M224 59H776V155L744 164H256L224 155Z" fill="url(#rel-base)" stroke="#42291a" stroke-width="2"/>
      <path d="M239 64H761M250 151H750" stroke="${rim}" stroke-width="1.5"/>
      <rect x="260" y="156" width="480" height="8" fill="#241813" stroke="#805733"/>
      <rect x="260" y="157" width="${4.8 * xp}" height="6" fill="url(#rel-xp)"/>
      ${Array.from({length: 9}, (_, i) => `<path d="M${308 + i * 48} 156v8" stroke="#1b110c" stroke-width="2"/>`).join('')}
      <path d="M298 53L313 40H687L702 53L687 66H313Z" fill="${rim}" stroke="#180f0d" stroke-width="2"/>
      <path d="M304 53L315 43H685L696 53L685 63H315Z" fill="#121514" stroke="#583f28"/>
      <clipPath id="rel-endurance"><path d="M311 53L319 45H681L689 53L681 61H319Z"/></clipPath>
      <g clip-path="url(#rel-endurance)">
        <rect x="311" y="45" width="378" height="16" fill="#152b21"/>
        <rect x="311" y="45" width="${stamina ? 8 + staminaWidth + (stamina === 100 ? 8 : 0) : 0}" height="16" fill="url(#rel-green)"/>
        <path d="M319 46H681" stroke="#ffffbc" opacity=".5"/>
      </g>
      <text x="500" y="57.5" class="rel-readout" text-anchor="middle" font-size="12" font-weight="700" fill="#fffae8" letter-spacing="1.4">STAMINA  ·  ${stamina} / 100</text>
      ${[1,-1].map(s => `
        <g transform="translate(500 0) scale(${s} 1)" stroke="#1e130f">
          <path d="M-237 58Q-215 46 -177 38L-192 53L-174 66L-215 63Z" fill="${brass}"/>
          <path d="M-227 57L-187 43L-199 53L-186 62Z" fill="${steel}"/>
          <path d="M-218 56L-198 49L-206 54L-198 58Z" fill="${rim}"/>
          <path d="M-82 166L-38 166Q-22 165 -9 150L0 169L-30 177L-20 169Q-41 176 -82 166Z" fill="${gold}"/>
        </g>`).join('')}
      <path d="M500 143L523 164L500 186L477 164Z" fill="${gold}" stroke="#201812" stroke-width="2"/>
      <path d="M500 148L517 164L500 181L483 164Z" fill="#24191b" stroke="#473525"/>
      <text x="500" y="171" text-anchor="middle" font-size="20" font-weight="700" fill="#ffedba">8</text>
      ${orb('ruby', hp, 220, 1)}
      ${orb('blue', mana, 780, -1)}
    </svg>`
}

const style = `
.relic {
  position: absolute;
  bottom: 5px;
  left: calc(50% - 500px);
  width: 1000px;
  height: 190px;
  pointer-events: none;
  font-family: Cinzel, Georgia, serif;
  font-variant-numeric: lining-nums tabular-nums;
  --frame: linear-gradient(155deg,#fff1ad,#b98043 22%,#edcb89 34%,#59391f 53%,#bc945a 74%,#f7d795 84%,#82522f);
}
.relic .rel-art {
  position: absolute;
  inset: 0;
  filter: drop-shadow(0 5px 5px #090401b5);
}
.relic .rel-readout {
  paint-order: stroke fill;
  stroke: #120a0ca8;
  stroke-width: 2px;
  stroke-linejoin: round;
  text-shadow: 0 2px 3px #160a09, 0 0 7px #130a0b;
}
.relic .rel-button {
  pointer-events: auto;
  position: absolute;
  top: 72px;
  width: 66px;
  height: 66px;
  display: grid;
  place-items: center;
  font: 700 16px/1 Cinzel, Georgia, serif;
  background: var(--frame);
  color: #ffefc7;
  border-radius: 7px;
  box-shadow: 0 0 0 2px #0e0b0a,0 4px 5px 2px #000b;
  cursor: pointer;
}
.relic .rel-button > * {pointer-events: none}
.relic .rel-button .rel-icon {
  position: absolute;
  inset: 3px;
  padding: 2px;
  border-radius: inherit;
  background: radial-gradient(ellipse at 50% 70%,color-mix(in srgb,var(--glow) 58%,#160f13),#130d13 80%);
  box-shadow: inset 0 0 0 2px #0e0a09, inset 0 0 0 3px #ffe4ae4f, inset 0 0 12px 4px #000c;
}
.relic .rel-icon svg {display: block; width: 100%; height: 100%}
.relic .rel-button[data-action] {width: 49px; height: 49px; top: 81px; border-radius: 50%}
.relic .rel-button[data-action] .rel-key {bottom: -16px}
.relic .rel-key, .relic .rel-count {
  display: grid;
  place-items: center;
  position: absolute;
  bottom: -10px;
  height: 22px;
  min-width: 25px;
  background: linear-gradient(#382b22,#110d0b) padding-box,var(--frame) border-box;
  border: 1.5px solid transparent;
  border-radius: 5px;
  box-shadow: 0 1px 3px 1px #000d;
  text-shadow: 0 1px 2px #000;
}
.relic .rel-count {
  top: -5px;
  right: -3px;
  height: 19px;
  min-width: 19px;
  font-size: 13px;
  border-radius: 50%;
}
.relic .rel-cooling {
  position: absolute;
  inset: 3px;
  display: grid;
  place-items: center;
  font-size: 24px;
  color: #fff;
  border-radius: inherit;
  background: #07040ace;
}
.relic .rel-empty .rel-icon {filter: grayscale(.85) brightness(.53)}
.relic .rel-button:is(:hover,:focus-visible) {
  filter: brightness(1.25);
  box-shadow: 0 0 0 1px #ffeab8, 0 0 14px var(--glow);
  outline: none;
}
.relic .rel-button:active {transform: translateY(2px)}
`

export default function render({hp, mana, stamina, xp, potions, spells, icon}) {
  const life = Math.round(hp)
  const magic = Math.round(mana)
  const energy = Math.round(stamina)
  return `<div class="relic" role="group" aria-label="Elara, level 8 mage. ${Math.round(xp)}% XP. Health ${life}, mana ${magic}, stamina ${energy}">
    <style>${style}</style>
    ${panel(life, magic, energy, xp)}
    <button class="rel-button ${potions ? '' : 'rel-empty'}" style="left:293px;--glow:#b82e36" data-action="potion" aria-label="Use potion, ${potions} left (Q)">
      <span class="rel-icon">${icon('potion')}</span>
      <span class="rel-count">${potions}</span>
      <span class="rel-key">Q</span>
    </button>
    ${spells.map(({id, name, color, cost, cooldown}, index) => `
      <button class="rel-button ${mana < cost ? 'rel-empty' : ''}" style="left:${353 + index * 76}px;--glow:${color}" data-slot="${index}" aria-label="${name} (${index + 1})">
        <span class="rel-icon">${icon(id)}</span>
        ${cooldown > 0 ? `<span class="rel-cooling">${Math.ceil(cooldown)}</span>` : ''}
        <span class="rel-key">${index + 1}</span>
      </button>`).join('')}
    <button class="rel-button" style="left:658px;--glow:#cca35a" data-action="book" aria-label="Spellbook (B)">
      <span class="rel-icon">${icon('book')}</span>
      <span class="rel-key">B</span>
    </button>
  </div>`
}
