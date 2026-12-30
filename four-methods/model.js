// 從「互動模擬.html」取出模型函式，讓網頁和驗算共用同一份程式。
const fs = require('fs')
const path = require('path')
const vm = require('vm')

const html = fs.readFileSync(path.join(__dirname, '互動模擬.html'), 'utf8')
const script = html.slice(html.indexOf('<script>') + '<script>'.length)
// 只取計算部分，不執行畫面程式
const model = script.slice(0, script.indexOf('const get = id'))

const context = vm.createContext({ Math })
vm.runInContext(model.replace(/^(const|let) /gm, 'var '), context)

// 預設值與報告相同：τ = 8 分鐘、σ = 3 mg/dL、h = 6 分鐘
const DEFAULTS = { tau: 8, noise: 3, gain: 6 }

function median(values) {
  if (!values.length) return null
  const a = values.slice().sort((x, y) => x - y)
  return (a[Math.floor((a.length - 1) / 2)] + a[Math.floor(a.length / 2)]) / 2
}

module.exports = { methods: Array.from(context.methods), run: context.run, evaluate: context.evaluate, DEFAULTS, median }
