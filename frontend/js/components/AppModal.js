// Dialog rendered on <body>. Locks page scroll while open, closes on Escape or backdrop click.
const { watch, onBeforeUnmount } = Vue

// Open dialogs, newest last. Only the top one reacts to Escape.
const stack = []
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && stack.length) { e.stopPropagation(); stack[stack.length - 1]() } })

let openCount = 0
function lock(on) {
  openCount = Math.max(0, openCount + (on ? 1 : -1))
  const sbw = window.innerWidth - document.documentElement.clientWidth
  if (openCount > 0) { document.body.style.paddingRight = sbw > 0 ? sbw + 'px' : ''; document.body.classList.add('modal-lock') }
  else { document.body.classList.remove('modal-lock'); document.body.style.paddingRight = '' }
}

export default {
  props: { open: Boolean, title: String, subtitle: String, width: { type: String, default: '520px' } },
  emits: ['close'],
  setup(props, { emit }) {
    let locked = false
    const close = () => emit('close')
    const release = () => { lock(false); locked = false; const i = stack.indexOf(close); if (i >= 0) stack.splice(i, 1) }
    watch(() => props.open, (o) => {
      if (o && !locked) { lock(true); locked = true; stack.push(close) }
      if (!o && locked) release()
    }, { immediate: true })
    onBeforeUnmount(() => { if (locked) release() })
    let downOnBackdrop = false
    return {
      down: (e) => { downOnBackdrop = e.target === e.currentTarget },
      up: (e) => { if (downOnBackdrop && e.target === e.currentTarget) emit('close'); downOnBackdrop = false },
    }
  },
  template: `
    <teleport to="body">
      <transition name="modal">
        <div v-if="open" class="modal-backdrop-x" @mousedown="down" @mouseup="up">
          <div class="modal-x" :style="{ maxWidth: width }" role="dialog" aria-modal="true" :aria-label="title">
            <div class="modal-x-head">
              <div class="min-w-0">
                <h2>{{ title }}</h2>
                <p v-if="subtitle" class="small text-secondary mb-0 mt-1">{{ subtitle }}</p>
              </div>
              <button type="button" class="btn btn-ghost btn-icon btn-sm" aria-label="Close" @click="$emit('close')"><i class="bi bi-x-lg"></i></button>
            </div>
            <div class="modal-x-body"><slot></slot></div>
            <div v-if="$slots.footer" class="modal-x-foot"><slot name="footer"></slot></div>
          </div>
        </div>
      </transition>
    </teleport>`,
}
