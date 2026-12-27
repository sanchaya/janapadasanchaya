/**
 * Janapada Sanchaya: Kannada folk songs. The songs have no known authors, so the app's author is the kind of song
 * (ಬೀಸುವ ಪದ, ಸೋಬಾನೆ …). Every song carries the book it was taken from, the page and the scan.
 * The Kannada wording has not yet been read through by a person.
 */
import { html } from '../src/html.js';
import kinds from '../data-sources/kinds.json' with { type: 'json' };

export default {
  name: ['ಜನಪದ ಸಂಚಯ', 'Janapada Sanchaya'],
  mark: 'ಜ',
  // Sanchaya's brand purple, and a light tint of it for the dark theme.
  accent: ['#5A3795', '#c9b2f0'],
  /** public/icons/janapada-logo.png is the Sanchaya emblem, as sanchaya.org's sister sites use it. */
  logo: [192, 192],
  /** The word for one text in a source line: "ಹಾಡು ೯, ಪುಟ ೧೦". */
  textWord: 'ಹಾಡು',
  examples: ['ತವರಿಗೆ', 'ಕಂದ', 'ಮಲ್ಲಿಗೆ'],
  hint: 'ತವರು, ಮಲ್ಲಿಗೆ, mallige',
  seo: {
    title: ['ಜನಪದ ಸಂಚಯ | ಕನ್ನಡ ಜನಪದ ಹಾಡುಗಳು', 'Janapada Sanchaya | Kannada folk songs'],
    otherNames: ['Janapada Sanchaya', 'ಕನ್ನಡ ಜಾನಪದ ಗೀತೆಗಳು'],
    description: ['ಕನ್ನಡ ಜನಪದ ಹಾಡುಗಳನ್ನು ಅವುಗಳ ಆಕರಗಳೊಂದಿಗೆ ಓದಿ, ಹುಡುಕಿ, ಅಧ್ಯಯನ ಮಾಡಿ.', 'Read, search and study Kannada folk songs, each with its source.'],
    keywords: ['ಜನಪದ ಹಾಡುಗಳು', 'ಜಾನಪದ ಗೀತೆಗಳು', 'ತ್ರಿಪದಿ', 'ಬೀಸುವ ಪದ', 'Kannada folk songs'],
    intro: (c) => html`<h2>${c.t('ಜನಪದ ಸಂಚಯ ಎಂದರೇನು?', 'What is Janapada Sanchaya?')}</h2>
      <p>${c.t('ಜನರ ಬಾಯಿಂದ ಬಾಯಿಗೆ ಬಂದ ಕನ್ನಡ ಹಾಡುಗಳನ್ನು ಒಂದೆಡೆ ಕೂಡಿಸುವ ಯೋಜನೆ.', 'A project to bring together the Kannada songs handed down by word of mouth.')}</p>`,
  },
  // Addresses that fit folk songs.
  paths: { '/vachanas': '/songs', '/vachanakaaras': '/kinds' },
  /** The groups of kinds, in order: a kind's group is in time_period, its English name in ankitha_naama. */
  kindGroups: kinds.groups.map((g) => g.name),
  // Longest first.
  words: [
    ['ಅಂಕಿತನಾಮ', 'ಇಂಗ್ಲಿಷ್ ಹೆಸರು'], ['ವಚನ ಸಾಹಿತ್ಯ', 'ಜನಪದ ಸಾಹಿತ್ಯ'], ['ವಚನ ಸಂಚಯ', 'ಜನಪದ ಸಂಚಯ'], ['ವಚನಕಾರರು', 'ಹಾಡಿನ ಬಗೆಗಳು'], ['ವಚನಕಾರರ', 'ಹಾಡಿನ ಬಗೆಗಳ'], ['ವಚನಕಾರ', 'ಹಾಡಿನ ಬಗೆ'],
    ['ವಚನವನ್ನು', 'ಹಾಡನ್ನು'], ['ವಚನವೊಂದ', 'ಹಾಡೊಂದ'], ['ವಚನಕ್ಕೆ', 'ಹಾಡಿಗೆ'],['ವಚನಗಳ', 'ಹಾಡುಗಳ'], ['ವಚನವಿ', 'ಹಾಡಿ'], ['ವಚನದ', 'ಹಾಡಿನ'], ['ವಚನ', 'ಹಾಡು'],
    ['who signed as', 'known in English as'], ['signed as', 'in English'], ['Signature name', 'English name'], ['signature name', 'English name'],
    ['Vachana Sanchaya', 'Janapada Sanchaya'], ['vachana literature', 'folk literature'], ['Vachanakaras', 'Kinds of song'], ['vachanakaras', 'kinds of song'], ['Vachanakara', 'Kind of song'], ['vachanakara', 'kind of song'],
    ['Vachanas', 'Songs'], ['vachanas', 'songs'], ['Vachana', 'Song'], ['vachana', 'song'],
  ],
  licence: (c) => html`${c.t('ಜನಪದ ಹಾಡುಗಳು ಜನರ ಸಾಮೂಹಿಕ ಸೊತ್ತು. ಪ್ರತಿ ಹಾಡಿನೊಂದಿಗೆ ಅದನ್ನು ಸಂಗ್ರಹಿಸಿದ ಆಕರವನ್ನು ಕೊಡಲಾಗಿದೆ.', 'Folk songs belong to the people. Each one names the source it was taken from.')}`,
  about: (c) => html`<h1>${c.t('ಜನಪದ ಸಂಚಯದ ಬಗ್ಗೆ', 'About Janapada Sanchaya')}</h1>
    <p>${c.t('ಕನ್ನಡ ಜನಪದ ಹಾಡುಗಳನ್ನು ಅವುಗಳ ಆಕರಗಳೊಂದಿಗೆ ಒಂದೆಡೆ ಕೂಡಿಸುವ ಮುಕ್ತ ಯೋಜನೆ.', 'An open project that brings Kannada folk songs together in one place, each with its source.')}</p>`,
};
