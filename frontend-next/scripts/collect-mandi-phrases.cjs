// Keep regional-language requests aligned with actual UI copy, including tabs,
// calculator field labels and the crop/category catalogue.
const fs = require('node:fs');
const path = require('node:path');
const ts = require('typescript');
const directory = 'src/components/mandi';
const phrases = new Set();
function read(file) {
  const source = ts.createSourceFile(file, fs.readFileSync(file, 'utf8'), ts.ScriptTarget.Latest, true);
  function visit(node) {
    if (ts.isCallExpression(node) && node.expression.getText(source) === 'text' && ts.isStringLiteral(node.arguments[0])) {
      phrases.add(node.arguments[0].text);
    }
    if (ts.isArrayLiteralExpression(node)) {
      node.elements.forEach((item, i) => {
        const next = node.elements[i + 1];
        if (ts.isStringLiteral(item) && next && ts.isStringLiteral(next) && /[\u0900-\u097f]/.test(next.text)) phrases.add(item.text);
      });
    }
    if (ts.isObjectLiteralExpression(node)) {
      const properties = node.properties.filter(ts.isPropertyAssignment);
      if (properties.some(p => p.name.getText(source).replaceAll('"', '') === 'hindiName')) {
        const name = properties.find(p => p.name.getText(source).replaceAll('"', '') === 'name');
        if (name && ts.isStringLiteral(name.initializer)) phrases.add(name.initializer.text);
      }
    }
    ts.forEachChild(node, visit);
  }
  visit(source);
}
fs.readdirSync(directory).filter(f => f.endsWith('.tsx')).forEach(f => read(path.join(directory, f)));
read('src/lib/mandi-catalog.ts');
fs.writeFileSync(path.join(directory, 'mandi-phrases.json'), JSON.stringify([...phrases].sort(), null, 2) + '\n');
console.log(`${phrases.size} Mandi phrases collected`);
