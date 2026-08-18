import readlinePromises from "node:readline/promises";
import { emitKeypressEvents } from "node:readline";
import { stdin as input, stdout as output } from "node:process";

function color(code, value) {
  if (!output.isTTY) return String(value);
  return `\x1b[${code}m${value}\x1b[0m`;
}
export const ui = {
  bold: (x) => color("1", x),
  cyan: (x) => color("36", x),
  green: (x) => color("32", x),
  yellow: (x) => color("33", x),
  red: (x) => color("31", x),
  dim: (x) => color("2", x)
};

export async function askText(message, defaultValue = "") {
  if (!input.isTTY) return defaultValue;
  const rl = readlinePromises.createInterface({ input, output });
  try {
    const suffix = defaultValue ? ` [${defaultValue}]` : "";
    const answer = (await rl.question(`${message}${suffix}: `)).trim();
    return answer || defaultValue;
  } finally {
    rl.close();
  }
}

export async function askConfirm(message, defaultYes = true) {
  if (!input.isTTY) return defaultYes;
  const rl = readlinePromises.createInterface({ input, output });
  try {
    const hint = defaultYes ? "[Y/n]" : "[y/N]";
    const answer = (await rl.question(`${message} ${hint}: `)).trim().toLowerCase();
    if (!answer) return defaultYes;
    return ["y", "yes", "д", "да"].includes(answer);
  } finally {
    rl.close();
  }
}

export async function choose(message, items, defaultIndex = 0, invalidMessage = null, io = null) {
  const { input: i, output: o } = io || { input, output };
  const clamp = (n) => Math.min(Math.max(n, 0), items.length - 1);
  const fallback = items[clamp(defaultIndex)].value;
  if (!i.isTTY) return fallback;

  let index = clamp(defaultIndex);
  let buf = "";
  let rendered = false;
  let resolvePromise;
  const blockLines = 1 + items.length;
  const write = (s) => o.write(s);

  const draw = () => {
    if (rendered) write(`\x1b[${blockLines}A`);
    write(`\x1b[2K${ui.bold(message)}\n`);
    items.forEach((item, n) => {
      const marker = n === index ? ui.cyan("›") : " ";
      const label = n === index ? ui.cyan(item.label) : item.label;
      write(`\x1b[2K${marker} ${n + 1}. ${label}\n`);
    });
    write(`\x1b[2K\x1b[90m↑/↓ — выбор · Enter — подтвердить${buf ? " · " + ui.cyan(buf) : ""}\x1b[0m`);
    rendered = true;
  };

  const finish = (value) => {
    i.removeListener("keypress", onKey);
    if (i.setRawMode) {
      try { i.setRawMode(false); } catch { /* not a TTY in tests */ }
    }
    write("\n");
    resolvePromise(value);
    return value;
  };

  const onKey = (str, key) => {
    if (!key) return;
    if (key.ctrl && key.name === "c") {
      finish();
      process.exit(130);
    }
    if (key.name === "up") {
      index = clamp(index - 1);
      buf = "";
      draw();
    } else if (key.name === "down") {
      index = clamp(index + 1);
      buf = "";
      draw();
    } else if (key.name === "return" || key.name === "enter") {
      if (buf) {
        const n = Number(buf);
        if (Number.isInteger(n) && n >= 1 && n <= items.length) index = n - 1;
      }
      finish(items[index].value);
    } else if (key.sequence && /^[0-9]$/.test(key.sequence)) {
      buf = (buf + key.sequence).slice(0, 2);
      draw();
    }
  };

  return new Promise((resolve) => {
    resolvePromise = resolve;
    if (i === input) emitKeypressEvents(i);
    if (i.setRawMode) i.setRawMode(true);
    if (i.resume) i.resume();
    i.on("keypress", onKey);
    draw();
  });
}