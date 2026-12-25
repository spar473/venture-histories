import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  base: "./", // works at any address, including a folder on GitHub Pages
  plugins: [react()],
  build: { chunkSizeWarningLimit: 700 },
  test: { environment: "jsdom", setupFiles: "./src/test/setup.ts" },
});
