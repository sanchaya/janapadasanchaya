/**
 * Janapada Sanchaya: Kannada folk songs. The songs have no known authors, so the app's author is the kind of song
 * (ಬೀಸುವ ಪದ, ಸೋಬಾನೆ …). Every song carries the book it was taken from, the page and the scan.
 * The Kannada wording has not yet been read through by a person.
 */
import { html } from '../src/html.js';
import kinds from '../data-sources/kinds.json' with { type: 'json' };

export default {
  name: ['ಜನಪದ ಸಂಚಯ', 'Janapada Sanchaya'],
  /** People write the word both ways, so the bar and the browser tab carry both. The name above stays for citations. */
  heading: ['ಜನಪದ | ಜಾನಪದ ಸಂಚಯ', 'Janapada | Jaanapada Sanchaya'],
  /** In the bar and the home heading the first word of the name takes turns between the two spellings. */
  flip: [['ಜನಪದ', 'ಜಾನಪದ'], ['Janapada', 'Jaanapada']],
  /** The line under the home heading. */
  tagline: ['ಜನರ ಬಾಯಿಂದ ಬಾಯಿಗೆ ಬಂದ ಕನ್ನಡ ಹಾಡುಗಳನ್ನು ಅವುಗಳ ಆಕರಗಳೊಂದಿಗೆ ಒಂದೆಡೆ ಕೂಡಿಸುವ ಮುಕ್ತ ಯೋಜನೆ.', 'An open project that brings together the Kannada songs handed down by word of mouth, each with its source.'],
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
    title: ['ಜನಪದ | ಜಾನಪದ ಸಂಚಯ | ಕನ್ನಡ ಜನಪದ ಹಾಡುಗಳು', 'Janapada | Jaanapada Sanchaya | Kannada folk songs'],
    otherNames: ['Janapada Sanchaya', 'ಜಾನಪದ ಸಂಚಯ', 'Jaanapada Sanchaya', 'ಕನ್ನಡ ಜಾನಪದ ಗೀತೆಗಳು'],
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
  pages: [{
    path: '/janapada-jaanapada', slug: 'janapada-jaanapada', title: ['ಜನಪದ ಮತ್ತು ಜಾನಪದ', 'Janapada and Jaanapada'],
    body: (c) => html`<div class="prose"><h1>${c.t('ಜನಪದ ಮತ್ತು ಜಾನಪದ: ವ್ಯತ್ಯಾಸವೇನು?', 'Janapada and jaanapada: what is the difference?')}</h1>
      <p class="opening">${c.t('ಕನ್ನಡದಲ್ಲಿ ಎರಡೂ ಪದಗಳು ಬಳಕೆಯಲ್ಲಿವೆ, ಮತ್ತು ಅನೇಕರು ಒಂದರ ಬದಲು ಇನ್ನೊಂದನ್ನು ಬಳಸುತ್ತಾರೆ. ಹಾಗಾಗಿ ಈ ತಾಣದ ಹೆಸರಿನಲ್ಲಿ ಎರಡನ್ನೂ ಕೊಟ್ಟಿದ್ದೇವೆ.', 'Kannada uses both words, and many people use one in place of the other. That is why this site carries both in its name.')}</p>
      <h2>${c.t('ಪದಗಳ ಮೂಲ', 'Where the words come from')}</h2>
      <p>${c.t('ಜನಪದ ಸಂಸ್ಕೃತದ ಪದ: ‘ಜನ’ ಎಂದರೆ ಜನರು, ‘ಪದ’ ಎಂದರೆ ನೆಲೆ. ಇದರ ಮೂಲ ಅರ್ಥ ಜನರು ನೆಲೆಸಿದ ನಾಡು, ಹಳ್ಳಿಗಾಡು, ಮತ್ತು ಅಲ್ಲಿನ ಜನಸಮುದಾಯ.', 'Janapada is a Sanskrit word: jana means people, and pada means a place to settle. Its first meaning is the land where people live, the countryside, and the people who live there.')}</p>
      <p>${c.t('ಜಾನಪದ ಅದರಿಂದ ಹುಟ್ಟಿದ ರೂಪ. ಮೊದಲ ಸ್ವರ ದೀರ್ಘವಾಗುತ್ತದೆ (ಜ → ಜಾ), ಅರ್ಥ ‘ಜನಪದಕ್ಕೆ ಸೇರಿದ್ದು’. ಶಿವ → ಶೈವ, ವಿಷ್ಣು → ವೈಷ್ಣವ ಆದ ಹಾಗೆಯೇ ಇದು.', 'Jaanapada is formed from it. The first vowel is lengthened (ja → jaa), and the meaning becomes “belonging to the janapada”, in the same way that shiva gives shaiva and vishnu gives vaishnava.')}</p>
      <h2>${c.t('ಇಂದಿನ ಬಳಕೆ', 'How the words are used today')}</h2>
      <p>${c.t('ವ್ಯಾಕರಣದ ಪ್ರಕಾರ ನೋಡಿದರೆ, ಜನಪದ ಜನರನ್ನು ಸೂಚಿಸುತ್ತದೆ, ಜಾನಪದ ಅವರಿಗೆ ಸೇರಿದ್ದನ್ನು. ಆದರೆ ‘ಜನಪದ ಹಾಡು’, ‘ಜನಪದ ಸಾಹಿತ್ಯ’ ಎಂಬ ಬಳಕೆಯೂ ಹಳೆಯದು ಮತ್ತು ಸಾಮಾನ್ಯ. ಅಲ್ಲಿ ಜನಪದ ಎಂದರೆ ‘ಜನರ’ ಎಂಬ ಅರ್ಥ.', 'By the grammar, janapada names the people and jaanapada what belongs to them. But janapada haadu (folk song) and janapada saahitya (folk literature) are old and common usage too, with janapada meaning “of the people”.')}</p>
      <p>${c.t('ಇಂಗ್ಲಿಷಿನ Folklore ಎಂಬ ಅಧ್ಯಯನ ಕ್ಷೇತ್ರಕ್ಕೆ ಕನ್ನಡದಲ್ಲಿ ಹೆಚ್ಚಾಗಿ ಜಾನಪದ ಎನ್ನುತ್ತಾರೆ. ಕರ್ನಾಟಕ ಜಾನಪದ ವಿಶ್ವವಿದ್ಯಾಲಯದಂತಹ ಸಂಸ್ಥೆಗಳ ಹೆಸರುಗಳಲ್ಲೂ ಇದೇ ರೂಪ ಕಾಣುತ್ತದೆ.', 'For folklore as a field of study, Kannada mostly says jaanapada. The same form is in the names of institutions such as the Karnataka Folklore University (Karnataka Jaanapada Vishwavidyalaya).')}</p>
      <p>${c.t('ಯಾವುದು ಸರಿ ಎಂಬ ಬಗ್ಗೆ ವಿದ್ವಾಂಸರಲ್ಲಿ ಒಮ್ಮತವಿಲ್ಲ. ಕೆಲವರು ಜನರಿಗೂ ಅವರ ಸೃಷ್ಟಿಗೂ ಜನಪದ, ಅಧ್ಯಯನ ಕ್ಷೇತ್ರಕ್ಕೆ ಜಾನಪದ ಎಂದು ಬೇರ್ಪಡಿಸುತ್ತಾರೆ. ಇನ್ನು ಕೆಲವರು ಎರಡನ್ನೂ ಒಂದೇ ಅರ್ಥದಲ್ಲಿ ಬಳಸುತ್ತಾರೆ. ದಿನನಿತ್ಯದ ಬಳಕೆಯಲ್ಲಿ ಎರಡೂ ತಪ್ಪಲ್ಲ.', 'Scholars do not agree on which is right. Some keep janapada for the people and what they make, and jaanapada for the field of study. Others use the two words with the same meaning. In everyday use, neither is wrong.')}</p>
      <h2>${c.t('ಈ ತಾಣದ ಹೆಸರು', 'The name of this site')}</h2>
      <p>${c.t('ಜನರ ಬಾಯಿಂದ ಬಾಯಿಗೆ ಬಂದ ಹಾಡುಗಳ ಸಂಗ್ರಹ ಎಂಬ ಅರ್ಥದಲ್ಲಿ ಈ ತಾಣ ಜನಪದ ಸಂಚಯ. ಜಾನಪದ ಸಂಚಯ ಎಂದು ಹುಡುಕುವವರೂ ಇಲ್ಲಿಗೆ ಬರಲಿ ಎಂದು ಎರಡೂ ಹೆಸರುಗಳನ್ನು ಬಳಸಿದ್ದೇವೆ.', 'This site is Janapada Sanchaya, a collection of the songs handed down by word of mouth. It carries both names so that people who search for Jaanapada Sanchaya find it too.')}</p></div>`,
  }],
  licence: (c) => html`${c.t('ಜನಪದ ಹಾಡುಗಳು ಜನರ ಸಾಮೂಹಿಕ ಸೊತ್ತು. ಪ್ರತಿ ಹಾಡಿನೊಂದಿಗೆ ಅದನ್ನು ಸಂಗ್ರಹಿಸಿದ ಆಕರವನ್ನು ಕೊಡಲಾಗಿದೆ.', 'Folk songs belong to the people. Each one names the source it was taken from.')}`,
  about: (c) => html`<h1>${c.t('ಜನಪದ ಸಂಚಯದ ಬಗ್ಗೆ', 'About Janapada Sanchaya')}</h1>
    <p>${c.t('ಕನ್ನಡ ಜನಪದ ಹಾಡುಗಳನ್ನು ಅವುಗಳ ಆಕರಗಳೊಂದಿಗೆ ಒಂದೆಡೆ ಕೂಡಿಸುವ ಮುಕ್ತ ಯೋಜನೆ.', 'An open project that brings Kannada folk songs together in one place, each with its source.')}</p>`,
};
