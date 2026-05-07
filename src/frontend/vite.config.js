import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // 0.0.0.0 : écoute IPv4 (127.0.0.1 fonctionne). `host: true` peut n’écouter que [::1] sous Windows.
    host: "0.0.0.0",
    port: 5173,
    strictPort: false,
  },
});