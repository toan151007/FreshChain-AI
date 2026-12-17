import { useEffect, useRef, useState } from 'react'

import Icon from '../common/Icon.jsx'
import Modal from '../common/Modal.jsx'
import Spinner from '../common/Spinner.jsx'
import { tokenStore } from '../../services/api.js'
import { getErrorMessage } from '../../utils/format.js'
import { initials, resolveAvatar } from '../../utils/avatar.js'

const ACCEPTED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.webp']
const MAX_BYTES = 2 * 1024 * 1024

function fileExtension(name) {
  const dot = String(name || '').lastIndexOf('.')
  return dot === -1 ? '' : name.slice(dot).toLowerCase()
}

function formatSize(bytes) {
  if (!Number.isFinite(bytes)) return ''
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

/**
 * Upload an avatar as multipart/form-data.
 *
 * `fetch` is used instead of the shared axios instance on purpose: that
 * instance defaults to `Content-Type: application/json`, and axios turns a
 * FormData body into JSON when it sees that header. Going through fetch lets
 * the browser write the multipart boundary itself.
 */
async function postAvatarFile(formData) {
  const response = await fetch('/api/v1/avatars/me', {
    method: 'POST',
    headers: { Authorization: `Bearer ${tokenStore.getAccess() ?? ''}` },
    body: formData,
  })

  let payload = null
  try {
    payload = await response.json()
  } catch {
    payload = null
  }

  if (!response.ok) {
    const error = new Error('Avatar upload failed')
    error.response = { status: response.status, data: payload ?? {} }
    throw error
  }
  return payload
}

/**
 * Change the signed-in user's avatar: drag & drop or pick a file, see the
 * preview before saving, then upload. Validation happens twice on purpose:
 * here for instant feedback and again on the server, which is the authority.
 */
export default function AvatarUploadModal({ open, onClose, user, onUpdated }) {
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [dragging, setDragging] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const inputRef = useRef(null)

  /* Reset on every open so a cancelled pick never leaks into the next one. */
  useEffect(() => {
    if (!open) return
    setFile(null)
    setPreviewUrl('')
    setDragging(false)
    setError('')
    if (inputRef.current) inputRef.current.value = ''
  }, [open])

  /* Release the object URL whenever the preview is replaced or the modal
     closes, otherwise every pick leaks the previous blob in memory. */
  useEffect(() => {
    if (!previewUrl) return undefined
    return () => URL.revokeObjectURL(previewUrl)
  }, [previewUrl])

  const resetFile = () => {
    setFile(null)
    setPreviewUrl('')
    if (inputRef.current) inputRef.current.value = ''
  }

  const pickFile = (candidate) => {
    if (!candidate) return
    const extension = fileExtension(candidate.name)
    if (!ACCEPTED_EXTENSIONS.includes(extension)) {
      resetFile()
      setError('Chỉ nhận ảnh JPG, PNG hoặc WEBP.')
      return
    }
    if (candidate.size > MAX_BYTES) {
      resetFile()
      setError(`Ảnh quá lớn (${formatSize(candidate.size)}). Kích thước tối đa là 2 MB.`)
      return
    }
    setFile(candidate)
    setPreviewUrl(URL.createObjectURL(candidate))
    setError('')
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!file) {
      setError('Vui lòng chọn ảnh đại diện mới.')
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    setSaving(true)
    try {
      const updated = await postAvatarFile(formData)
      onUpdated?.(updated)
    } catch (err) {
      setError(getErrorMessage(err, 'Không lưu được ảnh đại diện. Vui lòng thử lại.'))
    } finally {
      setSaving(false)
    }
  }

  const currentSrc = previewUrl || resolveAvatar(user?.avatar_url)
  const displayName = user?.full_name || user?.username || ''

  return (
    <Modal
      open={open}
      onClose={onClose}
      size="avatar"
      title="Đổi ảnh đại diện"
      description="Chọn ảnh vuông để hiển thị đẹp nhất. Ảnh được cập nhật ngay trên thanh tiêu đề sau khi lưu."
      footer={
        <div className="flex items-center gap-2">
          <button type="button" onClick={onClose} className="btn-secondary" disabled={saving}>
            Huỷ
          </button>
          <button type="submit" form="avatar-upload-form" className="btn-primary" disabled={saving || !file}>
            {saving ? <Spinner label="" /> : <Icon name="upload" className="h-4 w-4" />}
            Lưu ảnh đại diện
          </button>
        </div>
      }
    >
      <form id="avatar-upload-form" onSubmit={handleSubmit} noValidate className="space-y-4">
        <div className="flex flex-col items-center gap-3">
          <span className="flex h-36 w-36 items-center justify-center overflow-hidden rounded-2xl border border-slate-200 bg-brand-50 text-2xl font-bold text-brand-700 dark:border-slate-700 dark:bg-brand-900/40 dark:text-brand-300">
            {currentSrc ? (
              <img
                src={currentSrc}
                alt={displayName ? `Ảnh đại diện của ${displayName}` : 'Ảnh đại diện'}
                className="h-full w-full object-cover"
              />
            ) : (
              initials(displayName)
            )}
          </span>
          <p className="text-xs text-slate-400 dark:text-slate-500">
            {file ? 'Xem trước ảnh mới' : 'Ảnh đại diện hiện tại'}
          </p>
        </div>

        <div>
          <label
            htmlFor="avatar-file"
            onDragOver={(event) => {
              event.preventDefault()
              setDragging(true)
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(event) => {
              event.preventDefault()
              setDragging(false)
              pickFile(event.dataTransfer.files?.[0])
            }}
            className={[
              'flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed px-4 py-6 text-center transition-colors',
              dragging
                ? 'border-brand-600 bg-brand-50 dark:bg-brand-600/20'
                : 'border-slate-300 bg-slate-50/60 hover:border-brand-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800/40 dark:hover:border-brand-700',
            ].join(' ')}
          >
            <span className="flex h-10 w-10 items-center justify-center rounded-full bg-white text-brand-600 shadow-sm dark:bg-slate-900 dark:text-brand-700">
              <Icon name="upload" className="h-5 w-5" />
            </span>
            <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
              Kéo thả ảnh vào đây hoặc bấm để chọn
            </span>
            <span className="text-xs text-slate-400 dark:text-slate-500">
              Hỗ trợ JPG, PNG, WEBP · tối đa 2 MB
            </span>
          </label>
          <input
            ref={inputRef}
            id="avatar-file"
            type="file"
            accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
            className="sr-only"
            onChange={(event) => pickFile(event.target.files?.[0])}
          />

          {file && (
            <div className="mt-2 flex items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3 py-2 dark:border-slate-700 dark:bg-slate-900">
              <div className="flex min-w-0 items-center gap-2">
                <Icon name="file" className="h-4 w-4 shrink-0 text-brand-600 dark:text-brand-700" />
                <span className="truncate text-sm text-slate-700 dark:text-slate-200">{file.name}</span>
                <span className="shrink-0 text-xs text-slate-400 dark:text-slate-500">{formatSize(file.size)}</span>
              </div>
              <button
                type="button"
                onClick={() => {
                  resetFile()
                  setError('')
                }}
                className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/40 dark:hover:text-red-400"
                aria-label="Bỏ ảnh đã chọn"
                disabled={saving}
              >
                <Icon name="close" className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        {error && (
          <p className="rounded-lg bg-red-50 px-3 py-2 text-sm font-medium text-red-700 dark:bg-red-950/40 dark:text-red-300">
            {error}
          </p>
        )}
      </form>
    </Modal>
  )
}
