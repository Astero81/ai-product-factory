import readline from "node:readline/promises";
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
  const rl = readline.createInterface({ input, output });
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
  const rl = readline.createInterface({ input, output });
  try {
    const hint = defaultYes ? "[Y/n]" : "[y/N]";
    const answer = (await rl.question(`${message} ${hint}: `)).trim().toLowerCase();
    if (!answer) return defaultYes;
    return ["y", "yes", "д", "да"].includes(answer);
  } finally {
    rl.close();
  }
}

export async function choose(message, items, defaultIndex = 0, invalidMessage = null) {
  console.log(`\n${ui.bold(message)}`);
  items.forEach((item, i) => {
    const marker = i === defaultIndex ? ui.cyan("›") : " ";
    console.log(`${marker} ${i + 1}. ${item.label}`);
  });
  while (true) {
    const raw = await askText(">", String(defaultIndex + 1));
    const n = Number(raw);
    if (Number.isInteger(n) && n >= 1 && n <= items.length) return items[n - 1].value;
    console.log(ui.red(invalidMessage || `1-${items.length}`));
  }
}
