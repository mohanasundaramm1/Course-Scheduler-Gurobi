/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                csueb: {
                    red: '#C8102E', // Official CSUEB Red
                    black: '#000000',
                    dark: '#1A1A1A',
                    light: '#F5F5F5',
                }
            },
            fontFamily: {
                sans: ['"Inter"', 'sans-serif'],
            }
        },
    },
    plugins: [],
}
