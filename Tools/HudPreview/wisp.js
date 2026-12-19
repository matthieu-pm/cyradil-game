const styles = `
.wisp {
  --ivory: #fff8df;
  --gold: #f5dc9f;
  position: absolute;
  inset: 0;
  color: var(--ivory);
  font: 500 14px/1 system-ui, sans-serif;
  font-variant-numeric: tabular-nums;
  text-shadow: 0 1px 3px #0f0b1c, 0 1px 9px #0f0b1c;
  pointer-events: none;
  background:
    radial-gradient(ellipse 525px 235px at 100px 40px, #0d1023db, #0d102379 55%, transparent),
    radial-gradient(ellipse 340px 310px at 95% 91%, #121020a6, transparent),
    radial-gradient(ellipse 270px 172px at 6% 96%, #121020aa, transparent);
}
.wisp .vitals { position: absolute; top: 34px; left: 32px; display: flex; align-items: center; gap: 12px }
.wisp .level { width: 106px; text-align: center; position: relative; margin-top: -6px }
.wisp .level svg { display: block; width: 100%; filter: drop-shadow(0 1px 4px #0e0e1c) }
.wisp .level strong { position: absolute; inset: 0; display: grid; place-items: center; font: 500 36px/1 Cinzel, Georgia, serif }
.wisp .level small { position: absolute; top: 100%; left: 0; width: 100%; color: var(--gold); font: 600 12px/1 system-ui; letter-spacing: 1.4px }
.wisp .name { display: flex; align-items: center; gap: 13px; margin-bottom: 8px; font: 500 28px/1.1 Cinzel, Georgia, serif; letter-spacing: 1px }
.wisp .name span { color: var(--gold); font: 600 12px/1 system-ui; letter-spacing: 3px; text-transform: uppercase }
.wisp .name i { width: 4px; height: 4px; transform: rotate(45deg); background: var(--gold) }
.wisp .name svg { flex: 1; height: 12px; color: var(--gold) }
.wisp .stat { display: grid; grid-template-columns: 19px 188px 29px; gap: 10px; height: 25px; align-items: center; text-align: right }
.wisp .stat svg { width: 19px; color: var(--tone); filter: drop-shadow(0 1px 2px #09071f) }
.wisp .track { height: 8px; transform: skewX(-38deg); background: #080a1db8; box-shadow: 0 0 0 1px #fff3cc3b, 0 2px 6px #050413a8 }
.wisp .track i { display: block; height: 100%; background: linear-gradient(90deg, var(--tone) 0%, var(--light) 96%, white); box-shadow: 0 0 9px color-mix(in srgb, var(--tone) 42%, transparent), inset 0 1px #ffffff57 }
.wisp .stat b { font-size: 15px; font-weight: 600 }
.wisp .cluster { width: 274px; height: 274px; position: absolute; right: 24px; bottom: 24px }
.wisp .orbit { position: absolute; inset: 0; width: 100%; color: var(--gold); filter: drop-shadow(0 1px 4px #0d0a1e) }
.wisp .utility { position: absolute; bottom: 30px; left: 30px; display: flex; align-items: center }
.wisp .action {
  position: relative; width: 128px; height: 128px; display: grid; place-items: center;
  pointer-events: auto; cursor: pointer; color: var(--ivory); background: none;
  clip-path: polygon(50% 0,100% 50%,62% 89%,60% 96%,40% 96%,38% 89%,0 50%);
  outline: none; transition: filter .14s, transform .14s;
}
.wisp .cluster .action { position: absolute; top: 73px; left: 73px }
.wisp .cluster [data-slot="0"] { top: 5px }
.wisp .cluster [data-slot="1"] { left: 141px }
.wisp .cluster [data-slot="2"] { top: 141px }
.wisp .cluster [data-slot="3"] { left: 5px }
.wisp .utility .action { width: 106px; height: 106px }
.wisp .action::before {
  content: ""; position: absolute; inset: 18.5%; transform: rotate(45deg);
  border: 1.5px solid #fff4d8c7; border-radius: 9%;
  background: radial-gradient(ellipse at 68% 68%, color-mix(in srgb, var(--tone) 38%, transparent), transparent 68%), #101125e8;
  box-shadow: 0 1px 8px #000b, inset 0 0 0 4px #141428, inset 0 0 0 5px #fff1d333;
}
.wisp .action::after {
  content: ""; position: absolute; top: 9%; width: 6%; aspect-ratio: 1;
  background: var(--tone); transform: rotate(45deg); box-shadow: 0 0 8px var(--tone);
}
.wisp .action:hover, .wisp .action:focus-visible { transform: scale(1.065); filter: brightness(1.22) }
.wisp .action:focus-visible::before { border: 3px solid white }
.wisp .action:active { transform: scale(.96) }
.wisp .action .glyph { position: absolute; inset: 24% 24% 26%; filter: drop-shadow(0 2px 3px #080718aa) }
.wisp .action kbd {
  position: absolute; bottom: 6%; display: grid; place-items: center; width: 24px; height: 22px;
  color: #242135; background: var(--ivory); border-radius: 6px; box-shadow: 0 1px 5px #0c0819;
  font: 700 14px/1 system-ui; text-shadow: none;
}
.wisp .utility kbd { bottom: 5%; width: 21px; height: 20px; font-size: 13px }
.wisp .count { position: absolute; right: 17%; font: 700 15px/1 system-ui; text-shadow: 0 1px 4px black }
.wisp .spent .glyph { opacity: .31; filter: grayscale(.85) }
.wisp .timer { position: relative; font: 600 24px/1 system-ui; text-shadow: 0 1px 5px #000 }
`

const star = '<path fill="currentColor" d="M0 -9 Q1 -1 6 0 Q1 1 0 9 Q-1 1 -6 0 Q-1 -1 0 -9"/>'

function level(xp) {
  return `<div class="level" aria-label="Level 8, ${xp}% XP">
    <svg viewBox="0 0 106 106" aria-hidden="true" fill="none" stroke="#f5dc9f">
      <circle cx="53" cy="53" r="36" fill="#12132899" stroke-opacity=".48"/>
      <circle cx="53" cy="53" r="41" stroke-opacity=".25" stroke-width="2"/>
      <circle cx="53" cy="53" r="41" pathLength="100" stroke-width="2.5"
        stroke-dasharray="${xp} 100" transform="rotate(-90 53 53)"/>
      <g transform="rotate(${xp * 3.6} 53 53)"><circle cx="53" cy="12" r="3" fill="currentColor"/></g>
      <path d="M24 33 Q8 73 50 88 Q18 66 24 33Z" fill="#f5dc9f" stroke="none"/>
      <g stroke="none" transform="translate(78 24)">${star}</g>
      <g stroke="none" transform="translate(53 11)">${star}</g>
      <g fill="#f5dc9f" stroke="none">
        <circle cx="20" cy="20" r="1.7"/><circle cx="14" cy="28" r="1"/>
        <circle cx="84" cy="87" r="1.5"/><circle cx="89" cy="82" r="1"/>
        <circle cx="72" cy="34" r="1.4"/>
      </g>
    </svg>
    <strong>8</strong><small>${Math.round(xp)}% XP</small>
  </div>`
}

function stat(name, value, tone, light, path) {
  return `<div class="stat" style="--tone:${tone};--light:${light}" aria-label="${name} ${value} of 100">
    <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path fill-rule="evenodd" d="${path}"/></svg>
    <span class="track"><i style="width:${value}%"></i></span>
    <b>${Math.round(value)}</b>
  </div>`
}

function orbit() {
  return `<svg class="orbit" viewBox="0 0 274 274" fill="currentColor" aria-hidden="true">
    <g transform="translate(137 137) scale(1.1)">${star}</g>
    <circle cx="137" cy="137" r="107" fill="none" stroke="currentColor" opacity=".48"/>
    ${[0,90,180,270].map(angle => `
      <g transform="rotate(${angle} 137 137)">
        <path d="M46 69 Q54 55 68 46" fill="none" stroke="currentColor"/>
        <path d="M61 56 L66 61 61 66 56 61Z"/>
        <circle cx="73" cy="43" r="1.7"/><circle cx="79" cy="40" r=".9"/>
      </g>`).join('')}
    <g transform="translate(42 52) scale(.8)">${star}</g>
    <g transform="translate(222 231) scale(.55)">${star}</g>
  </svg>`
}

export default function render({hp, mana, stamina, xp, potions, spells, icon}) {
  const action = (attribute, label, key, id, tone, spent, overlay = '') => `
    <button class="action${spent ? ' spent' : ''}" type="button" ${attribute} aria-label="${label} (${key})" style="--tone:${tone}">
      <span class="glyph">${icon(id)}</span>${overlay}<kbd>${key}</kbd>
    </button>`

  return `<div class="wisp">
    <style>${styles}</style>
    <div class="vitals">
      ${level(xp)}
      <div>
        <div class="name">Elara<i></i><span>Mage</span>
          <svg viewBox="0 0 92 12" aria-hidden="true">
            <path d="M0 6H68M78 6H84" stroke="currentColor" opacity=".55"/>
            <g transform="translate(72 6) scale(.67)">${star}</g>
            <circle cx="89" cy="6" r="1.5" fill="currentColor"/>
          </svg>
        </div>
        ${stat('Health', hp, '#ff737b', '#ffb2a1', 'M12 21 3 12C-3 5 7 -1 12 6C17 -1 27 5 21 12Z')}
        ${stat('Mana', mana, '#62afff', '#99edff', 'M12 1C9 6 4 11 4 14A8 8 0 0 0 20 14C20 11 15 6 12 1ZM7 13Q7 19 13 19Q8 17 7 13')}
        ${stat('Stamina', stamina, '#73d9a1', '#dcf69e', 'M15 1 4 14H11L9 23 21 9H13Z')}
      </div>
    </div>
    <div class="utility">
      ${action('data-action="potion"', 'Potion', 'Q', 'potion', '#ff907d', !potions, `<span class="count">${potions}</span>`)}
      ${action('data-action="book"', 'Spellbook', 'B', 'book', '#f4cf90', false)}
    </div>
    <div class="cluster">
      ${orbit()}
      ${spells.map(({id, name, color, cost, cooldown}, index) =>
        action(`data-slot="${index}"`, name, index + 1, id, color, cooldown > 0 || mana < cost,
          cooldown > 0 ? `<span class="timer">${Math.ceil(cooldown)}</span>` : '')
      ).join('')}
    </div>
  </div>`
}
