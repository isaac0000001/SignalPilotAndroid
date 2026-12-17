
import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        remit: {
          navy: "#102B46",
          blue: "#246BFD",
          green: "#12A879",
          background: "#F5F7FB"
        }
      }
    }
  },
  plugins: []
};

export default config;
