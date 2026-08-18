import { test } from "node:test";
import assert from "node:assert/strict";
import { choose } from "../../lib/prompt.mjs";

function fakeIo(tty = true) {
  const chunks = [];
  const input = {
    isTTY: tty,
    listeners: {},
    raw: false,
    resumed: false,
    setRawMode(v) { this.raw = v; },
    resume() { this.resumed = true; },
    on(ev, fn) {
      (this.listeners[ev] ||= []).push(fn);
    },
    removeListener(ev, fn) {
      this.listeners[ev] = (this.listeners[ev] || []).filter((f) => f !== fn);
    },
    removeAllListeners(ev) {
      if (ev) this.listeners[ev] = [];
      else this.listeners = {};
    }
  };
  const output = { isTTY: false, write(s) { chunks.push(s); } };
  return { input, output, chunks };
}

const ITEMS = [
  { label: "gpt-5.6-sol", value: "sol" },
  { label: "gpt-5.6-terra", value: "terra" },
  { label: "gpt-5.6-luna", value: "luna" }
];

async function press(io, key) {
  for (const fn of [...(io.input.listeners.keypress || [])]) {
    fn(undefined, key);
  }
}

test("choose: resumes input and enables raw mode", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 0, null, io);
  assert.equal(io.input.raw, true);
  assert.equal(io.input.resumed, true);
  await press(io, { name: "return" });
  await p;
  assert.equal(io.input.raw, false);
  assert.equal(io.input.listeners.keypress.length, 0);
});

test("choose: arrow down moves the marker", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 0, null, io);
  await press(io, { name: "down" });
  const rendered = io.chunks.join("");
  const last = rendered.slice(rendered.lastIndexOf("\x1b[4A"));
  assert.match(last, /› 2\. gpt-5\.6-terra/);
  assert.match(last, /\n\x1b\[2K  1\. gpt-5\.6-sol\n/);
  await press(io, { name: "return" });
  assert.equal(await p, "terra");
});

test("choose: arrow up moves back and enter confirms first item", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 2, null, io);
  await press(io, { name: "up" });
  await press(io, { name: "up" });
  await press(io, { name: "return" });
  assert.equal(await p, "sol");
});

test("choose: selection clamps at the edges", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 0, null, io);
  await press(io, { name: "up" });
  await press(io, { name: "down" });
  await press(io, { name: "down" });
  await press(io, { name: "down" });
  await press(io, { name: "return" });
  assert.equal(await p, "luna");
});

test("choose: typing a number and Enter jumps to that item", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 0, null, io);
  await press(io, { sequence: "2" });
  await press(io, { name: "return" });
  assert.equal(await p, "terra");
});

test("choose: out-of-range number keeps current selection", async () => {
  const io = fakeIo();
  const p = choose("Pick", ITEMS, 0, null, io);
  await press(io, { sequence: "9" });
  await press(io, { name: "return" });
  assert.equal(await p, "sol");
});

test("choose: non-TTY returns the default value", async () => {
  const io = fakeIo(false);
  const value = await choose("Pick", ITEMS, 2, null, io);
  assert.equal(value, "luna");
  assert.equal(io.input.resumed, false);
});