import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "path";
export default defineConfig({
    plugins: [react()],
    resolve: {
        alias: { "@": path.resolve(__dirname, "./src") },
    },
    server: {
        host: true,
        port: 5173,
        // En dev, proxifie les appels /api vers le backend Django.
        proxy: {
            "/api": { target: "http://backend:8000", changeOrigin: true },
        },
    },
    test: {
        environment: "jsdom",
        globals: true,
        setupFiles: "./src/test/setup.ts",
        css: false,
    },
});
