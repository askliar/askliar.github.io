const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches

async function draftBio() {
  const bio = document.querySelector('.verified')
  const words = bio.textContent.split(' ')
  const drafts = [
    ['easier to train,', 'long lunches', 'GPU whisperer', 'coffee brewing.'],
    ['better at math,', 'tiny datasets', 'token accountant', 'speed reading.'],
    ['more expressive and creative,', 'crossword puzzles', 'large language human', 'word games.'],
    ['fluent in more languages,', 'perfect punctuation', 'professional overfitter', 'serial commas.']
  ]
  let choice = Math.floor(Math.random() * drafts.length)
  try {
    if (String(choice) === sessionStorage.bioDraft) choice = (choice + 1) % drafts.length
    sessionStorage.bioDraft = choice
  } catch {} // Storage can be unavailable for local files.
  const [goal, method, job, ending] = drafts[choice]
  const line = document.createElement('span')
  line.className = 'draft'
  line.setAttribute('aria-hidden', 'true')
  bio.before(line)
  const wait = ms => new Promise(resolve => setTimeout(resolve, ms * 1.5))
  let cursor = 0
  async function propose(text, end) {
    const proposal = text.split(' ')
    const pending = document.createElement('span')
    pending.className = 'pending'
    line.append(pending)
    for (let i = 0; i < proposal.length; i += 2) {
      pending.append((line.textContent ? ' ' : '') + proposal.slice(i, i + 2).join(' '))
      await wait(45)
    }
    await wait(70)
    let accepted = 0
    while (accepted < proposal.length && proposal[accepted] === words[cursor]) {
      accepted++
      cursor++
    }
    line.textContent = words.slice(0, cursor).join(' ')
    if (accepted === proposal.length) return
    const rejected = document.createElement('del')
    rejected.textContent = proposal.slice(accepted).join(' ')
    line.append(' ', rejected)
    await wait(230)
    const fix = document.createElement('span')
    fix.className = 'correction'
    fix.textContent = words.slice(cursor, end).join(' ')
    rejected.replaceWith(fix)
    cursor = end
    await wait(100)
    fix.className = ''
  }
  await propose('I’m a ' + job, words.indexOf('at'))
  await propose('at NVIDIA. I work on making language models ' + goal, words.indexOf('with'))
  await propose('with a particular interest in ' + method, words.lastIndexOf('and'))
  await propose('and ' + ending, words.length)
  line.remove()
}

if (!reduceMotion) {
  draftBio()
}


;(() => {
const ICONS = {{ icons|safe }}
const PORTRAIT = "{{ asset('one-bit.png') }}"
const SMALL = "{{ asset('small.webp') }}"
  const root = document.documentElement
  const $ = selector => document.querySelector(selector)
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches
  const papers = [...document.querySelectorAll('.paper')]
  const mark = $('.brand svg').outerHTML
  const black = mark.replace('#223cad', '#000')
  const expand = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6" aria-hidden="true">
    <g transform="rotate(0 12 12)"><path d="M9 9L2 2m0 6V2h6"/></g><g transform="rotate(90 12 12)"><path d="M9 9L2 2m0 6V2h6"/></g><g transform="rotate(180 12 12)"><path d="M9 9L2 2m0 6V2h6"/></g><g transform="rotate(270 12 12)"><path d="M9 9L2 2m0 6V2h6"/></g></svg>`
  let step = 1, place = 0, trigger, motion

  // Links and past jobs come from the page, so they cannot go out of date.
  const profiles = $('.links').outerHTML
  const mail = $('.contact a').cloneNode(true)
  mail.querySelector('span').remove()
  const past = [...document.querySelectorAll('#work article:not(.degree) h3')].slice(1).map(h => {
    const copy = h.cloneNode(true)
    copy.querySelector('span')?.remove()
    return copy.textContent.trim()
  })
  const list = (withText) => '<ul class="icons">' + papers.map((paper, i) => {
    const [title, summary, path] = ICONS[i]
    return `<li><a href="${paper.querySelector('h3 a').href}"><svg viewBox="0 0 76 48" aria-hidden="true"><path d="${path}"/></svg><span>${title}</span></a>${withText ? `<span>${summary}</span>` : ''}</li>`
  }).join('') + '</ul>'

  $('footer').insertAdjacentHTML('afterend', `
    <header id="bar"><span class="brand"></span><div><span id="size" role="status" title="Estimated size of visible HTML and images. The download size stays the same."></span>
      <button type="button" class="press restore" id="undo">${expand}Restore</button><button type="button" class="press" id="more">${$('[data-compress] svg').outerHTML}Even more efficient</button></div></header>
    <div class="step" id="s2"><div class="bio"><figure><img src="${SMALL}" alt="Portrait of Andrii Skliar"></figure>
      <div>${$('main h1').outerHTML}<p>I’m a {{ current.role|inline }} at {{ current.company|inline }}. {{ current.short_description|inline }}</p>
      <p class="past">Before: ${past.join(', ')}</p>${profiles}</div></div>${list(true)}</div>
    <div class="step" id="s3"><h1>Andrii Skliar</h1>
      <div class="date"><span>{{ current.role|inline }}, {{ current.company|inline }}</span><span>All the weights that fit in memory</span><span>1-bit edition</span></div>
      ${profiles}<div class="front"><figure><img src="${PORTRAIT}" alt="One-bit portrait of Andrii Skliar"><figcaption>The author, at one bit per pixel</figcaption></figure>${list(false)}</div>
</div>
    <div class="step" id="s4"><p><span>Andrii Skliar.</span> <span>Efficient AI.</span> ${mail.outerHTML}</p></div>
    <div class="step" id="s5"><button type="button" aria-label="Restore the full page"><span class="big">${black}</span><span id="last"></span><br><span class="restore">${expand}<u>Restore</u></span></button></div>`)

  // Count only what this step shows: its HTML and images, without fonts, styles, or scripts.
  function bytes() {
    let images = 0
    const strip = el => {
      const copy = el.cloneNode(false)
      if (el.nodeType === 1) {
        if (getComputedStyle(el).display === 'none') return ''
        const data = copy.getAttribute('src')?.match(/^data:[^,]*,(.*)$/)
        if (data) {
          images += data[1].length * 3 / 4
          copy.removeAttribute('src')
        }
        copy.append(...[...el.childNodes].map(strip))
      }
      return copy
    }
    const shown = step === 5 ? [$('#s5 svg')]
      : step > 1 ? [$('#bar .brand'), $('#s' + step)]
      : document.querySelectorAll('body > :is(header:not(#bar), main, footer)')
    const html = [...shown].map(el => strip(el).outerHTML ?? '').join('')
    return new Blob([html]).size + images
  }

  function show(next) {
    step = next
    root.dataset.step = step
    $('#bar .brand').innerHTML = step === 2 ? mark : black
    scrollTo(0, step === 1 ? place : 0)
    motion?.cancel()
    if (!still) {
      const content = $(['', 'main', '#s2 .icons', '#s3', '#s4 p', '#s5 button'][step])
      motion = content.animate([
        {opacity: .65, transform: step === 1 ? 'translateY(4px)' : 'scale(1.025)'},
        {opacity: 1, transform: 'none'}
      ], {duration: 125, easing: 'ease-out'})
    }
    if (step === 1) return
    const now = bytes(), ratio = full / now
    const size = now < 1000 ? Math.round(now) + ' bytes' : (now / 1000).toFixed(1) + ' KB'
    const smaller = `${ratio < 10 ? ratio.toFixed(1) : Math.round(ratio)}× smaller`
    if (step === 5) $('#last').textContent = `SVG ≈ ${size}, ${smaller}`
    else $('#size').innerHTML = `Content ≈ <b>${size}</b><span class="ratio">, ${smaller}</span>`
  }

  function compress(event) {
    if (step === 1) {
      place = scrollY
      trigger = event.currentTarget
    }
    show(step + 1)
    $(step === 5 ? '#s5 button' : '#more').focus({preventScroll: true})
  }

  function restore() {
    if (step === 1) return
    show(1)
    trigger.focus({preventScroll: true})
  }

  const full = bytes()
  document.querySelectorAll('[data-compress], #more').forEach(b => { b.onclick = compress })
  $('#undo').onclick = restore
  $('#s5 button').onclick = restore
  addEventListener('keydown', e => { if (e.key === 'Escape') restore() })
})()

;(() => {
  const button = document.querySelector('#to-top')
  const observer = new IntersectionObserver(([entry]) => {
    button.hidden = entry.boundingClientRect.bottom >= 0
  })
  function watchTop() {
    button.hidden = true
    observer.disconnect()
    const step = document.documentElement.dataset.step
    if (step === '1') observer.observe(document.querySelector('main .bio'))
    if (step === '2' || step === '3') observer.observe(document.querySelector('#bar'))
  }
  watchTop()
  new MutationObserver(watchTop).observe(document.documentElement, {attributeFilter:['data-step']})
  button.onclick = () => {
    const target = document.documentElement.dataset.step === '1' ? '.brand' : '#more'
    document.querySelector(target).focus({preventScroll:true})
    scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'})
  }
})()
