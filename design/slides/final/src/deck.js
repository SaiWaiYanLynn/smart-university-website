(() => {
  const stage = document.getElementById('stage')
  const slides = [...document.querySelectorAll('.slide')]
  const bar = document.getElementById('bar')
  const notes = document.getElementById('notes')
  let i = Math.max(0, Math.min(slides.length - 1, (parseInt(location.hash.slice(1)) || 1) - 1))
  const fit = () => { const s = Math.min(innerWidth / 1920, innerHeight / 1080); stage.style.transform = `translate(-50%,-50%) scale(${s})` }
  addEventListener('resize', fit); fit()

  function counters(el) {
    el.querySelectorAll('[data-count]').forEach((n) => {
      const end = parseFloat(n.dataset.count), dec = parseInt(n.dataset.dec || '0'), t0 = performance.now(), dur = 1400
      const tick = (t) => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3); n.textContent = (end * e).toFixed(dec) + (n.dataset.suffix || ''); if (k < 1) requestAnimationFrame(tick) }
      requestAnimationFrame(tick)
    })
  }
  function show(n) {
    i = Math.max(0, Math.min(slides.length - 1, n))
    slides.forEach((s, k) => s.classList.toggle('active', k === i))
    const cur = slides[i]
    // restart the animations of the slide
    cur.querySelectorAll('.a,.pop,.fade,.left,.crossfade>*,.float').forEach((e) => { const d = e.style.animationDelay; e.style.animation = 'none'; void e.offsetWidth; e.style.animation = ''; if (d) e.style.animationDelay = d })
    counters(cur)
    bar.style.width = ((i + 1) / slides.length * 100) + '%'
    notes.textContent = cur.dataset.notes || ''
    history.replaceState(null, '', '#' + (i + 1))
  }
  addEventListener('keydown', (e) => {
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); show(i + 1) }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); show(i - 1) }
    else if (e.key === 'Home') show(0)
    else if (e.key === 'End') show(slides.length - 1)
    else if (e.key === 'n' || e.key === 'N') notes.style.display = notes.style.display === 'block' ? 'none' : 'block'
    else if (e.key === 'f' || e.key === 'F') { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen() }
  })
  addEventListener('click', (e) => { show(e.clientX > innerWidth / 2 ? i + 1 : i - 1) })
  show(i)
})()
