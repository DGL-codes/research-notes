const menu = document.querySelector('#menu-toggle');
const search = document.querySelector('#search');
const results = document.querySelector('#search-results');
const list = document.querySelector('#search-list');
const status = document.querySelector('#search-status');
const content = document.querySelector('#page-content');
const root = document.body.dataset.root;
const documents = fetch(`${root}search-index.json`).then(response => response.json());

function closeMenu() {
  document.body.classList.remove('menu-open');
  menu.setAttribute('aria-expanded', 'false');
}

menu.addEventListener('click', () => {
  const open = document.body.classList.toggle('menu-open');
  menu.setAttribute('aria-expanded', String(open));
});

search.addEventListener('input', async () => {
  const query = search.value.trim().toLocaleLowerCase();
  results.hidden = !query;
  content.hidden = Boolean(query);
  list.replaceChildren();
  if (!query) return;
  const entries = await documents;
  if (query !== search.value.trim().toLocaleLowerCase()) return;
  const matches = entries.filter(doc => `${doc.title} ${doc.text}`.toLocaleLowerCase().includes(query));
  status.textContent = `找到 ${matches.length} 篇文章`;
  for (const doc of matches) {
    const link = document.createElement('a');
    link.href = root + doc.url;
    link.className = 'search-result';
    const title = document.createElement('h2');
    title.textContent = doc.title;
    const excerpt = document.createElement('p');
    const position = Math.max(0, doc.text.toLocaleLowerCase().indexOf(query) - 35);
    excerpt.textContent = `${position ? '…' : ''}${doc.text.slice(position, position + 150)}…`;
    link.append(title, excerpt);
    list.append(link);
  }
});

search.addEventListener('keydown', event => {
  if (event.key === 'Enter') {
    closeMenu();
    document.querySelector('#main').focus();
  }
});

document.addEventListener('keydown', event => {
  if (event.key === '/' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
    event.preventDefault();
    if (matchMedia('(max-width: 720px)').matches) {
      document.body.classList.add('menu-open');
      menu.setAttribute('aria-expanded', 'true');
    }
    search.focus();
  }
  if (event.key === 'Escape') {
    search.value = '';
    search.dispatchEvent(new Event('input'));
    closeMenu();
  }
});

const tocLinks = [...document.querySelectorAll('.page-toc .toc a')];
const observer = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (entry.isIntersecting) {
      for (const link of tocLinks) {
        link.classList.toggle('active', decodeURIComponent(link.hash.slice(1)) === entry.target.id);
      }
    }
  }
}, { rootMargin: '-90px 0px -65% 0px' });
document.querySelectorAll('.prose h2, .prose h3').forEach(heading => observer.observe(heading));
