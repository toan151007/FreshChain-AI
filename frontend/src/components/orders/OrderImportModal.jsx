import { useEffect, useRef, useState } from 'react'

import Field from '../common/Field.jsx'
import Icon from '../common/Icon.jsx'
import Modal from '../common/Modal.jsx'
import Spinner from '../common/Spinner.jsx'
import api, { tokenStore } from '../../services/api.js'
import { getErrorMessage } from '../../utils/format.js'

const ACCEPTED_EXTENSIONS = ['.xlsx', '.xls', '.csv']
const MAX_BYTES = 5 * 1024 * 1024

const TEMPLATE_COLUMNS = [
  { name: 'product_code', note: 'Mã sản phẩm (ví dụ SP0001)' },
  { name: 'quantity', note: 'Số lượng, lớn hơn 0' },
  { name: 'discount_percent', note: 'Giảm giá 0–100, có thể bỏ trống' },
  { name: 'expiry_date', note: 'Hạn sử dụng (yyyy-mm-dd hoặc dd/mm/yyyy), bỏ trống = 30 ngày' },
]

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
 * Upload an order as multipart/form-data.
 *
 * `fetch` is used instead of the shared axios instance on purpose: that
 * instance defaults to `Content-Type: application/json`, and axios turns a
 * FormData body into JSON when it sees that header. Going through fetch
 * lets the browser write the multipart boundary itself.
 */
async function postOrderFile(formData) {
  const response = await fetch('/api/v1/orders/import-excel', {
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
    const error = new Error('Order import failed')
    error.response = { status: response.status, data: payload ?? {} }
    throw error
  }
  return payload
}

async function downloadTemplate() {
  const response = await fetch('/api/v1/orders/import-template', {
    headers: { Authorization: `Bearer ${tokenStore.getAccess() ?? ''}` },
  })
  if (!response.ok) throw new Error('Template download failed')

  const blob = await response.blob()
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'mau_tao_don_hang.csv'
  document.body.appendChild(link)
  link.click()
  link.remove()
  /* Revoking immediately can cancel the download in some browsers. */
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export default function OrderImportModal({ open, onClose, onImported, defaultStoreId = '' }) {
  const [stores, setStores] = useState([])
  const [storesLoading, setStoresLoading] = useState(false)

  const [storeId, setStoreId] = useState(defaultStoreId)
  const [customerName, setCustomerName] = useState('')
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)

  const [saving, setSaving] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [error, setError] = useState('')

  const inputRef = useRef(null)

  /* Reset on every open so a cancelled upload never leaks into the next one. */
  useEffect(() => {
    if (!open) return
    setStoreId(defaultStoreId)
    setCustomerName('')
    setFile(null)
    setDragging(false)
    setError('')
    if (inputRef.current) inputRef.current.value = ''
  }, [open, defaultStoreId])

  useEffect(() => {
    if (!open) return undefined
    let cancelled = false
    setStoresLoading(true)

    api
      .get('/stores', { params: { page_size: 100 } })
      .then((response) => {
        if (!cancelled) setStores(response.data.items || [])
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err, 'Không tải được danh sách cửa hàng.'))
      })
      .finally(() => {
        if (!cancelled) setStoresLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [open])

  const pickFile = (candidate) => {
    if (!candidate) return
    const extension = fileExtension(candidate.name)
    if (!ACCEPTED_EXTENSIONS.includes(extension)) {
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      setError('Chỉ nhận file .xlsx, .xls hoặc .csv.')
      return
    }
    if (candidate.size > MAX_BYTES) {
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      setError(`File quá lớn (${formatSize(candidate.size)}). Kích thước tối đa là 5 MB.`)
      return
    }
    setFile(candidate)
    setError('')
  }

  const clearFile = () => {
    setFile(null)
    if (inputRef.current) inputRef.current.value = ''
  }

  const handleTemplate = async () => {
    setDownloading(true)
    setError('')
    try {
      await downloadTemplate()
    } catch {
      setError('Không tải được file mẫu. Vui lòng thử lại.')
    } finally {
      setDownloading(false)
    }
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!storeId) {
      setError('Vui lòng chọn cửa hàng.')
      return
    }
    if (!file) {
      setError('Vui lòng chọn file Excel hoặc CSV cần tải lên.')
      return
    }

    const formData = new FormData()
    formData.append('file', file)
    formData.append('store_id', String(storeId))
    if (customerName.trim()) formData.append('customer_name', customerName.trim())

    setSaving(true)
    try {
      const order = await postOrderFile(formData)
      onImported?.(order)
    } catch (err) {
      setError(getErrorMessage(err, 'Không tạo được đơn hàng từ file. Vui lòng kiểm tra lại nội dung file.'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      open={open}
      onClose={onClose}
      size="lg"
      title="Tạo đơn hàng từ Excel/CSV"
      description="Tải lên bảng tính gồm mã sản phẩm, số lượng và hạn sử dụng. Đơn nhập hàng được lưu ở trạng thái Chờ xử lý và tự cộng vào kho (bỏ trống hạn sử dụng = 30 ngày)."
      footer={
        <div className="flex w-full flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <button
            type="button"
            onClick={handleTemplate}
            className="btn-secondary"
            disabled={downloading || saving}
          >
            {downloading ? <Spinner label="" /> : <Icon name="download" className="h-4 w-4" />}
            Tải file mẫu
          </button>
          <div className="flex items-center gap-2">
            <button type="button" onClick={onClose} className="btn-secondary" disabled={saving}>
              Huỷ
            </button>
            <button type="submit" form="order-import-form" className="btn-primary" disabled={saving}>
              {saving ? <Spinner label="" /> : <Icon name="upload" className="h-4 w-4" />}
              Tạo đơn hàng
            </button>
          </div>
        </div>
      }
    >
      <form id="order-import-form" onSubmit={handleSubmit} noValidate className="space-y-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Cửa hàng" htmlFor="import-store" required>
            <select
              id="import-store"
              value={storeId}
              onChange={(event) => setStoreId(event.target.value)}
              className="input"
              disabled={storesLoading}
            >
              <option value="">{storesLoading ? 'Đang tải…' : 'Chọn cửa hàng'}</option>
              {stores.map((store) => (
                <option key={store.store_id} value={store.store_id}>
                  {store.store_name}
                </option>
              ))}
            </select>
          </Field>

          <Field
            label="Tên khách hàng"
            htmlFor="import-customer"
            hint="Không bắt buộc — để trống nếu khách lẻ."
          >
            <input
              id="import-customer"
              type="text"
              value={customerName}
              onChange={(event) => setCustomerName(event.target.value)}
              maxLength={150}
              placeholder="Ví dụ: Nguyễn Văn A"
              className="input"
            />
          </Field>
        </div>

        <div>
          <p className="label">
            File dữ liệu<span className="ml-0.5 text-red-500">*</span>
          </p>
          <label
            htmlFor="import-file"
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
              'flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed px-4 py-8 text-center transition-colors',
              dragging
                ? 'border-brand-600 bg-brand-50 dark:bg-brand-600/20'
                : 'border-slate-300 bg-slate-50/60 hover:border-brand-700 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800/40 dark:hover:border-brand-700',
            ].join(' ')}
          >
            <span className="flex h-11 w-11 items-center justify-center rounded-full bg-white text-brand-600 shadow-sm dark:bg-slate-900 dark:text-brand-700">
              <Icon name="file" className="h-5 w-5" />
            </span>
            <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
              Kéo thả file vào đây hoặc bấm để chọn
            </span>
            <span className="text-xs text-slate-400 dark:text-slate-500">
              Hỗ trợ .xlsx, .xls, .csv · tối đa 5 MB
            </span>
          </label>
          <input
            ref={inputRef}
            id="import-file"
            type="file"
            accept=".xlsx,.xls,.csv"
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
                onClick={clearFile}
                className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/40 dark:hover:text-red-400"
                aria-label="Bỏ file đã chọn"
              >
                <Icon name="close" className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-slate-50/70 px-4 py-3 text-sm dark:border-slate-800 dark:bg-slate-800/40">
          <p className="font-medium text-slate-700 dark:text-slate-200">Cấu trúc file</p>
          <ul className="mt-1.5 space-y-1 text-slate-500 dark:text-slate-400">
            {TEMPLATE_COLUMNS.map((column) => (
              <li key={column.name} className="flex flex-wrap items-baseline gap-2">
                <code className="rounded bg-white px-1.5 py-0.5 font-mono text-xs text-slate-700 dark:bg-slate-900 dark:text-slate-200">
                  {column.name}
                </code>
                <span>{column.note}</span>
              </li>
            ))}
          </ul>
          <p className="mt-2 text-xs text-slate-400 dark:text-slate-500">
            Dòng tiêu đề phải nằm ở dòng đầu tiên. Đơn giá và giá vốn lấy tự động từ danh mục sản phẩm.
            Sản phẩm được cộng/ghép vào lô tồn kho theo cửa hàng và hạn sử dụng; lô còn hơn 30 ngày hiện ở Kho hàng, lô ≤ 30 ngày hiện ở Cảnh báo.
          </p>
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
