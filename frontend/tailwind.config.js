/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Manrope", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
      colors: {
        canvas: "#F5F3EE",
        ink: "#14213D",
        primary: "#0F5FD7",
        teal: "#0E8C7F",
        line: "#E4E0D6",
        low: "#2E9E6B",
        moderate: "#E3B023",
        high: "#EE8A1F",
        severe: "#D63B3B",
        blocked: "#4A1230",
      },
    },
  },
  plugins: [],
};
