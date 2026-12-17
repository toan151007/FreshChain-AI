import { useEffect } from 'react'
import { createPortal } from 'react-dom'

import Icon from './Icon.jsx'

const SIZES = {
  sm: 'max-w-md',
  avatar: 'max-w-[480px]',
  md: 'max-w-lg',
  lg: 'max-w-2xl',
  xl: 'max-w-4xl',
}

/**
 * Accessible dialog shell shared by every create/edit form.
 *
 * Closes on Escape and on a backdrop click, locks page scrolling while open,
 * and keeps the footer sticky so the save button stays reachable on mobile.
 */
export default function Modal({
  open,
  title,
  description,
  onClose,
  children,
  footer,
  size = 'md',
}) {
  useEffect(() => {
    if (!open) return undefined

    const onKeyDown = (event) => {
      if (event.key === 'Escape') onClose?.()
    }

    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    document.addEventListener('keydown', onKeyDown)

    return () => {
      document.removeEventListener('keydown', onKeyDown)
      document.body.style.overflow = previousOverflow
    }
  }, [open, onClose])

  if (!open) return null

  /* Render into document.body, not inside the component tree: a fixed
     overlay inside a header with backdrop-filter is positioned relative to
     that header (its containing block), which used to push the dialog up. */
  return createPortal(
    <div
      className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-slate-900/50 p-4 backdrop-blur-sm"
      role="presentation"
      onMouseDown={(event) => {
        /* Only a click on the backdrop itself closes the dialog. */
        if (event.target === event.currentTarget) onClose?.()
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={[
          'flex max-h-[calc(100vh-32px)] w-full flex-col overflow-y-auto rounded-xl border border-slate-200 bg-white shadow-xl',
          'dark:border-slate-800 dark:bg-slate-900',
          SIZES[size] ?? SIZES.md,
        ].join(' ')}
      >
        <div className="flex shrink-0 items-start gap-3 border-b border-slate-200 px-5 py-4 dark:border-slate-800">
          <div className="min-w-0 flex-1">
            <h2 className="text-base font-bold text-slate-900 dark:text-white">{title}</h2>
            {description && (
              <p className="mt-0.5 text-sm text-slate-500 dark:text-slate-400">{description}</p>
            )}
          </div>
          <button
            type="button"
            onClick={() => onClose?.()}
            className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            aria-label="Đóng hộp thoại"
          >
            <Icon name="close" className="h-5 w-5" />
          </button>
        </div>

        <div className="shrink-0 px-5 py-4">{children}</div>

        {footer && (
          <div className="flex shrink-0 items-center justify-end gap-2 border-t border-slate-200 bg-slate-50/70 px-5 py-3 dark:border-slate-800 dark:bg-slate-800/40">
            {footer}
          </div>
        )}
      </div>
    </div>,
    document.body,
  )
}
