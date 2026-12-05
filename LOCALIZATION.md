# Interface translations

Eleven language variants are bundled locally: French, English, Spanish, German, Italian, Portuguese, Japanese, Simplified Chinese, Traditional Chinese, Arabic and Hindi. Arabic uses right-to-left layout; Chinese locales select script by region/script. The initial setting follows the preferred system languages, with English as fallback. A manual selection is saved on the device. No network request is used to translate text.

Translations are stored in `src/i18n.js`. Add the same keys and placeholders to every locale; update `languages` when adding a locale. Run `node --test tests/i18n.test.mjs` and `npm run build` before merging. Check all four tools, success dialogs, file picking and long German labels on both platforms. Native file dialogs follow the OS language; unknown backend errors use a generic localized message outside French until stable error codes are introduced.
