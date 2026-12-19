const art = {
  bag: `
    <path fill="#8f4426" d="M22 18V8L27 4h10l5 4v10h-6v-8h-8v8Z"/>
    <path fill="#70301f" d="M8 26 3 35v16l7 4h44l7-4V35l-5-9Z"/>
    <path fill="#b85e31" d="M10 22h44v32l-7 6H17l-7-6Z"/>
    <path fill="#d78542" d="M16 36h32v17H16Z"/>
    <path fill="#ec9a48" d="m8 17 6-5h36l6 5-2 12-22 8-22-8Z"/>
    <path d="M15 16h34" stroke="#ffe296" stroke-width="3"/>
    <path fill="#81402d" d="M26 20h12v27H26Z"/>
    <path fill="#ffce57" d="M23 27h18v14H23Z"/>
    <path stroke="#93522a" stroke-width="4" d="M29 34h6"/>`,
  coins: `
    <path fill="#c17724" d="M5 34h38v17C41 62 7 62 5 51Z"/>
    <path d="M6 43q18 9 36 0M6 50q18 9 36 0" fill="none"/>
    <ellipse cx="24" cy="34" rx="19" ry="8" fill="#ffde66"/>
    <circle cx="40" cy="27" r="20" fill="#e88e25"/>
    <circle cx="40" cy="25" r="17" stroke="#fff499" stroke-width="4" fill="#ffc437"/>
    <path fill="#bd691e" stroke="none" d="m40 14 8 11-8 11-8-11Z"/>`,
  tooth: `
    <path fill="#d59d68" d="M12 14Q37 28 54 14 50 48 7 58q20-20 5-44Z"/>
    <path fill="#ffedc8" stroke="none" d="M24 24q12 4 22-1Q38 44 14 54q14-14 10-30Z"/>
    <path fill="#fffae8" d="M10 9q21-10 45 4l-3 9q-24 8-40-2Z"/>`,
  pelt: `
    <path fill="#855543" d="m7 13 9-7 11 8 6-9 5 10 13-7 7 9-10 10-1 13 10 11-8 6-10-9-8 12-7-12-10 7-8-6 10-11-1-15Z"/>
    <path fill="#bd8f65" stroke="none" d="m10 14 7-4 9 9 6-6 6 6 13-6-10 14v12l-9 13-9-14-2-14Z"/>
    <path fill="#ffdaa3" stroke="none" d="m23 24 8 5 9-6-8 21Z"/>`,
  band: `
    <ellipse cx="32" cy="32" rx="17" ry="23" transform="rotate(42 32 32)" fill="none" stroke="#222336" stroke-width="15"/>
    <ellipse cx="32" cy="32" rx="17" ry="23" transform="rotate(42 32 32)" fill="none" stroke="#8794ae" stroke-width="10"/>
    <path stroke="#eef8ff" stroke-width="5" fill="none" d="M12 36q3-16 20-23m11 35 6-6"/>`,
  longsword: `
    <path fill="#b5cee5" d="M56 3 60 4 57 18 28 47 17 36 46 7Z"/>
    <path fill="#f3ffff" stroke="none" d="M57 5 21 41l-3-4L47 8Z"/>
    <path fill="#6986b5" stroke="none" d="m57 8-3 10-26 27-4-4Z"/>
    <path fill="#774235" d="m17 39 8 8-13 13-9-8Z"/>
    <path fill="#f5bc54" d="m9 26 9 2 17 17 2 10-8-4-15-16ZM5 48l11 11-8 1-6-6Z"/>
    <path fill="#7eeafb" d="m22 34 8 8-7 3-5-5Z"/>`,
  scepter: `
    <path fill="#d58a33" d="m4 53 33-33 7 7-33 33-7-1Z"/>
    <path stroke="#ffe483" stroke-width="3" d="m8 54 28-28"/>
    <path fill="#ffb430" d="m43 2 4 9 11-5-3 12 8 4-10 5 2 11-11-3-5 10-5-10-11 3 3-11-9-5 10-5-2-11 12 5Z"/>
    <circle cx="40" cy="22" r="11" fill="#ffffa6"/>
    <path stroke="none" fill="#fff" d="m40 8 4 11 10 3-10 3-4 11-4-11-10-3 10-3Z"/>
    <path fill="#efb242" d="m12 41 11 11-4 4L8 45Z"/>`,
  dirk: `
    <path fill="#94a7ce" d="M56 6Q61 30 33 46L18 31Q39 28 56 6Z"/>
    <path stroke="none" fill="#edf9ff" d="M55 10Q51 27 28 38l-7-6Q42 26 55 10Z"/>
    <path stroke="none" fill="#597398" d="M54 19Q50 34 33 44l-4-4Z"/>
    <path fill="#743b50" d="m9 47 11-11 8 8-11 12-10 3-3-4Z"/>
    <path fill="#cc98ff" d="m10 22 9 7 17 12 6 12-12-6-15-14ZM9 45l10 10-4 4L5 49Z"/>
    <circle cx="25" cy="38" r="5" fill="#f7bb43"/>`,
  bow: `
    <path fill="none" stroke="#fff0bd" stroke-width="2" d="M7 8v48h48"/>
    <path fill="#cd7940" d="M4 5q9 6 18 6 10-1 16 11l5 4 2 7q12 4 10 16l5 10-6 2-6-11q2-9-10-13L27 23Q24 16 14 17L4 10Z"/>
    <path stroke="#fff4af" stroke-width="3" d="m9 54 42-42"/>
    <path fill="#c6ffad" d="m41 10 20-7-7 20-4-9Z"/>
    <path stroke="#84d77b" stroke-width="5" d="m9 44-1 10 11-2"/>`,
  staff: `
    <path fill="#985347" d="m4 55 31-31 6 6L10 61l-6-1Z"/>
    <path stroke="#ffca71" stroke-width="3" d="m8 55 26-26"/>
    <path fill="#efae45" d="m24 14 5-6 2 15 10 10 15 2-6 5-15-2-9-9ZM12 45l7 7-5 5-7-7z"/>
    <path fill="#ffda74" d="m25 31 8 8 5-5-8-8z"/>
    <path fill="#24dacb" d="M56 3 35 12l-2 12 8 7 12-4Z"/>
    <path fill="#1989aa" stroke="none" d="M55 6 42 21l-1 8 10-3Z"/>
    <path fill="#c1fff6" stroke="none" d="M54 6 36 13l-2 10 8-4Z"/>
    <path fill="#fff6af" stroke="none" d="m17 16 2 7 7 2-7 2-2 7-2-7-7-2 7-2zm28 26 2 5 5 2-5 2-2 5-2-5-5-2 5-2Z"/>`,
  ember: `
    <path fill="#d13226" d="M32 60C9 59 3 39 15 21l3 11C30 22 22 14 29 3c5 12 16 11 15 26l6-9c11 21 3 37-18 40Z"/>
    <path stroke="none" fill="#ff8632" d="M29 56Q9 50 18 34l4 4c9-7 11-13 9-24 13 13 5 19 10 24l8-8q5 22-20 26Z"/>
    <path stroke="none" fill="#ffe475" d="M32 57Q15 51 27 38v6q8-5 8-16 17 23-3 29Z"/>
    <path stroke="none" fill="#ffffda" d="M33 57q-8-4 2-14 6 13-2 14Z"/>
    <path stroke="none" fill="#ffae32" d="m15 17 3-10 2 7zM48 9l5 4-5 4ZM5 36l1-8 4 5Z"/>`,
  frost: `
    <path fill="#65c7ff" d="m5 56 13-28 37-22-17 36z"/>
    <path stroke="none" fill="#367aea" d="m8 54 21-20L52 9 37 41z"/>
    <path stroke="none" fill="#bffbff" d="m8 54 12-24 32-21-26 24z"/>
    <path stroke="none" fill="#f3ffff" d="m7 55 19-25 26-21-22 26z"/>
    <path fill="#69dcff" d="m35 50 23-20-4 13zM10 28l7-18 9-5z"/>
    <path stroke="none" fill="#fff" d="m43 2 2 6 5 1-5 2-2 6-2-6-5-2 5-1zM25 47l2 5 5 2-5 1-2 6-2-6-5-1 5-2z"/>`,
  mend: `
    <path fill="#218955" d="M30 55C5 51 10 36 4 27q24 2 26 28ZM34 55q1-25 26-30C52 37 60 49 34 55Z"/>
    <path stroke="none" fill="#88fa85" d="M31 55 9 31q19 6 22 24Zm3-1 21-24q-18 9-21 24Z"/>
    <path fill="#70ffb3" d="M32 4q2 19 19 20-16 3-19 21-2-18-19-21Q29 23 32 4Z"/>
    <path fill="#efffd4" stroke="none" d="m32 12 3 9 9 3-9 3-3 10-3-10-9-3 9-3zM10 10l2 4 4 2-4 1-2 5-1-5-5-1 5-2zm41-6 2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>`,
  blink: `
    <path stroke="#b288ff" fill="none" stroke-width="3" d="M15 47C3 23 32 3 47 16M50 20C66 39 36 63 22 52"/>
    <path fill="#7e4adb" d="M55 5 39 28l16 1L12 59l15-24-16-2Z"/>
    <path stroke="none" fill="#dbbaff" d="M55 5 33 31l15 1L12 59l19-25-14-2Z"/>
    <path stroke="none" fill="#fff" d="m48 12-18 20 9 1-21 20 14-19-8-2zM13 8l2 7 6 2-6 2-2 7-2-7-6-2 6-2zM50 40l2 7 7 2-7 2-2 7-2-7-7-2 7-2z"/>`,
  potion: `
    <path fill="#e29656" d="M23 4h18l-2 11H25z"/>
    <path fill="#e5efff" d="M22 13h20v7h-3v5c22 8 17 34-1 35H26C7 57 4 33 25 25v-5h-3Z"/>
    <path fill="#b62646" stroke="none" d="M17 37c13-6 19 5 30-1q8 16-10 21H26q-16-5-9-20Z"/>
    <path fill="#ff5874" stroke="none" d="M17 36c12-6 19 5 30-1-4 7-24 9-30 1Z"/>
    <path stroke="white" stroke-width="4" d="m23 34-3 5m0 6 1 2"/><path stroke="#b77c36" stroke-width="4" d="M24 21h16"/>`,
  book: `
    <path fill="#704022" d="m4 10 28 6 28-6v41l-28 6-28-6Z"/>
    <path fill="#e3b46e" d="m7 8 25 6 25-6v38l-25 6-25-6Z"/>
    <path fill="#ffedc8" d="M9 6q14 0 23 6 9-6 23-6v37q-14 0-23 6-9-6-23-6Z"/>
    <path stroke="#976441" fill="none" d="M32 12v36M15 17l11 3m-11 5 11 3m-11 5 11 3"/>
    <path fill="#ae4422" stroke="none" d="m39 10 8-2v24l-4-4-4 6Z"/>`,
  heart: '<path fill="#ff6165" d="M32 56 7 31C-5 13 18 0 32 17 46 0 69 13 57 31Z"/>',
  mana: '<path fill="#68c6ff" d="M32 3C27 17 11 28 11 39a21 21 0 0 0 42 0C53 28 37 17 32 3Z"/>',
  stamina: '<path fill="#a2e565" d="M37 3 9 36h18L22 61l32-36H36Z"/>'
}

export function icon(id) {
  return `<svg viewBox="0 0 64 64" aria-hidden="true" width="100%" height="100%" stroke="#211823" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">${art[id]}</svg>`
}
