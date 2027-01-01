// For React Native (New Architecture), and only in a TEST COPY of the app, never in the real one.
// Each text on the screen reports in the log when a word is cut in two, when its end is missing,
// or when it lies outside its box or the page. Put this in the app's own text component:
//
//   import { checkText } from './textcheck';
//   <Text {...props} onTextLayout={(e) => { props.onTextLayout?.(e); checkText(e, props.children); }} />
//
// Then open each page at each text size, and read the lines that begin with [text].
// "checked N texts" must appear for each page: no line at all means that the check did not run.
// Text that is cut on purpose (numberOfLines) is reported as well; decide for each one.
import { Dimensions, PixelRatio } from 'react-native';
/** Set this when the test copy draws its pages narrower than the real screen. */
const WIDTH: number | undefined = undefined;
const seen = new Set<string>();
function say(kind: string, text: string) {
  const key = `${kind}${text}${PixelRatio.getFontScale()}`;
  if (seen.has(key)) return;
  seen.add(key);
  console.log(`[text] ${kind}: ${text}`);
}
const flat = (c: unknown): string =>
  Array.isArray(c) ? c.map(flat).join('') : typeof c === 'string' || typeof c === 'number' ? String(c) : c == null || typeof c === 'boolean' ? '' : '\u0000';
let count = 0;
let timer: ReturnType<typeof setTimeout> | undefined;
export function checkText(event: any, children: unknown) {
  count += 1;
  clearTimeout(timer);
  timer = setTimeout(() => { console.log(`[text] checked ${count} texts at ${PixelRatio.getFontScale().toFixed(2)}`); count = 0; }, 700);
  const lines: string[] = event.nativeEvent.lines.map((l: { text: string }) => l.text);
  const whole = flat(children).replace(/\u0000/g, '[..]');
  const about = `"${whole.slice(0, 70)}"`;
  for (let i = 0; i + 1 < lines.length; i += 1) {
    const [a, b] = [lines[i], lines[i + 1]];
    if (/[^\s\u200b\-\u2010-\u2015/\u00b7\u2026]$/u.test(a) && /^\S/u.test(b)) say('BROKEN WORD', `${a.split(/\s/).pop()}|${b.split(/\s/)[0]} in ${about}`);
  }
  if (!whole.includes('[..]') && lines.join('').replace(/\s/g, '').length < whole.replace(/\s/g, '').length) say('CUT SHORT', `${JSON.stringify(lines.at(-1))} of ${about}`);
  const node = event.currentTarget;
  setTimeout(() => {
    try {
      const t = node.getBoundingClientRect();
      if (!t.width) return;
      const r1 = (n: number) => Math.round(n * 10) / 10;
      const width = WIDTH ?? Dimensions.get('window').width;
      if (t.left < -0.5 || t.right > width + 0.5) say('OFF THE PAGE', `${r1(t.left)}..${r1(t.right)} of ${r1(width)}: ${about}`);
      let p = node.parentElement;
      for (let depth = 0; p && depth < 14; depth += 1, p = p.parentElement) {
        if (/Scroll/i.test(String(p.tagName))) break;
        const r = p.getBoundingClientRect();
        const out = [r.left - t.left, t.right - r.right, r.top - t.top, t.bottom - r.bottom].map(r1);
        if (Math.max(...out) > 1) { say('OUTSIDE ITS BOX', `left ${out[0]} right ${out[1]} top ${out[2]} bottom ${out[3]} (${depth + 1} up, ${p.tagName}): ${about}`); break; }
      }
    } catch (error) { say('CHECK FAILED', String(error)); }
  }, 450);
}
