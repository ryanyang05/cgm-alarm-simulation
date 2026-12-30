// 用「互動模擬.html」的模型，重算 ../bias-and-cap 的兩份原始結果，逐筆比對。
// 用法：node cross-check.js（不需要安裝套件）
const fs = require('fs')
const path = require('path')
const assert = require('assert')
const { run, DEFAULTS } = require('./model')

function readCsv(name) {
  const text = fs.readFileSync(path.join(__dirname, '..', 'bias-and-cap', name), 'utf8').replace(/^\uFEFF/, '')
  return text.trim().split(/\r?\n/).slice(1).map(line => line.split(','))
}

// 七點迴歸加上有上限的補償，連續三筆低於 70 mg/dL 才發報
function firstAlarm(raw, bias, cap) {
  let count = 0
  for (let t = 20; t <= 65; t++) {
    let mean = 0, slope = 0
    for (let j = -3; j <= 3; j++) {
      const y = raw[t - 3 + j] + bias
      mean += y / 7
      slope += j * y / 28
    }
    const estimate = mean + 3 * slope + Math.max(-cap, Math.min(cap, DEFAULTS.gain * slope))
    count = estimate < 70 ? count + 1 : 0
    if (count === 3) return t
  }
  return -1
}
const reading = (seed, low) => run({ ...DEFAULTS, seed, low })[1]

// 固定偏差：五種偏差，各 200 次
let checked = 0
for (const row of readCsv('bias_original.csv')) {
  const alarm = firstAlarm(reading(+row[1], false), +row[0], 18)
  assert.strictEqual(alarm, row[7] === '' ? -1 : +row[7], `偏差 ${row[0]}，種子 ${row[1]}`)
  checked++
}
console.log(`固定偏差：${checked.toLocaleString()} 筆相同`)

// 補償上限：兩種偏差、兩種上限、兩條曲線，各一萬次
checked = 0
for (const row of readCsv('paired_original.csv')) {
  const [seed, ...expected] = row.map(Number)
  const low = reading(seed, true), safe = reading(seed, false)
  const actual = []
  for (const bias of [0, -4]) for (const cap of [18, 12]) {
    const alarm = firstAlarm(low, bias, cap)
    assert(alarm >= 0, `種子 ${seed} 漏報`)
    actual.push(alarm - 41, Number(firstAlarm(safe, bias, cap) >= 0))
  }
  assert.deepStrictEqual(actual, expected, `種子 ${seed}`)
  checked += actual.length
}
console.log(`補償上限：${checked.toLocaleString()} 筆相同`)
