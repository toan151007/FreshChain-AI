import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../components/common/Icon.jsx'
import Spinner from '../components/common/Spinner.jsx'
import StoreFilter from '../components/common/StoreFilter.jsx'
import api from '../services/api.js'
import { formatDate, formatNumber, getErrorMessage } from '../utils/format.js'

/* Quick filter pills. The API already supports `alert_type`, so each pill is
   a single request - no "Apply" button needed. */
const QUICK_FILTERS = [
  { value: '', label: 'Tất cả' },
  { value: 'expired', label: 'Đã hết hạn' },
  { value: 'expiring_soon', label: 'Sắp hết hạn' },
  { value: 'low_stock', label: 'Tồn kho thấp' },
]

/* Severity is rendered as a small dot plus a label instead of a filled badge,
   so a long table no longer looks like a wall of coloured chips. */
const SEVERITY_MAP = {
  critical: { label: 'Nghiêm trọng', dot: 'bg-red-500', text: 'text-red-600 dark:text-red-400' },
  high: { label: 'Cao', dot: 'bg-orange-500', text: 'text-orange-600 dark:text-orange-400' },
  medium: { label: 'Trung bình', dot: 'bg-amber-500', text: 'text-amber-600 dark:text-amber-400' },
  low: { label: 'Thấp', dot: 'bg-sky-500', text: 'text-sky-600 dark:text-sky-400' },
}

const TITLE_MAP = {
  expired: 'Lô hàng đã hết hạn',
  expiring_soon: 'Lô hàng sắp hết hạn',
  low_stock: 'Tồn kho thấp',
  over_stock: 'Tồn kho dư',
  forecast_anomaly: 'Bất thường dự báo',
}

/* Two mutually exclusive expiry filter groups. The API accepts
   `expiry_status=expiring|expired` plus `days=N` and sorts the result by
   days left / overdue ascending. */
const EXPIRING_OPTIONS = [
  { value: '3', label: '≤ 3 ngày' },
  { value: '5', label: '≤ 5 ngày' },
  { value: '7', label: '≤ 7 ngày' },
  { value: '14', label: '≤ 14 ngày' },
  { value: '30', label: '≤ 30 ngày' },
]

const EXPIRED_OPTIONS = [
  { value: '3', label: '> 3 ngày' },
  { value: '5', label: '> 5 ngày' },
  { value: '7', label: '> 7 ngày' },
  { value: '14', label: '> 14 ngày' },
  { value: '30', label: '> 30 ngày' },
]

/* Days left / overdue shown on every expiry row. The API returns
   `days_left` (negative = already expired); fall back to the expiry date so
   the label never depends on that field being present. */
const EXPIRY_TONE = {
  danger: { text: 'text-red-600 dark:text-red-400', dot: 'bg-red-500' },
  warning: { text: 'text-amber-600 dark:text-amber-400', dot: 'bg-amber-500' },
  caution: { text: 'text-yellow-600 dark:text-yellow-400', dot: 'bg-yellow-400' },
  normal: { text: 'text-slate-500 dark:text-slate-400', dot: null },
}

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

function alertDaysLeft(alert) {
  const value = alert?.days_left ?? alert?.days_to_expiry
  if (value != null && value !== '') return Number(value)
  return daysUntilDate(alert?.expiry_date)
}

function expiryDaysText(daysLeft) {
  if (daysLeft == null) return null
  if (daysLeft < 0) return { text: `Đã hết hạn ${Math.abs(daysLeft)} ngày`, tone: 'danger' }
  if (daysLeft === 0) return { text: 'Hết hạn hôm nay', tone: 'danger' }
  if (daysLeft <= 3) return { text: `Còn ${daysLeft} ngày`, tone: 'danger' }
  if (daysLeft <= 7) return { text: `Còn ${daysLeft} ngày`, tone: 'warning' }
  if (daysLeft <= 30) return { text: `Còn ${daysLeft} ngày`, tone: 'caution' }
  return { text: `Còn ${daysLeft} ngày`, tone: 'normal' }
}

/* Wait for the user to stop typing before hitting the API. 300 ms is short
   enough to feel instant and long enough to skip the intermediate keystrokes. */
const SEARCH_DEBOUNCE_MS = 300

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

export default function AlertsPage() {
  const navigate = useNavigate()
  const [page, setPage] = useState(1)
  const [alertType, setAlertType] = useState('')
  const [severity, setSeverity] = useState('')
  const [unreadOnly, setUnreadOnly] = useState(false)
  const [storeId, setStoreId] = useState('')
  const [expiryStatus, setExpiryStatus] = useState('')
  const [expiryDays, setExpiryDays] = useState('')
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [stores, setStores] = useState([])
  const [reloadKey, setReloadKey] = useState(0)
  const [loading, setLoading] = useState(true)
  const [actioning, setActioning] = useState(null)
  const [error, setError] = useState('')
  const [data, setData] = useState({ items: [], total: 0, pages: 0 })

  /* Store list for the dropdown. Loaded once; a failure only leaves the
     dropdown with "Tất cả cửa hàng", it must not break the page. */
  useEffect(() => {
    let cancelled = false
    api
      .get('/stores', { params: { page_size: 100 } })
      .then((res) => {
        if (!cancelled) setStores(res.data.items || [])
      })
      .catch(() => {
        /* ignore - the filter simply has no options */
      })
    return () => {
      cancelled = true
    }
  }, [])

  /* Debounce the search box: one request after the user stops typing. */
  useEffect(() => {
    const timer = setTimeout(() => {
      setSearch(searchInput.trim())
    }, SEARCH_DEBOUNCE_MS)
    return () => clearTimeout(timer)
  }, [searchInput])

  useEffect(() => {
    setPage(1)
  }, [alertType, severity, unreadOnly, storeId, expiryStatus, expiryDays, search])

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError('')
    api
      .get(unreadOnly ? '/alerts/unread' : '/alerts', {
        params: {
          page,
          page_size: 20,
          severity: severity || undefined,
          alert_type: alertType || undefined,
          store_id: storeId || undefined,
          expiry_status: expiryStatus || undefined,
          days: expiryStatus && expiryDays ? Number(expiryDays) : undefined,
          search: search || undefined,
        },
      })
      .then((res) => {
        if (!cancelled) setData(res.data)
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err, 'Không tải được danh sách cảnh báo.'))
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [page, alertType, severity, unreadOnly, storeId, expiryStatus, expiryDays, search, reloadKey])

  const markRead = async (alertId) => {
    setActioning(alertId)
    try {
      await api.put(`/alerts/${alertId}/read`, { is_read: true })
      setReloadKey((k) => k + 1)
    } catch (err) {
      setError(getErrorMessage(err, 'Không thể đánh dấu đã đọc.'))
    } finally {
      setActioning(null)
    }
  }

  const goToPage = (next) => {
    if (next < 1 || next > data.pages || next === page) return
    setPage(next)
  }

  const clearFilters = () => {
    setAlertType('')
    setSeverity('')
    setUnreadOnly(false)
    setStoreId('')
    setExpiryStatus('')
    setExpiryDays('')
    setSearchInput('')
    setSearch('')
  }

  const changeExpiryFilter = (status, value) => {
    /* The two expiry dropdowns are mutually exclusive. Choosing one also
       clears the overlapping "Đã hết hạn / Sắp hết hạn" type pill. */
    setAlertType('')
    if (!value) {
      setExpiryStatus('')
      setExpiryDays('')
      return
    }
    setExpiryStatus(status)
    setExpiryDays(value)
  }

  const activeFilter = QUICK_FILTERS.find((item) => item.value === alertType)
  const storeNameById = useMemo(() => {
    const map = new Map()
    stores.forEach((store) => map.set(store.store_id, store.store_name))
    return map
  }, [stores])
  const hasFilters = Boolean(
    alertType || severity || unreadOnly || storeId || expiryStatus || search,
  )

  return (
    <div className="space-y-5 animate-fade-in">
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
          <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-2xl">Cảnh báo</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Theo dõi toàn bộ lô hàng sắp hết hạn (≤ 30 ngày) và đã hết hạn.</p>
        </div>
        <button type="button" onClick={() => setReloadKey((k) => k + 1)} className="btn-secondary w-fit">
          <Icon name="refresh" className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          Tải lại
        </button>
      </div>

      {/* Toolbar: free-text search + store dropdown on top, quick pills below.
          Every control writes to its own state and the fetch effect reacts, so
          the pills and the two new filters always stay in sync. */}
      <div className="card space-y-3 p-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center">
          <div className="relative flex-1">
            <Icon
              name="search"
              className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              type="search"
              value={searchInput}
              onChange={(event) => setSearchInput(event.target.value)}
              placeholder="Tìm tên sản phẩm hoặc cửa hàng..."
              className="input pl-10"
              aria-label="Tìm cảnh báo theo tên sản phẩm hoặc cửa hàng"
            />
          </div>
          <StoreFilter
            value={storeId}
            onChange={setStoreId}
            stores={stores}
            className="lg:w-64"
            minWidthClass="min-w-[190px] w-full"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {QUICK_FILTERS.map((filter) => {
            const active = alertType === filter.value
            return (
              <button
                key={filter.value || 'all'}
                type="button"
                onClick={() => {
                  setAlertType(filter.value)
                  if (filter.value) {
                    setExpiryStatus('')
                    setExpiryDays('')
                  }
                }}
                aria-pressed={active}
                className={[
                  'rounded-full px-3.5 py-1.5 text-sm font-medium transition-colors',
                  active
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700',
                ].join(' ')}
              >
                {filter.label}
              </button>
            )
          })}

          <span className="mx-1 hidden h-5 w-px bg-slate-200 dark:bg-slate-700 sm:block" aria-hidden="true" />

          <select value={severity} onChange={(e) => setSeverity(e.target.value)} className="input w-auto min-w-[140px]">
            <option value="">Tất cả mức độ</option>
            <option value="critical">Nghiêm trọng</option>
            <option value="high">Cao</option>
            <option value="medium">Trung bình</option>
            <option value="low">Thấp</option>
          </select>
          <button
            type="button"
            onClick={() => setUnreadOnly((v) => !v)}
            className={['btn-secondary px-3', unreadOnly ? 'border-brand-500 text-brand-700 dark:text-brand-300' : ''].join(' ')}
          >
            <Icon name="alerts" className="h-4 w-4" />
            {unreadOnly ? 'Hiện tất cả' : 'Chỉ hiện chưa đọc'}
          </button>
          {hasFilters && (
            <button type="button" onClick={clearFilters} className="btn-secondary px-3 text-slate-500 dark:text-slate-400">
              <Icon name="close" className="h-4 w-4" />
              Xoá lọc
            </button>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-slate-100 pt-3 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <label htmlFor="expiring-filter" className="whitespace-nowrap text-xs font-medium text-slate-500 dark:text-slate-400">
              Sắp hết hạn trong
            </label>
            <select
              id="expiring-filter"
              value={expiryStatus === 'expiring' ? expiryDays : ''}
              onChange={(e) => changeExpiryFilter('expiring', e.target.value)}
              className="input w-auto min-w-[130px]"
            >
              <option value="">Tất cả</option>
              {EXPIRING_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <label htmlFor="expired-filter" className="whitespace-nowrap text-xs font-medium text-slate-500 dark:text-slate-400">
              Đã hết hạn quá
            </label>
            <select
              id="expired-filter"
              value={expiryStatus === 'expired' ? expiryDays : ''}
              onChange={(e) => changeExpiryFilter('expired', e.target.value)}
              className="input w-auto min-w-[130px]"
            >
              <option value="">Tất cả</option>
              {EXPIRED_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </div>
        </div>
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
            <button type="button" onClick={() => setError('')} className="btn-secondary mt-1">Đóng</button>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[820px] text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50/70 text-xs uppercase tracking-wide text-slate-500 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
                    <th className="px-4 py-3 font-semibold">Cảnh báo</th>
                    <th className="px-4 py-3 font-semibold">Hạn sử dụng</th>
                    <th className="px-4 py-3 font-semibold">Mức độ</th>
                    <th className="px-4 py-3 font-semibold">Ngày tạo</th>
                    <th className="px-4 py-3 text-right font-semibold">Thao tác</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {loading ? (
                    <TableSkeleton cols={5} />
                  ) : data.items.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="px-6 py-16 text-center">
                        <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400 dark:bg-slate-800 dark:text-slate-500">
                          <Icon name="search" className="h-6 w-6" />
                        </span>
                        <p className="mt-3 font-semibold text-slate-700 dark:text-slate-200">
                          {search
                            ? `Không tìm thấy cảnh báo nào khớp "${search}"`
                            : expiryStatus
                              ? 'Không có lô hàng phù hợp bộ lọc hạn sử dụng'
                              : alertType
                                ? `Không có cảnh báo "${activeFilter?.label}"`
                                : 'Không có cảnh báo'}
                        </p>
                        {storeId && (
                          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
                            Đang lọc theo cửa hàng {storeNameById.get(Number(storeId)) || `#${storeId}`}
                          </p>
                        )}
                        {hasFilters && (
                          <button type="button" onClick={clearFilters} className="btn-secondary mt-4">
                            Xoá bộ lọc
                          </button>
                        )}
                      </td>
                    </tr>
                  ) : (
                    data.items.map((alert) => {
                      const severityMeta = SEVERITY_MAP[alert.severity] || SEVERITY_MAP.low
                      const productName = alert.product?.product_name || (alert.product_id ? `#${alert.product_id}` : '')
                      const storeName = alert.store?.store_name || ''
                      const context = [productName, storeName].filter(Boolean).join(' · ')
                      const daysLeft = alertDaysLeft(alert)
                      const expiryMeta = alert.expiry_date ? expiryDaysText(daysLeft) : null
                      return (
                        <tr key={alert.alert_id} className="transition-colors hover:bg-slate-50/80 dark:hover:bg-slate-800/40">
                          <td className="px-4 py-3.5">
                            <div className="flex items-start gap-2">
                              <span
                                className={[
                                  'mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full',
                                  alert.is_read ? 'bg-transparent' : 'bg-brand-500',
                                ].join(' ')}
                                aria-hidden="true"
                              />
                              <div className="min-w-0">
                                <p className="font-medium text-slate-900 dark:text-white">
                                  {TITLE_MAP[alert.alert_type] || alert.alert_type}
                                </p>
                                {context && (
                                  <p className="mt-0.5 truncate text-xs text-slate-500 dark:text-slate-400">{context}</p>
                                )}
                              </div>
                            </div>
                          </td>
                          <td className="px-4 py-3.5">
                            {alert.expiry_date ? (
                              <div>
                                <p className="text-slate-600 dark:text-slate-300">{formatDate(alert.expiry_date)}</p>
                                {expiryMeta && (
                                  <span
                                    className={[
                                      'mt-0.5 inline-flex items-center gap-1.5 text-xs font-medium',
                                      EXPIRY_TONE[expiryMeta.tone].text,
                                    ].join(' ')}
                                  >
                                    {EXPIRY_TONE[expiryMeta.tone].dot && (
                                      <span
                                        className={[
                                          'h-1.5 w-1.5 rounded-full',
                                          EXPIRY_TONE[expiryMeta.tone].dot,
                                        ].join(' ')}
                                      />
                                    )}
                                    {expiryMeta.text}
                                  </span>
                                )}
                              </div>
                            ) : (
                              <span className="text-slate-400 dark:text-slate-500">—</span>
                            )}
                          </td>
                          <td className="px-4 py-3.5">
                            <span className={['inline-flex items-center gap-1.5 text-xs font-medium', severityMeta.text].join(' ')}>
                              <span className={['h-1.5 w-1.5 rounded-full', severityMeta.dot].join(' ')} />
                              {severityMeta.label}
                            </span>
                          </td>
                          <td className="px-4 py-3.5 text-slate-500 dark:text-slate-400">{formatDate(alert.created_at)}</td>
                          <td className="px-4 py-3.5 text-right">
                            {!alert.is_read && (
                              <button
                                type="button"
                                onClick={() => markRead(alert.alert_id)}
                                disabled={actioning === alert.alert_id}
                                className="btn-secondary px-3 py-1.5"
                                aria-label="Đánh dấu đã đọc"
                              >
                                {actioning === alert.alert_id ? <Spinner label="" /> : <><Icon name="check" className="h-4 w-4" />Đã đọc</>}
                              </button>
                            )}
                          </td>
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
                  Trang {page} / {data.pages} · Tổng {formatNumber(data.total)} cảnh báo
                </p>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => goToPage(page - 1)} disabled={loading || page <= 1} className="btn-secondary px-3 py-2"><Icon name="chevronLeft" className="h-4 w-4" /></button>
                  <button type="button" onClick={() => goToPage(page + 1)} disabled={loading || page >= data.pages} className="btn-secondary px-3 py-2"><Icon name="chevronRight" className="h-4 w-4" /></button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
