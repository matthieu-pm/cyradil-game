const survey = atlas.local
const village = [
  [
    0,
    -14.22,
    'Guild hall',
    'home',
    'North doors of your inherited hall. Reception and the empty mission board are left of the doors, the bar to the right.',
  ],
  [
    0,
    0,
    'Covered well',
    'wild',
    'The centre of the square and origin of the survey. Tess carries water from here to the garden.',
  ],
  [
    15.4,
    -9.53,
    'Vale family cottage',
    'village',
    'Northeast of the well. Ask Mayor Alden about the family.',
  ],
  [
    -15.4,
    -9.53,
    'Roofless cottage',
    'ruin',
    'The western roof has fallen in. Enter from the south.',
  ],
  [
    -15.3,
    2.98,
    'Old smithy',
    'town',
    'West of the well. Oren works between the forge and the anvil.',
  ],
  [
    12.4,
    13.9,
    'Baker’s cottage',
    'village',
    'The abandoned bakery on the southeast lane.',
  ],
  [
    -15.6,
    18.7,
    'Town hall',
    'capital',
    'Follow the pennants past the long table. Alden stands left of the steps.',
  ],
  [
    -9,
    10,
    'Ruined market',
    'ruin',
    'The stalls southwest of the well give way to the council path.',
  ],
  [
    11,
    -2,
    'Bean garden',
    'wild',
    'Mira tends the beans just off the orchard road.',
  ],
  [
    0,
    -39,
    'Brindle’s hillside',
    'monster',
    'Skirt either wall of the guild hall. Two Timbers at 10 m east and west, 33 m north, guard the Elite alpha. Initial levels 1, 3 and 4.',
  ],
  [
    65,
    -24,
    'Apple orchards',
    'wild',
    'The first grove beyond the stone arch. A proposed pack trail continues east to Pipfold.',
  ],
  [
    -141,
    -103,
    'Western fields',
    'wild',
    'Barley below the wooded rise. The proposed mill path follows the headland north.',
  ],
  [
    -143,
    -134,
    'Wooded hills',
    'wild',
    'A high shoulder northwest of the western fields. Look back across the lanes to the river.',
  ],
  ...survey.crossings.map((n, i) => [
    survey.water[175 - n],
    -n,
    i === 2
      ? 'Stone arch bridge'
      : ['Lower ford', 'South ford', '', 'North ford', 'Upper ford'][i],
    'pass',
    i === 2
      ? 'The road east from the well crosses the south-flowing river here.'
      : 'Look for pale stones. Cross in the shallows, deep water blocks the way.',
  ]),
].map(([x, y, name, kind, note], i) => ({
  x,
  y,
  name,
  kind,
  note,
  c: 0,
  local: true,
  level: i === 9 ? '1–7' : '1',
  rank: [0, 1, 6, 9, 10, 11, 12, 15].includes(i) ? 0 : 1,
}))

function drawVillage(g, layers, zoom) {
  const { sin, cos, min, max, abs } = Math
  const clamp = (x) => min(1, max(0, x))
  const road = (points, color, w) => {
    g.beginPath()
    for (const [x, y] of points) g.lineTo(x, y)
    g.lineWidth = w
    g.strokeStyle = color
    g.stroke()
  }
  g.save()
  g.beginPath()
  g.rect(-225, -175, 450, 350)
  g.clip()
  g.fillStyle = layers.biomes ? '#bec183' : '#ecd6a5'
  g.fillRect(-225, -175, 450, 350)
  for (const [a, b] of [
    [-143, -134],
    [161, -138],
  ]) {
    const glow = g.createRadialGradient(a, b, 1, a, b, 92)
    glow.addColorStop(0, '#506c43a8')
    glow.addColorStop(1, '#506c4300')
    g.fillStyle = glow
    if (layers.biomes) g.fillRect(a - 92, b - 92, 184, 184)
    for (let i = 12; i < 80 && layers.geography; i += 6) {
      g.strokeStyle = '#70543048'
      g.lineWidth = 0.25
      g.beginPath()
      g.ellipse(a, b, i, i * 0.8, -0.4, 0, Math.PI * 2)
      g.stroke()
    }
  }
  if (layers.biomes) {
    for (const [x, n] of survey.fields) {
      g.fillStyle = '#d9ad54'
      g.fillRect(x - 16, -n - 12, 32, 24)
      for (let j = -15; j <= 15; j += 1.2)
        road(
          [
            [x + j, -n - 12],
            [x + j, -n + 12],
          ],
          '#88622f',
          0.28,
        )
    }
    for (const [x, y] of survey.trees) {
      g.beginPath()
      g.arc(x, y, 1.9 + 0.35 * sin(x + y), 0, Math.PI * 2)
      g.fillStyle = sin(x * y) > 0 ? '#66814a' : '#809154'
      g.fill()
      g.strokeStyle = '#3c5334'
      g.lineWidth = 0.22
      g.stroke()
      road(
        [
          [x - 1.3, y],
          [x - 0.8, y - 1],
          [x, y - 1.35],
        ],
        '#d5cb80',
        0.32,
      )
    }
  }
  if (layers.settlements)
    survey.plots.forEach(([x, y, w, h], i) => {
      g.fillStyle = '#ebcc8d88'
      g.fillRect(x - w, y - h, w * 2, h * 2)
      g.strokeStyle = '#376a61'
      g.lineWidth = 0.25
      g.strokeRect(x - w, y - h, w * 2, h * 2)
      if (zoom > 4) {
        g.font = '2.3px Georgia'
        g.textAlign = 'center'
        g.fillStyle = '#624729'
        g.fillText(i + 1, x, y + 0.8)
      }
    })
  if (layers.roads) {
    const east = Array.from({ length: 451 }, (_, i) => i - 225)
    const north = east.filter((v) => abs(v) <= 175)
    const lane = (p) => road(p, '#e5cb91', 3.3)
    survey.crossings.forEach((v, i) =>
      lane(
        east.map((x) => [
          x,
          -v -
            (i === 2
              ? clamp((abs(x) - 47) / 50) * 10 * sin((x - 44) / 24)
              : clamp((abs(x - 38) - 15) / 45) *
                (8 * sin((x - 38) / 29 + i) + 4 * sin(x / 17 + i))),
        ]),
      ),
    )
    for (const [i, x] of [-190, -109, -41, 89, 145, 194].entries())
      lane(north.map((y) => [x + 8 * sin(y / 23 + i) + 4 * cos(y / 15), -y]))
    lane(
      north
        .filter((y) => y < -17)
        .map((y) => [9 * sin(y / 18) * clamp((-y - 22) / 20), -y]),
    )
    lane(north.filter((y) => y > 32).map((y) => [-8 * sin(y / 21), -y]))
  }
  if (layers.geography) {
    const river = survey.water.map((x, i) => [x, i - 175])
    road(river, '#786541', 12)
    road(river, '#9cc5b9', 11)
    road(river, '#4e8d95', 8.4)
    for (const n of survey.crossings) {
      const x = survey.water[175 - n]
      if (n === 7) {
        road(
          [
            [x - 8, -n],
            [x + 8, -n],
          ],
          '#635b48',
          5,
        )
        road(
          [
            [x - 8, -n],
            [x + 8, -n],
          ],
          '#d4c197',
          3.5,
        )
      } else {
        road(
          [
            [x - 5, -n],
            [x + 5, -n],
          ],
          '#a8cdc0',
          6,
        )
        for (let j = -5; j <= 5; j += 1.6)
          road(
            [
              [x + j, -n],
              [x + j + 0.9, -n + 0.35],
            ],
            '#f2e7c8',
            0.8,
          )
      }
    }
  }
  if (layers.settlements) {
    g.fillStyle = '#e3cb96'
    g.fillRect(-23, -19, 46, 39)
    for (const { x, y } of village.slice(0, 7)) {
      const w = y === 0 ? 2 : 4
      g.fillStyle = '#81472c'
      g.fillRect(x - w, y - 5, w * 2, 5)
      g.fillStyle = '#b46939'
      g.fillRect(x - w, y - 4, w * 2, 2)
    }
  }
  g.restore()
}
