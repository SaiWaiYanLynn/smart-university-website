import { Bot, Maximize2, X } from 'lucide-react'
import { createContext, useContext, useEffect, useRef, useState, type MouseEvent, type ReactNode } from 'react'
import { Link, NavLink, useLocation, type NavLinkProps } from 'react-router-dom'

const OpenAssistant = createContext<((launcher: HTMLAnchorElement) => void) | null>(null)

export function AssistantLink({ onClick, ...props }: NavLinkProps) {
  const openAssistant = useContext(OpenAssistant)
  function launch(event: MouseEvent<HTMLAnchorElement>) {
    onClick?.(event)
    if (!openAssistant || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    openAssistant(event.currentTarget)
  }
  return <NavLink {...props} aria-haspopup={openAssistant ? 'dialog' : undefined} onClick={launch} />
}

export function AssistantPopup({ children, assistant, fullPage }: { children: ReactNode; assistant: ReactNode; fullPage: string }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const launcher = useRef<HTMLAnchorElement>(null)
  const closeButton = useRef<HTMLButtonElement>(null)
  const [started, setStarted] = useState(false)
  const { key, pathname } = useLocation()
  const isFullPage = pathname === fullPage

  useEffect(() => {
    dialog.current?.close()
  }, [key])

  function open(trigger: HTMLAnchorElement) {
    if (!dialog.current || dialog.current.open) return
    launcher.current = trigger
    setStarted(true)
    dialog.current.showModal()
    closeButton.current?.focus()
  }

  return (
    <OpenAssistant.Provider value={isFullPage ? null : open}>
      {children}
      <dialog ref={dialog} aria-labelledby="assistant-popup-title"
        onClose={() => launcher.current?.focus({ preventScroll: true })}
        className="fixed inset-0 m-auto h-[min(620px,calc(100dvh-1.5rem))] max-h-none w-[min(440px,calc(100vw-1.5rem))] max-w-none overflow-hidden rounded-lg border border-border bg-surface p-0 text-foreground shadow-md backdrop:bg-black/30 sm:h-[min(620px,calc(100dvh-3rem))]">
        <div className="flex h-full min-h-0 flex-col">
          <div className="flex shrink-0 items-center gap-1 border-b border-border px-3 py-2 sm:gap-2 sm:px-4">
            <span aria-hidden="true" className="grid size-8 shrink-0 place-items-center rounded-full bg-primary-subtle text-primary-subtle-foreground"><Bot className="size-5" /></span>
            <h2 id="assistant-popup-title" className="text-label-16 text-foreground">Ask the assistant</h2>
            <Link to={fullPage} aria-label="Open full assistant page" title="Open full assistant page"
              className="ml-auto grid size-10 shrink-0 place-items-center rounded-md hover:bg-surface-muted">
              <Maximize2 className="size-4" aria-hidden />
            </Link>
            <button ref={closeButton} type="button" aria-label="Close assistant" title="Close assistant" onClick={() => dialog.current?.close()}
              className="grid size-10 shrink-0 place-items-center rounded-md hover:bg-surface-muted">
              <X className="size-5" aria-hidden />
            </button>
          </div>
          {started && !isFullPage && assistant}
        </div>
      </dialog>
    </OpenAssistant.Provider>
  )
}
