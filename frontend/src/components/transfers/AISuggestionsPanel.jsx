import { useEffect, useState } from 'react'

import Icon from '../common/Icon.jsx'
import api from '../../services/api.js'
import { formatNumber, getErrorMessage } from '../../utils/format.js'

/* Mức khẩn cấp do `sp_Transfer_SuggestAI` tính từ số ngày phủ của cửa hàng
   NHẬN: dưới 3 ngày = CRITICAL, 3-7 ngày = WARNING, còn lại = NORMAL. */
const URGENCY_META = {
  CRITICAL: {
    label: 'Khẩn cấp',
    badge:
      'bg-red-50 text-red-700 ring-1 ring-red-200 dark:bg-red-950/50 dark:text-red-300 dark:ring-red-900',
    dot: 'bg-red-500',
  },
  WARNING: {
    label: 'Cảnh báo',
    badge:
      'bg-amber-50 text-amber-700 ring-1 ring-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:ring-amber-900',
    dot: 'bg-amber-500',
  },
  NORMAL: {
    label: 'Bình thường',
    badge:
      'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:ring-emerald-900',
    dot: 'bg-emerald-500',
  },
}

const TARGET_OPTIONS = [
  { value: 7, label: '7 ngày' },
  { value: 14, label: '14 ngày' },
  { value: 21, label: '21 ngày' },
  { value: 30, label: '30 ngày' },
]

/* Mau theo nhom nhan do backend tra ve. Dung `startsWith` de nhan co kem ma
   cua hang ("Bán rất chạy tại CH03") van khop mau, khong phu thuoc ma cu the. */
const TAG_TONES = [
  {
    prefix: 'Cảnh báo vàng',
    className:
      'bg-amber-50 text-amber-700 ring-1 ring-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:ring-amber-900',
  },
  {
    prefix: 'Khẩn cấp',
    className:
      'bg-red-50 text-red-700 ring-1 ring-red-200 dark:bg-red-950/50 dark:text-red-300 dark:ring-red-900',
  },
  {
    prefix: 'Cảnh báo',
    className:
      'bg-amber-50 text-amber-700 ring-1 ring-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:ring-amber-900',
  },
  {
    prefix: 'Tồn kho cao',
    className:
      'bg-sky-50 text-sky-700 ring-1 ring-sky-200 dark:bg-sky-950/40 dark:text-sky-300 dark:ring-sky-900',
  },
  {
    prefix: 'Kho trung tâm',
    className:
      'bg-sky-50 text-sky-700 ring-1 ring-sky-200 dark:bg-sky-950/40 dark:text-sky-300 dark:ring-sky-900',
  },
  {
    prefix: 'Cần nhập thêm',
    className:
      'bg-rose-50 text-rose-700 ring-1 ring-rose-200 dark:bg-rose-950/40 dark:text-rose-300 dark:ring-rose-900',
  },
  {
    prefix: 'Bán rất chạy',
    className:
      'bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:ring-emerald-900',
  },
  {
    prefix: 'Bán chậm',
    className:
      'bg-violet-50 text-violet-700 ring-1 ring-violet-200 dark:bg-violet-950/40 dark:text-violet-300 dark:ring-violet-900',
  },
]

const DEFAULT_TAG_TONE =
  'bg-slate-100 text-slate-600 ring-1 ring-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:ring-slate-700'

const tagTone = (tag) =>
  TAG_TONES.find((tone) => String(tag).startsWith(tone.prefix))?.className ?? DEFAULT_TAG_TONE

/* Fallback for an API response cached before migration 022 (no `tags`): build
   the same labels from the numeric fields so the card never looks empty. */
function suggestionTags(item) {
  if (item.tags?.length) return item.tags

  const tags = []
  if (item.suggestion_type === 'yellow_alert') {
    tags.push('Cảnh báo vàng')
    if (item.transfer_urgency === 'CRITICAL') tags.push('Khẩn cấp')
    if (item.supply_mode === 'central_warehouse') tags.push('Kho trung tâm')
    if (item.supply_mode === 'import_required') tags.push('Cần nhập thêm')
    if (item.demand_category_to === 'HIGH') {
      tags.push(`Bán rất chạy tại ${item.to_store_code || 'kho nhận'}`)
    }
    if (item.demand_category_from === 'LOW') {
      tags.push(`Bán chậm tại ${item.from_store_code || 'kho gửi'}`)
    }
    return tags
  }

  if (item.transfer_urgency === 'CRITICAL') tags.push('Khẩn cấp')
  else if (item.transfer_urgency === 'WARNING') tags.push('Cảnh báo')

  const target = item.target_days || 14
  if (item.from_days_cover >= target * 2) tags.push('Tồn kho cao')

  if (item.demand_category_to === 'HIGH') {
    tags.push(`Bán rất chạy tại ${item.to_store_code || 'kho nhận'}`)
  }
  if (item.demand_category_from === 'LOW') {
    tags.push(`Bán chậm tại ${item.from_store_code || 'kho gửi'}`)
  }
  return tags
}

/* Backend resolves the unit from the product name/category; this is only a
   safety net for an old API response that omits it. */
const FALLBACK_UNIT = 'sản phẩm'

function CardSkeleton() {
  return (
    <div className="card animate-pulse space-y-3 p-4">
      <div className="h-4 w-1/3 rounded bg-slate-100 dark:bg-slate-800" />
      <div className="h-3 w-2/3 rounded bg-slate-100 dark:bg-slate-800" />
      <div className="h-12 rounded bg-slate-100 dark:bg-slate-800" />
    </div>
  )
}

/* One badge per insight the backend returned. The full sentence explaining the
   pair is still available as a native tooltip so a reader who wants detail can
   hover, without the card repeating a whole paragraph every time. */
function SuggestionTags({ tags, reason }) {
  if (!tags.length) {
    return (
      <span className="inline-flex items-center rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 ring-1 ring-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:ring-slate-700">
        Tồn kho cân bằng
      </span>
    )
  }

  return (
    <div className="flex flex-wrap items-center gap-1.5" title={reason || undefined}>
      {tags.map((tag) => (
        <span
          key={tag}
          className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${tagTone(tag)}`}
        >
          {tag}
        </span>
      ))}
    </div>
  )
}

/**
 * Tab "Gợi ý từ AI": so sánh nhu cầu dự báo (Prophet) với tồn kho thật để
 * chỉ ra cặp cửa hàng dư → thiếu. Toàn bộ con số do
 * `sp_Transfer_SuggestAI` tính; component chỉ hiển thị và chuyển yêu cầu
 * sang form tạo yêu cầu có sẵn.
 */
export default function AISuggestionsPanel({
  canManage,
  onCreate,
  onCreateManual,
  productFilter = null,
  productsReady = true,
  onClearProductFilter,
}) {
  const [targetDays, setTargetDays] = useState(14)
  const [suggestions, setSuggestions] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  const filterId = productFilter?.id ?? null
  const hasFilter = Boolean(productFilter)
  const filterUnresolved = hasFilter && filterId == null && productsReady
  const filterLabel = productFilter?.label ?? ''

  /* A product filter widens the request: the endpoint has no product
     parameter, so fetch a large page and narrow it down here. */
  const limit = filterId != null ? 200 : 20

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError('')

    api
      .get('/transfers/suggestions', {
        params: { target_days: targetDays, limit, model_name: 'prophet' },
      })
      .then((response) => {
        if (!cancelled) setSuggestions(response.data || [])
      })
      .catch((requestError) => {
        if (!cancelled) {
          setError(getErrorMessage(requestError, 'Không tải được gợi ý điều chuyển.'))
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [targetDays, reloadKey, limit])

  const visible =
    filterId != null
      ? suggestions.filter((item) => Number(item.product_id) === Number(filterId))
      : filterUnresolved
        ? []
        : suggestions

  const yellowCount = visible.filter((item) => item.suggestion_type === 'yellow_alert').length

  return (
    <div className="space-y-4">
      <div className="card p-4">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-start gap-3">
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-100 text-brand-700 dark:bg-brand-900/50 dark:text-brand-300">
              <Icon name="sparkles" className="h-5 w-5" />
            </span>
            <div>
              <h2 className="font-semibold text-slate-900 dark:text-white">
                Gợi ý điều chuyển từ dự báo Prophet
              </h2>
              <p className="mt-0.5 max-w-3xl text-sm text-slate-500 dark:text-slate-400">
                Khả năng đáp ứng là số ngày tồn kho còn đủ bán theo mức bán ra dự báo. Cửa hàng có
                khả năng đáp ứng dài hơn mức phục vụ mục tiêu được xem là dư, ngắn hơn là thiếu. Hệ
                thống ghép cặp dư → thiếu và lấy phần nhỏ hơn làm số lượng gợi ý. Cặp mà nơi nhận
                bán rất chạy còn nơi gửi bán rất chậm được đẩy lên mức khẩn cấp để tối ưu doanh thu.
                Ngoài ra, mọi sản phẩm đang có cảnh báo vàng (sắp hết hạn) đều được gợi ý điều chuyển
                từ cửa hàng dư, kho trung tâm hoặc nhập thêm.
              </p>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-2">
            <label htmlFor="target_days" className="text-xs font-medium text-slate-500 dark:text-slate-400">
              Mức phục vụ mục tiêu
            </label>
            <select
              id="target_days"
              value={targetDays}
              onChange={(event) => setTargetDays(Number(event.target.value))}
              className="input w-auto min-w-[110px]"
            >
              {TARGET_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => setReloadKey((key) => key + 1)}
              className="btn-secondary px-3"
              aria-label="Tải lại gợi ý"
            >
              <Icon name="refresh" className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>
      </div>

      {hasFilter && (
        <div className="flex flex-col gap-2 rounded-xl border border-brand-200 bg-brand-50/80 px-4 py-2.5 text-sm dark:border-brand-900/60 dark:bg-brand-950/30 sm:flex-row sm:items-center sm:justify-between">
          <p className="flex flex-wrap items-center gap-1.5 text-brand-800 dark:text-brand-200">
            <Icon name="filter" className="h-4 w-4 shrink-0" />
            <span>Đang lọc gợi ý cho sản phẩm:</span>
            <strong className="font-semibold">{filterLabel}</strong>
            {productFilter.code && productFilter.code !== filterLabel && (
              <span className="font-mono text-xs text-brand-600/80 dark:text-brand-300/80">
                ({productFilter.code})
              </span>
            )}
            {productFilter.categoryName && (
              <>
                <span className="text-brand-400 dark:text-brand-500">-</span>
                <span>{productFilter.categoryName}</span>
              </>
            )}
            {productFilter.storeName && (
              <>
                <span className="text-brand-400 dark:text-brand-500">-</span>
                <span>{productFilter.storeName}</span>
              </>
            )}
          </p>
          <button
            type="button"
            onClick={onClearProductFilter}
            className="btn-secondary inline-flex w-fit items-center gap-1.5 px-3 py-1.5 text-xs"
          >
            <Icon name="close" className="h-3.5 w-3.5" />
            Xóa bộ lọc
          </button>
        </div>
      )}

      {error ? (
        <div className="card flex flex-col items-center gap-3 px-6 py-16 text-center">
          <span className="flex h-12 w-12 items-center justify-center rounded-full bg-red-50 text-red-600 dark:bg-red-950/50 dark:text-red-400">
            <Icon name="warning" className="h-6 w-6" />
          </span>
          <div>
            <p className="font-semibold text-slate-900 dark:text-white">Không tải được gợi ý</p>
            <p className="mt-1 max-w-md text-sm text-slate-500 dark:text-slate-400">{error}</p>
          </div>
          <button type="button" onClick={() => setReloadKey((key) => key + 1)} className="btn-secondary mt-1">
            <Icon name="refresh" className="h-4 w-4" />
            Thử lại
          </button>
        </div>
      ) : loading ? (
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {Array.from({ length: 4 }).map((_, index) => (
            <CardSkeleton key={index} />
          ))}
        </div>
      ) : visible.length === 0 ? (
        <div className="card flex flex-col items-center gap-3 px-6 py-16 text-center">
          <span className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-100 text-slate-400 dark:bg-slate-800 dark:text-slate-500">
            <Icon name={filterUnresolved ? 'warning' : 'transfer'} className="h-6 w-6" />
          </span>
          <div>
            <p className="font-semibold text-slate-700 dark:text-slate-200">
              {filterUnresolved
                ? 'Không tìm thấy sản phẩm cần lọc'
                : hasFilter
                  ? 'Sản phẩm này chưa có gợi ý tự động.'
                  : 'Chưa có cặp nào cần điều chuyển'}
            </p>
            <p className="mt-1 max-w-md text-sm text-slate-500 dark:text-slate-400">
              {filterUnresolved
                ? `Không có sản phẩm nào khớp với "${filterLabel}". Kiểm tra lại mã sản phẩm hoặc xóa bộ lọc.`
                : hasFilter
                  ? 'Bạn có thể tạo yêu cầu điều chuyển thủ công.'
                  : `Với mức phục vụ ${targetDays} ngày, không có cửa hàng nào vừa dư vừa thiếu cùng một sản phẩm. Thử tăng mức phục vụ mục tiêu để thấy thêm gợi ý.`}
            </p>
          </div>
          {hasFilter && (
            <div className="mt-1 flex flex-wrap items-center justify-center gap-2">
              {!filterUnresolved && onCreateManual && (
                <button
                  type="button"
                  onClick={onCreateManual}
                  className="btn-primary inline-flex items-center gap-1.5"
                >
                  <Icon name="plus" className="h-4 w-4" />
                  Tạo yêu cầu
                </button>
              )}
              <button
                type="button"
                onClick={onClearProductFilter}
                className="btn-secondary inline-flex items-center gap-1.5"
              >
                <Icon name="close" className="h-4 w-4" />
                Xóa bộ lọc
              </button>
            </div>
          )}
        </div>
      ) : (
        <>
          <div className="flex flex-col gap-2 text-sm text-slate-500 dark:text-slate-400 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-2">
              <span>
                <span className="font-semibold text-slate-800 dark:text-slate-100">
                  {visible.length}
                </span>{' '}
                gợi ý
              </span>
              {['CRITICAL', 'WARNING', 'NORMAL'].map((code) => {
                const count = visible.filter(
                  (item) => (item.transfer_urgency || 'NORMAL') === code,
                ).length
                if (!count) return null
                const meta = URGENCY_META[code]
                return (
                  <span
                    key={code}
                    className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-xs font-medium ${meta.badge}`}
                  >
                    <span className={`h-1.5 w-1.5 rounded-full ${meta.dot}`} />
                    {count} {meta.label.toLowerCase()}
                  </span>
                )
              })}
              {yellowCount > 0 && (
                <span className="inline-flex items-center rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-700 ring-1 ring-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:ring-amber-900">
                  {yellowCount} cảnh báo vàng
                </span>
              )}
            </div>
            <p className="hidden sm:block">
              Cặp dư → thiếu xếp trước, sau đó là gợi ý cảnh báo vàng
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            {visible.map((item) => {
              const unit = item.unit || FALLBACK_UNIT
              const tags = suggestionTags(item)
              const isYellow = item.suggestion_type === 'yellow_alert'
              const importOnly =
                isYellow &&
                (item.supply_mode === 'import_required' ||
                  Number(item.from_store_id) === Number(item.to_store_id))
              const key = `${item.product_id}-${item.suggestion_type || 'base'}-${item.from_store_id}-${item.to_store_id}`
              return (
                <div key={key} className="card flex flex-col p-4">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="font-semibold text-slate-900 dark:text-white">{item.product_name}</p>
                        <span className="font-mono text-xs text-slate-400 dark:text-slate-500">
                          {item.product_code}
                        </span>
                      </div>
                      <div className="mt-1.5 flex flex-wrap items-center gap-1.5 text-sm text-slate-600 dark:text-slate-300">
                        {importOnly ? (
                          <span className="font-medium text-slate-800 dark:text-slate-100">
                            Cần nhập thêm cho {item.to_store_name}
                          </span>
                        ) : (
                          <>
                            <span className="font-medium text-slate-800 dark:text-slate-100">
                              {item.from_store_name}
                            </span>
                            <Icon name="chevronRight" className="h-3.5 w-3.5 text-slate-400" />
                            <span className="font-medium text-slate-800 dark:text-slate-100">
                              {item.to_store_name}
                            </span>
                          </>
                        )}
                        {item.distance_km != null && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                            <Icon name="pin" className="h-3 w-3" />
                            Khoảng cách: {formatNumber(item.distance_km)} km
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        {importOnly ? 'Cần nhập' : 'Nên chuyển'}
                      </p>
                      <p className="text-lg font-bold tabular-nums text-brand-700 dark:text-brand-300">
                        {formatNumber(Math.round(item.suggested_qty))}{' '}
                        <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
                          {unit}
                        </span>
                      </p>
                    </div>
                  </div>

                  <div className="mt-3">
                    <SuggestionTags tags={tags} reason={item.reason} />
                  </div>

                  {importOnly ? (
                    <div className="mt-3 rounded-lg border border-brand-100 bg-brand-50/70 px-3 py-2 text-xs dark:border-brand-900/50 dark:bg-brand-950/30">
                      <p className="truncate text-slate-500 dark:text-slate-400">
                        Kho nhận · {item.to_store_name}
                      </p>
                      <p className="mt-0.5 font-semibold tabular-nums text-brand-700 dark:text-brand-300">
                        Cần nhập thêm: {formatNumber(Math.round(item.suggested_qty))} {unit}
                      </p>
                    </div>
                  ) : (
                    <div className="mt-3 grid grid-cols-1 gap-2 text-xs sm:grid-cols-2">
                      <div className="rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 dark:border-slate-800 dark:bg-slate-800/60">
                        <p className="truncate text-slate-500 dark:text-slate-400">
                          Kho gửi · {item.from_store_name}
                        </p>
                        <p className="mt-0.5 font-semibold tabular-nums text-slate-600 dark:text-slate-300">
                          Có thể xuất: {formatNumber(Math.round(item.surplus_qty))} {unit}
                        </p>
                      </div>
                      <div className="rounded-lg border border-brand-100 bg-brand-50/70 px-3 py-2 dark:border-brand-900/50 dark:bg-brand-950/30">
                        <p className="truncate text-slate-500 dark:text-slate-400">
                          Kho nhận · {item.to_store_name}
                        </p>
                        <p className="mt-0.5 font-semibold tabular-nums text-brand-700 dark:text-brand-300">
                          Cần nhập: {formatNumber(Math.round(item.shortage_qty))} {unit}
                        </p>
                      </div>
                    </div>
                  )}

                  {canManage && (
                    <div className="mt-3 flex justify-end">
                      <button
                        type="button"
                        onClick={() => onCreate(item)}
                        className="btn-primary px-3 py-1.5 text-xs"
                      >
                        <Icon name="plus" className="h-3.5 w-3.5" />
                        Tạo yêu cầu
                      </button>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </>
      )}
    </div>
  )
}
