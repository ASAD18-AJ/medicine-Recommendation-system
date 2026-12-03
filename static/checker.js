const form = document.querySelector('[data-checker]');
const search = form.querySelector('[data-search]');
const options = Array.from(form.querySelectorAll('[data-option]'), (element) => ({
  element,
  input: element.querySelector('input'),
  label: element.querySelector('span').textContent,
}));
const count = form.querySelector('[data-count]');
const chips = form.querySelector('[data-chips]');
const clear = form.querySelector('[data-clear]');
const staleResult = document.querySelector('[data-stale-result]');
const normalize = (text) => text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
const initialSelection = options.map((option) => option.input.checked);

function filterOptions() {
  const query = normalize(search.value);
  let visible = 0;
  for (const { element, input, label } of options) {
    element.hidden = !normalize(label).includes(query) && !normalize(input.value).includes(query);
    if (!element.hidden) visible += 1;
  }
  form.querySelector('[data-no-results]').hidden = visible > 0;
}

function updateSelection() {
  const checked = options.filter((option) => option.input.checked);
  count.textContent = `${checked.length} selected`;
  clear.hidden = checked.length === 0;
  if (staleResult) {
    staleResult.hidden = options.every((option, index) => option.input.checked === initialSelection[index]);
  }

  chips.replaceChildren(...checked.map(({ input, label }, index) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'chip';
    button.textContent = `${label} ×`;
    button.setAttribute('aria-label', `Remove ${label}`);
    button.addEventListener('click', () => {
      input.checked = false;
      updateSelection();
      (chips.children[index] || chips.lastElementChild || search).focus();
    });
    return button;
  }));
}

form.querySelector('[data-enhanced]').hidden = false;
form.querySelector('[data-selection]').hidden = false;
search.addEventListener('input', filterOptions);
form.querySelector('#symptom-options').addEventListener('change', updateSelection);
clear.addEventListener('click', () => {
  for (const { input } of options) input.checked = false;
  search.value = '';
  filterOptions();
  updateSelection();
  search.focus();
});
window.addEventListener('pageshow', (event) => {
  filterOptions();
  updateSelection();
  if (!event.persisted) document.querySelector('[data-initial-focus]')?.focus();
});
filterOptions();
updateSelection();

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SpeechRecognition) {
  const disclosure = form.querySelector('[data-voice]');
  const speak = form.querySelector('[data-speak]');
  const status = form.querySelector('[data-voice-status]');
  disclosure.hidden = false;

  speak.addEventListener('click', () => {
    status.hidden = false;
    speak.disabled = true;
    status.textContent = 'Listening…';
    try {
      const recognition = new SpeechRecognition();
      recognition.lang = 'en-US';
      recognition.onresult = (event) => {
        const transcript = event.results[event.resultIndex][0].transcript;
        const phrases = transcript.split(/[,;]|\b(?:and|plus)\b/i).map(normalize).filter(Boolean);
        const matches = options.filter(({ label, input }) => phrases.includes(normalize(label)) || phrases.includes(normalize(input.value)));
        for (const { input } of matches) input.checked = true;
        search.value = '';
        filterOptions();
        updateSelection();
        status.textContent = matches.length
          ? `Matched ${matches.length} symptom${matches.length === 1 ? '' : 's'}. Review your selection before running the model.`
          : 'No exact symptom names matched. Check the list and try again.';
        search.focus();
        disclosure.open = false;
      };
      recognition.onerror = () => {
        status.textContent = 'Voice input was unavailable. Use the symptom search to continue.';
      };
      recognition.onend = () => {
        speak.disabled = false;
        if (status.textContent === 'Listening…') status.textContent = 'No speech was recognized. Try again or search the list.';
      };
      recognition.start();
    } catch {
      status.textContent = 'Voice input could not start. Use the symptom search to continue.';
      speak.disabled = false;
    }
  });
}
