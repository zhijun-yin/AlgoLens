'use strict';
// 从同级 CounterLab 导出固定测试域和真实回放组件。WSL 运行时无需再安装 Node。
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const root = path.resolve(process.argv[2] || '../CounterLab');
const Lab = require(path.join(root, 'src/lab.js'));
const algorithms = require(path.join(root, 'src/algorithms.js'));
const {serialize} = require(path.join(root, 'scripts/check-program.cjs'));
const read = file => fs.readFileSync(path.join(root, 'src', file), 'utf8').replace(/\r\n/g,'\n');
const bundle = {
  format: 1,
  tasks: {},
  css: read('style.css'),
  js: ['algorithms.js','lab.js','view.js'].map(read).join('\n')
};
for (const [id, spec] of Object.entries(Lab.topics)) {
  const cases = [];
  for (const input of Lab.cases(id)) {
    const expected = algorithms[id].oracle(input);
    const check = algorithms[id].run(input, 'correct', false).answer;
    if (JSON.stringify(check) !== JSON.stringify(expected)) throw new Error('参考算法不一致 '+id);
    cases.push({input, row:serialize(id, input), expected});
  }
  bundle.tasks[id] = {title:spec.name, domain:spec.domain, cases};
  console.log(id, cases.length);
}
const dest = path.join(__dirname,'..','src','counterlab.json.gz');
fs.writeFileSync(dest,zlib.gzipSync(JSON.stringify(bundle),{level:9}));
