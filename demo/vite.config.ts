import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// GitHub Pages 저장소 경로
export default defineConfig({
  base: "/spare-parts-abc-eoq/",
  plugins: [react()],
  // 차트 라이브러리 포함 단일 번들 (gzip 약 200KB)
  build: { chunkSizeWarningLimit: 900 },
  test: {
    environment: "node",
  },
});
