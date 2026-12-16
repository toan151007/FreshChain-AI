import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'

import ConfirmDialog from '../components/common/ConfirmDialog.jsx'
import Field from '../components/common/Field.jsx'
import Icon from '../components/common/Icon.jsx'
import Modal from '../components/common/Modal.jsx'
import QueryFilterBanner from '../components/common/QueryFilterBanner.jsx'
import StoreFilter from '../components/common/StoreFilter.jsx'
import Toast from '../components/common/Toast.jsx'
import { useAuth } from '../contexts/AuthContext.jsx'
import api from '../services/api.js'
import { formatDate, formatNumber, getErrorMessage } from '../utils/format.js'

const PAGE_SIZE = 20

/* A lot within a month of expiry (or below the product's minimum stock) is a
   good candidate to move to another store instead of letting it spoil. Lots
   that already expired are never offered, because expired stock cannot be
   shipped. */
const TRANSFER_MAX_DAYS = 30

/* The Kho hang screen is the healthy-stock view: it only shows lots whose
   expiry date is more than 30 days away, sorted by nearest expiry first.
   Near-expiry and expired lots are handled on the Canh bao screen instead.
   The dropdown is intentionally display-only. */
const FRESH_FILTER_LABEL = 'Tất cả lô còn hạn > 30 ngày'

const EMPTY_FORM = {
  store_id: '',
  product_id: '',
  quantity: '0',
  received_date: '',
  expiry_date: '',
  batch_code: '',
}

/* Fresh batches are plain text; only expired / near-expiry rows get a colour
   and a dot. Red = expired or <= 3 days, amber = <= 7, yellow = <= 30. This
   keeps the inventory table calm instead of a wall of chips. */
function daysBadge(daysLeft) {
  if (daysLeft == null) return { text: 'Không rõ', tone: 'normal' }
  if (daysLeft === 0) return { text: 'Hết hạn hôm nay', tone: 'danger' }
  if (daysLeft < 0) return { text: `Đã hết hạn ${Math.abs(daysLeft)} ngày`, tone: 'danger' }
  if (daysLeft <= 3) return { text: `Còn ${daysLeft} ngày`, tone: 'danger' }
  if (daysLeft <= 7) return { text: `Còn ${daysLeft} ngày`, tone: 'warning' }
  if (daysLeft <= 30) return { text: `Còn ${daysLeft} ngày`, tone: 'caution' }
  return { text: `Còn ${daysLeft} ngày`, tone: 'normal' }
}

/* The API already sends `days_to_expiry` (or `days_left`), but compare the
   date itself as a fallback so the expired-lot rule never depends on that
   field being present. Both sides use local midnight, so "today" is 0. */
function daysUntilDate(dateText) {
  const text = String(dateText ?? '').trim().slice(0, 10)
  if (text === '') return null
  const [year, month, day] = text.split('-').map(Number)
  if (!year || !month || !day) return null
  const expiry = new Date(year, month - 1, day)
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  return Math.round((expiry.getTime() - today.getTime()) / 86400000)
}

/** Days left for a lot: server field first, then the expiry date. */
function lotDaysLeft(item) {
  const value = item?.days_to_expiry ?? item?.days_left
  if (value != null && value !== '') return Number(value)
  return daysUntilDate(item?.expiry_date)
}

/* A lot that expired before today cannot be transferred any more. A lot
   expiring today still can, so the cut-off is `< 0`, not `<= 0`. */
function isLotExpired(item) {
  const daysLeft = lotDaysLeft(item)
  return daysLeft != null && daysLeft < 0
}

const DAYS_TONE = {
  danger: { text: 'text-red-600 dark:text-red-400', dot: 'bg-red-500' },
  warning: { text: 'text-amber-600 dark:text-amber-400', dot: 'bg-amber-500' },
  caution: { text: 'text-yellow-600 dark:text-yellow-400', dot: 'bg-yellow-400' },
  normal: { text: 'text-slate-500 dark:text-slate-400', dot: null },
}

function TableSkeleton({ cols }) {
  return (
    <>
      {Array.from({ length: 6 }).map((_, idx) => (
        <tr key={idx} className="animate-pulse">
          {Array.from({ length: cols }).map((__, c) => (
            <td key={c} className="px-4 py-4">
              <div className="h-3 rounded bg-slate-100 dark:bg-slate-800" />
            </td>
          ))}
        </tr>
      ))}
    </>
  )
}

/** The API expects a plain `YYYY-MM-DD` date, not an ISO timestamp. */
function toDateOnly(value) {
  const text = String(value ?? '').trim()
  return text === '' ? null : text
}

export default function InventoryPage() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { hasPermission } = useAuth()
  /* Inventory is the one module staff may write to, so the gate is the
     permission flag rather than the role. */
  const canManage = hasPermission('can_manage_inventory')

  /* Cross-page filters from the spoilage report / URL. */
  const queryProductId = searchParams.get('product_id') ?? ''
  const queryCategoryId = searchParams.get('category_id') ?? ''
  const queryStoreId = searchParams.get('store_id') ?? ''

  const [page, setPage] = useState(1)
  const [reloadKey, setReloadKey] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [data, setData] = useState({ items: [], total: 0, pages: 0 })

  /* Reference lists for the create form. */
  const [stores, setStores] = useState([])
  const [products, setProducts] = useState([])

  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  const [deleteTarget, setDeleteTarget] = useState(null)
  const [deleting, setDeleting] = useState(false)

  const [toast, setToast] = useState(null)

  useEffect(() => {
    setPage(1)
  }, [queryProductId, queryCategoryId, queryStoreId])

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError('')

    api
      .get('/inventory', {
        params: {
          page,
          page_size: PAGE_SIZE,
          fresh: true,
          product_id: queryProductId || undefined,
          category_id: queryCategoryId || undefined,
          store_id: queryStoreId || undefined,
        },
      })
      .then((res) => {
        if (!cancelled) setData(res.data)
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err, 'Không tải được danh sách tồn kho.'))
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [page, reloadKey, queryProductId, queryCategoryId, queryStoreId])

  /* The create form needs both lists; the product list is also used to know
     `min_stock` so a low-stock lot can offer the transfer shortcut to every
     account, not just those allowed to edit inventory. */
  useEffect(() => {
    let cancelled = false
    const requests = [api.get('/products', { params: { page_size: 100 } })]
    if (canManage) requests.push(api.get('/stores', { params: { page_size: 100 } }))

    Promise.all(requests)
      .then(([productsRes, storesRes]) => {
        if (cancelled) return
        setProducts(productsRes.data.items || [])
        if (storesRes) setStores(storesRes.data.items || [])
      })
      .catch(() => {
        /* The form still opens; the selects just have no options. */
      })

    return () => {
      cancelled = true
    }
  }, [canManage])

  const items = data.items
  const totalCount = data.total
  const columns = canManage ? 8 : 7

  const storeNameById = useMemo(() => {
    const map = new Map()
    stores.forEach((store) => map.set(store.store_id, store.store_name))
    return map
  }, [stores])

  const productNameById = useMemo(() => {
    const map = new Map()
    products.forEach((product) => map.set(product.product_id, product.product_name))
    return map
  }, [products])

  /* Both conditions are per lot: expiry comes from the row itself, low stock
     compares this lot's quantity with the product's `min_stock`. */
  const isLowStock = (item) => {
    const product = products.find((entry) => entry.product_id === item.product_id)
    const minStock = Number(product?.min_stock ?? 0)
    return minStock > 0 && Number(item.quantity) <= minStock
  }

  const shouldSuggestTransfer = (item) => {
    /* Expired lots are excluded outright, even when they are also low on
       stock: stock that is already past its date cannot be shipped. */
    if (isLotExpired(item)) return false
    const daysLeft = lotDaysLeft(item)
    return (daysLeft != null && daysLeft <= TRANSFER_MAX_DAYS) || isLowStock(item)
  }

  const openTransfer = (item) => {
    const params = new URLSearchParams()
    params.set('product_id', item.product_id)
    if (item.store_id != null) params.set('store_id', item.store_id)
    navigate(`/transfers?${params.toString()}`)
  }

  const clearQueryFilter = () => {
    const next = new URLSearchParams(searchParams)
    next.delete('product_id')
    next.delete('category_id')
    next.delete('store_id')
    setSearchParams(next, { replace: true })
    setPage(1)
  }

  /* The store dropdown writes `store_id` into the URL: the same parameter the
     cross-page filter uses, so the banner, the "Xoa bo loc" button and the API
     call all keep reading one source of truth. */
  const setStoreFilter = (value) => {
    const next = new URLSearchParams(searchParams)
    if (value) next.set('store_id', value)
    else next.delete('store_id')
    setSearchParams(next, { replace: true })
  }

  const goToPage = (next) => {
    if (next < 1 || next > data.pages || next === page) return
    setPage(next)
  }

  const setField = (name, value) => {
    setForm((previous) => ({ ...previous, [name]: value }))
  }

  const openCreate = () => {
    setEditing(null)
    setForm({ ...EMPTY_FORM })
    setFormError('')
    setFormOpen(true)
  }

  const openEdit = (item) => {
    setEditing(item)
    setForm({
      store_id: String(item.store_id ?? ''),
      product_id: String(item.product_id ?? ''),
      quantity: String(item.quantity ?? 0),
      received_date: item.received_date ? String(item.received_date).slice(0, 10) : '',
      expiry_date: item.expiry_date ? String(item.expiry_date).slice(0, 10) : '',
      batch_code: item.batch_code ?? '',
    })
    setFormError('')
    setFormOpen(true)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    const quantity = Number(form.quantity)
    if (!Number.isFinite(quantity) || quantity < 0) {
      setFormError('Số lượng phải là số lớn hơn hoặc bằng 0.')
      return
    }

    if (!editing) {
      if (!form.store_id) {
        setFormError('Vui lòng chọn cửa hàng.')
        return
      }
      if (!form.product_id) {
        setFormError('Vui lòng chọn sản phẩm.')
        return
      }
    }

    const shared = {
      quantity,
      received_date: toDateOnly(form.received_date),
      expiry_date: toDateOnly(form.expiry_date),
      batch_code: form.batch_code.trim() || null,
    }

    setSaving(true)
    setFormError('')

    try {
      if (editing) {
        /* Store and product identify the batch and cannot be changed. */
        await api.put(`/inventory/${editing.inventory_id}`, shared)
      } else {
        await api.post('/inventory', {
          store_id: Number(form.store_id),
          product_id: Number(form.product_id),
          ...shared,
        })
      }

      setFormOpen(false)
      setToast({
        type: 'success',
        message: editing ? 'Đã cập nhật lô hàng.' : 'Đã thêm lô hàng mới.',
      })
      setReloadKey((key) => key + 1)
    } catch (requestError) {
      setFormError(getErrorMessage(requestError, 'Không lưu được lô hàng.'))
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (!deleteTarget) return

    setDeleting(true)
    try {
      await api.delete(`/inventory/${deleteTarget.inventory_id}`)
      setToast({ type: 'success', message: 'Đã xoá lô hàng.' })
      setDeleteTarget(null)

      if (data.items.length === 1 && page > 1) {
        setPage((current) => current - 1)
      } else {
        setReloadKey((key) => key + 1)
      }
    } catch (requestError) {
      setToast({
        type: 'error',
        message: getErrorMessage(requestError, 'Không xoá được lô hàng.'),
      })
      setDeleteTarget(null)
    } finally {
      setDeleting(false)
    }
  }

  const labelForRow = (item) => {
    const productName =
      item.product?.product_name ||
      productNameById.get(item.product_id) ||
      `sản phẩm #${item.product_id}`
    const storeName =
      item.store?.store_name ||
      storeNameById.get(item.store_id) ||
      `cửa hàng #${item.store_id}`
    return `${productName} tại ${storeName}`
  }

  return (
    <div className="space-y-5 animate-fade-in">
      <Toast type={toast?.type} message={toast?.message} onClose={() => setToast(null)} />

      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="btn-secondary inline-flex items-center gap-2 px-3 py-2"
        >
          <Icon name="chevronLeft" className="h-4 w-4" />
          <span>Quay lại</span>
        </button>
      </div>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-2xl">Kho hàng</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Lô hàng còn hạn trên 30 ngày, sắp xếp theo hạn sử dụng gần nhất.</p>
        </div>
        <div className="flex items-center gap-2">
          {canManage && (
            <button type="button" onClick={openCreate} className="btn-primary w-fit">
              <Icon name="plus" className="h-4 w-4" />
              Thêm lô hàng
            </button>
          )}
          <button type="button" onClick={() => setReloadKey((k) => k + 1)} className="btn-secondary w-fit">
            <Icon name="refresh" className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            Tải lại
          </button>
        </div>
      </div>

      <QueryFilterBanner
        productId={queryProductId}
        categoryId={queryCategoryId}
        storeId={queryStoreId}
        onClear={clearQueryFilter}
      />

      <div className="flex flex-wrap items-center gap-2">
        <label htmlFor="expiry-filter" className="sr-only">
          Hạn sử dụng
        </label>
        <select
          id="expiry-filter"
          value="fresh"
          onChange={() => {}}
          className="input w-auto min-w-[240px]"
          aria-label="Bộ lọc hạn sử dụng"
        >
          <option value="fresh">{FRESH_FILTER_LABEL}</option>
        </select>
        <StoreFilter
          id="inventory-store-filter"
          value={queryStoreId}
          onChange={setStoreFilter}
        />
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Hàng sắp hết hạn (≤ 30 ngày) và đã hết hạn được theo dõi tại trang Cảnh báo.
        </p>
      </div>

      <div className="card overflow-hidden">
        {error ? (
          <div className="flex flex-col items-center gap-3 px-6 py-16 text-center">
            <span className="flex h-12 w-12 items-center justify-center rounded-full bg-red-50 text-red-600 dark:bg-red-950/50 dark:text-red-400">
              <Icon name="warning" className="h-6 w-6" />
            </span>
            <div>
              <p className="font-semibold text-slate-900 dark:text-white">Không tải được dữ liệu</p>
              <p className="mt-1 max-w-md text-sm text-slate-500 dark:text-slate-400">{error}</p>
            </div>
            <button type="button" onClick={() => setReloadKey((k) => k + 1)} className="btn-secondary mt-1">
              <Icon name="refresh" className="h-4 w-4" />
              Thử lại
            </button>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[880px] text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50/70 text-xs uppercase tracking-wide text-slate-500 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
                    <th className="px-4 py-3 font-semibold">Sản phẩm</th>
                    <th className="px-4 py-3 font-semibold">Cửa hàng</th>
                    <th className="px-4 py-3 font-semibold">Mã lô</th>
                    <th className="px-4 py-3 text-right font-semibold">Số lượng</th>
                    <th className="px-4 py-3 font-semibold">Ngày nhập</th>
                    <th className="px-4 py-3 font-semibold">Hạn sử dụng</th>
                    <th className="px-4 py-3 font-semibold">Tình trạng</th>
                    {canManage && <th className="px-4 py-3 text-right font-semibold">Thao tác</th>}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {loading ? (
                    <TableSkeleton cols={columns} />
                  ) : items.length === 0 ? (
                    <tr>
                      <td colSpan={columns} className="px-6 py-16 text-center">
                        <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400 dark:bg-slate-800 dark:text-slate-500">
                          <Icon name="inventory" className="h-6 w-6" />
                        </span>
                        <p className="mt-3 font-semibold text-slate-700 dark:text-slate-200">
                          Không có lô hàng nào còn hạn trên 30 ngày
                        </p>
                      </td>
                    </tr>
                  ) : (
                    items.map((item, idx) => {
                      const daysLeft = lotDaysLeft(item)
                      const expired = isLotExpired(item)
                      const badge = daysBadge(daysLeft)
                      const prod = item.product || {}
                      const store = item.store || {}
                      const canTransfer = shouldSuggestTransfer(item)
                      return (
                        <tr
                          key={item.inventory_id || idx}
                          onClick={canTransfer ? () => openTransfer(item) : undefined}
                          className={[
                            'transition-colors',
                            canTransfer
                              ? 'cursor-pointer hover:bg-brand-50/60 dark:hover:bg-brand-950/20'
                              : 'hover:bg-slate-50/80 dark:hover:bg-slate-800/40',
                          ].join(' ')}
                          title={
                            canTransfer
                              ? 'Bấm để xem gợi ý điều chuyển cho lô hàng này'
                              : expired
                                ? 'Lô đã hết hạn, không thể điều chuyển'
                                : undefined
                          }
                        >
                          <td className="px-4 py-3.5">
                            <p className="font-medium text-slate-900 dark:text-white">{prod.product_name || `SP #${item.product_id}`}</p>
                            <p className="mt-0.5 font-mono text-xs text-slate-400 dark:text-slate-500">{prod.product_code || ''}</p>
                          </td>
                          <td className="px-4 py-3.5 text-slate-600 dark:text-slate-300">{store.store_name || `CH #${item.store_id}`}</td>
                          <td className="px-4 py-3.5 font-mono text-xs text-slate-500 dark:text-slate-400">{item.batch_code || '—'}</td>
                          <td className="px-4 py-3.5 text-right tabular-nums font-medium text-slate-800 dark:text-slate-100">{formatNumber(item.quantity)}</td>
                          <td className="px-4 py-3.5 text-slate-600 dark:text-slate-300">{formatDate(item.received_date)}</td>
                          <td className="px-4 py-3.5 text-slate-600 dark:text-slate-300">{formatDate(item.expiry_date)}</td>
                          <td className="px-4 py-3.5">
                            <span className={['inline-flex items-center gap-1.5 text-xs font-medium', DAYS_TONE[badge.tone].text].join(' ')}>
                              {DAYS_TONE[badge.tone].dot && (
                                <span className={['h-1.5 w-1.5 rounded-full', DAYS_TONE[badge.tone].dot].join(' ')} />
                              )}
                              {badge.text}
                            </span>
                            {canTransfer && (
                              <button
                                type="button"
                                onClick={(event) => {
                                  event.stopPropagation()
                                  openTransfer(item)
                                }}
                                className="mt-1.5 flex w-fit items-center gap-1 rounded-full bg-brand-50 px-2 py-0.5 text-xs font-semibold text-brand-700 ring-1 ring-brand-200 transition-colors hover:bg-brand-100 dark:bg-brand-950/40 dark:text-brand-300 dark:ring-brand-900 dark:hover:bg-brand-900/50"
                                aria-label={`Điều chuyển hàng cho ${prod.product_name || `sản phẩm #${item.product_id}`}`}
                              >
                                <Icon name="transfer" className="h-3 w-3" />
                                Điều chuyển hàng
                              </button>
                            )}
                          </td>
                          {canManage && (
                            <td className="px-4 py-3.5">
                              <div className="flex items-center justify-end gap-1">
                                <button
                                  type="button"
                                  onClick={(event) => {
                                    event.stopPropagation()
                                    openEdit(item)
                                  }}
                                  className="rounded-lg p-2 text-slate-500 transition-colors hover:bg-sky-50 hover:text-sky-600 dark:text-slate-400 dark:hover:bg-sky-950/50 dark:hover:text-sky-400"
                                  aria-label={`Sửa lô hàng ${item.batch_code || item.inventory_id}`}
                                >
                                  <Icon name="pencil" className="h-4 w-4" />
                                </button>
                                <button
                                  type="button"
                                  onClick={(event) => {
                                    event.stopPropagation()
                                    setDeleteTarget(item)
                                  }}
                                  className="rounded-lg p-2 text-slate-500 transition-colors hover:bg-red-50 hover:text-red-600 dark:text-slate-400 dark:hover:bg-red-950/50 dark:hover:text-red-400"
                                  aria-label={`Xoá lô hàng ${item.batch_code || item.inventory_id}`}
                                >
                                  <Icon name="trash" className="h-4 w-4" />
                                </button>
                              </div>
                            </td>
                          )}
                        </tr>
                      )
                    })
                  )}
                </tbody>
              </table>
            </div>
            {data.pages > 0 && (
              <div className="flex flex-col items-center justify-between gap-3 border-t border-slate-200 px-4 py-3 dark:border-slate-800 sm:flex-row">
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Hiển thị {(page - 1) * PAGE_SIZE + 1}–{Math.min(page * PAGE_SIZE, data.total)} của {formatNumber(totalCount)} lô hàng
                </p>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => goToPage(page - 1)} disabled={loading || page <= 1} className="btn-secondary px-3 py-2"><Icon name="chevronLeft" className="h-4 w-4" /></button>
                  <span className="min-w-[72px] text-center text-sm font-medium text-slate-600 dark:text-slate-300">{page} / {data.pages}</span>
                  <button type="button" onClick={() => goToPage(page + 1)} disabled={loading || page >= data.pages} className="btn-secondary px-3 py-2"><Icon name="chevronRight" className="h-4 w-4" /></button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
      {!canManage && (
        <p className="flex items-center gap-2 text-xs text-slate-400 dark:text-slate-500">
          <Icon name="shield" className="h-4 w-4" />
          Tài khoản của bạn đang tắt quyền quản lý kho nên chỉ xem được danh sách.
        </p>
      )}

      <Modal
        open={formOpen}
        title={editing ? 'Sửa lô hàng' : 'Thêm lô hàng'}
        description={
          editing
            ? 'Cửa hàng và sản phẩm của lô hàng không thể thay đổi.'
            : 'Chọn cửa hàng, sản phẩm và nhập thông tin lô hàng. Các trường có dấu * là bắt buộc.'
        }
        onClose={() => {
          if (!saving) setFormOpen(false)
        }}
        size="lg"
        footer={
          <>
            <button type="button" onClick={() => setFormOpen(false)} disabled={saving} className="btn-secondary">
              Huỷ
            </button>
            <button type="submit" form="inventory-form" disabled={saving} className="btn-primary">
              {saving ? (
                <>
                  <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />
                  Đang lưu…
                </>
              ) : (
                <>
                  <Icon name="check" className="h-4 w-4" />
                  {editing ? 'Lưu thay đổi' : 'Thêm lô hàng'}
                </>
              )}
            </button>
          </>
        }
      >
        <form id="inventory-form" onSubmit={handleSubmit} className="space-y-4">
          {formError && (
            <div className="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-700 dark:border-red-900/60 dark:bg-red-950/40 dark:text-red-300">
              <Icon name="warning" className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{formError}</span>
            </div>
          )}

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <Field label="Cửa hàng" htmlFor="store_id" required>
              <select
                id="store_id"
                value={form.store_id}
                onChange={(event) => setField('store_id', event.target.value)}
                className="input"
                disabled={Boolean(editing)}
                required
              >
                <option value="">— Chọn cửa hàng —</option>
                {stores.map((store) => (
                  <option key={store.store_id} value={store.store_id}>
                    {store.store_name}
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Sản phẩm" htmlFor="product_id" required>
              <select
                id="product_id"
                value={form.product_id}
                onChange={(event) => setField('product_id', event.target.value)}
                className="input"
                disabled={Boolean(editing)}
                required
              >
                <option value="">— Chọn sản phẩm —</option>
                {products.map((product) => (
                  <option key={product.product_id} value={product.product_id}>
                    {product.product_name} ({product.product_code})
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Số lượng" htmlFor="quantity" required>
              <input
                id="quantity"
                type="number"
                min="0"
                step="1"
                value={form.quantity}
                onChange={(event) => setField('quantity', event.target.value)}
                className="input"
                required
              />
            </Field>

            <Field label="Mã lô" htmlFor="batch_code">
              <input
                id="batch_code"
                value={form.batch_code}
                onChange={(event) => setField('batch_code', event.target.value)}
                className="input"
                maxLength={50}
                placeholder="Ví dụ: LOT-2026-01"
              />
            </Field>

            <Field label="Ngày nhập" htmlFor="received_date">
              <input
                id="received_date"
                type="date"
                value={form.received_date}
                onChange={(event) => setField('received_date', event.target.value)}
                className="input"
              />
            </Field>

            <Field label="Hạn sử dụng" htmlFor="expiry_date" hint="Nên nhập với hàng dễ hỏng.">
              <input
                id="expiry_date"
                type="date"
                value={form.expiry_date}
                onChange={(event) => setField('expiry_date', event.target.value)}
                className="input"
              />
            </Field>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Xoá lô hàng"
        message={
          deleteTarget
            ? `Bạn có chắc muốn xoá lô hàng ${deleteTarget.batch_code ? `"${deleteTarget.batch_code}" ` : ''}của ${labelForRow(deleteTarget)}? Hành động này không thể hoàn tác.`
            : ''
        }
        busy={deleting}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
      />
    </div>
  )
}
