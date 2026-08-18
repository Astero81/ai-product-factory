#!/usr/bin/env node
import { run } from "../lib/installer.mjs";

try {
  await run(process.argv.slice(2));
} catch (err) {
  if (err?.message === "CANCELLED") {
    process.exitCode = 0;
  } else {
    console.error("\n[APF] " + (err?.stack || err?.message || String(err)));
    process.exitCode = 1;
  }
}
