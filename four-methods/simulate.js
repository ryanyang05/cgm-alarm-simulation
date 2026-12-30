// 重算書面報告的表 9、表 10 與一萬次測試，並核對是否和報告相同。
// 用法：node simulate.js（不需要安裝套件）
const fs = require('fs')
const path = require('path')
const assert = require('assert')
const { methods, run, evaluate, DEFAULTS, median } = require('./model')

const OUT = path.join(__dirname, 'results')
fs.mkdirSync(OUT, { recursive: true })

// 同一個種子跑兩條曲線：low 是「跌破門檻」，safe 是「接近後回升」
function trials(options, first, last) {
  const stats = methods.map(name => ({ name, error: 0, delays: [], early: 0, missed: 0, falseSeeds: [] }))
  for (let seed = first; seed <= last; seed++) {
    const low = evaluate(run({ ...options, seed, low: true }))
    const safe = evaluate(run({ ...options, seed, low: false }))
    stats.forEach((s, i) => {
      const { time, alarm, error } = low[i]
      s.error += error
      // 提早超過 5 分鐘算過早，晚超過 15 分鐘或沒響算逾時或漏報，都不列入中位數
      if (alarm < 0 || alarm > time + 15) s.missed++
      else if (alarm < time - 5) s.early++
      else s.delays.push(alarm - time)
      if (safe[i].alarm >= 0) s.falseSeeds.push(seed)
    })
  }
  const n = last - first + 1
  return stats.map(s => ({
    method: s.name, n, mae: +(s.error / n).toFixed(2), median_delay: median(s.delays), counted: s.delays.length,
    early: s.early, missed: s.missed, false_alarms: s.falseSeeds.length, falseSeeds: s.falseSeeds
  }))
}

function writeCsv(name, rows) {
  const keys = Object.keys(rows[0])
  const text = [keys, ...rows.map(r => keys.map(k => r[k]))].map(r => r.join(',')).join('\r\n') + '\r\n'
  fs.writeFileSync(path.join(OUT, name), '\uFEFF' + text)
}
const strip = rows => rows.map(({ falseSeeds, ...r }) => r)
const pick = (rows, key) => rows.map(r => r[key])

// 表 9：四種方法，種子 1–200
const table9 = trials(DEFAULTS, 1, 200)
console.log('表 9　種子 1–200'); console.table(strip(table9))
assert.deepStrictEqual(pick(table9, 'mae'), [13.55, 23.06, 5.64, 5.64])
assert.deepStrictEqual(pick(table9, 'median_delay'), [7, -4, 0, 3])
assert.deepStrictEqual(pick(table9, 'counted'), [200, 11, 200, 200])
assert.deepStrictEqual(pick(table9, 'false_alarms'), [0, 200, 143, 20])

// 更換雜訊：種子 201–400，以及一萬次
const second = trials(DEFAULTS, 201, 400)
assert.deepStrictEqual(pick(second, 'false_alarms').slice(2), [134, 23])
assert.deepStrictEqual(pick(second, 'median_delay').slice(2), [0.5, 3])
const large = trials(DEFAULTS, 1, 10000)
console.log('一萬次　種子 1–10000'); console.table(strip(large))
assert.deepStrictEqual(pick(large, 'false_alarms').slice(2), [7007, 1291])
assert.deepStrictEqual(pick(large, 'median_delay').slice(2), [1, 3])

// 一萬次分成 50 批，每批 200 次，看連續確認的誤報率會差多少
const batches = Array(50).fill(0)
for (const seed of large[3].falseSeeds) batches[Math.floor((seed - 1) / 200)]++
const range = [Math.min(...batches) / 2, Math.max(...batches) / 2]
console.log(`每 200 次一批，連續確認的誤報率介於 ${range[0]}% 到 ${range[1]}%`)
assert.deepStrictEqual(range, [7.5, 16])

// 表 10：連續確認在不同條件下的結果，種子 1–200
const conditions = [
  ['預設', {}, 3, 20],
  ['感測器反應較快', { tau: 4 }, -1, 147],
  ['反應較快、補償減半', { tau: 4, gain: 3 }, 2, 8],
  ['感測器反應較慢', { tau: 12 }, 7, 3],
  ['雜訊加倍', { noise: 6 }, 3, 114],
  ['補償減半', { gain: 3 }, 6, 1]
]
const table10 = conditions.map(([condition, change, delay, falseAlarms]) => {
  const o = { ...DEFAULTS, ...change }
  const r = trials(o, 1, 200)[3]
  assert.deepStrictEqual([r.median_delay, r.false_alarms], [delay, falseAlarms], condition)
  return { condition, tau_min: o.tau, sigma_mg_dl: o.noise, h_min: o.gain, median_delay: r.median_delay, false_alarms: r.false_alarms }
})
console.log('表 10　連續確認，種子 1–200'); console.table(table10)

writeCsv('table9.csv', strip(table9))
writeCsv('table10.csv', table10)
writeCsv('seeds_201-400.csv', strip(second))
writeCsv('seeds_1-10000.csv', strip(large))

// 圖 3 用的兩條曲線，種子 1。順序為參考血糖、原始讀值、逐點補償、趨勢補償
const curves = {}
for (const low of [true, false]) {
  const lines = run({ ...DEFAULTS, seed: 1, low })
  curves[low ? 'low' : 'near'] = {
    lines: Array.from(lines, a => Array.from(a, v => +v.toFixed(2))),
    alarms: Array.from(evaluate(lines), e => e.alarm)
  }
}
fs.writeFileSync(path.join(OUT, 'curves_seed1.json'), JSON.stringify(curves))
console.log('全部數字和書面報告相同，結果已寫入 results 資料夾。')
