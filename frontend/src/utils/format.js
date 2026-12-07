/** Shared formatting helpers. */

const currencyFormatter = new Intl.NumberFormat('vi-VN', {
  maximumFractionDigits: 0,
})

const compactNumberFormatter = new Intl.NumberFormat('vi-VN', {
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
})

/* Custom compact units: Intl `notation: 'compact'` for vi-VN returns
   "1,42 T" / "842 Tr", which is not Vietnamese prose. Spell the units out. */
const COMPACT_UNITS = [
  { threshold: 1e12, divisor: 1e12, suffix: 'nghìn tỷ' },
  { threshold: 1e9, divisor: 1e9, suffix: 'tỷ' },
  { threshold: 1e6, divisor: 1e6, suffix: 'triệu' },
  { threshold: 1e3, divisor: 1e3, suffix: 'nghìn' },
]

const numberFormatter = new Intl.NumberFormat('vi-VN', {
  maximumFractionDigits: 1,
})

/**
 * Full Vietnamese dong amount, e.g. 1420000000 -> "1.420.000.000 đ".
 * Thousands are separated with a dot, the unit stays at the end.
 */
export function formatCurrency(value) {
  const number = Number(value)
  return Number.isFinite(number) ? `${currencyFormatter.format(number)} đ` : '—'
}

/**
 * Short but accurate amount for tight spaces, e.g.
 *   1420000000 -> "1,42 tỷ đ"
 *   842000000  -> "842 triệu đ"
 * Keeps up to two decimals instead of rounding to "1,4 tỷ".
 */
export function formatCompactCurrency(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '—'

  const absolute = Math.abs(number)
  const unit = COMPACT_UNITS.find((item) => absolute >= item.threshold)
  if (!unit) return `${compactNumberFormatter.format(number)} đ`

  const scaled = number / unit.divisor
  return `${compactNumberFormatter.format(scaled)} ${unit.suffix} đ`
}

export function formatNumber(value, options) {
  const number = Number(value)
  if (!Number.isFinite(number)) return '—'
  if (options && typeof options === 'object') {
    return new Intl.NumberFormat('vi-VN', options).format(number)
  }
  const maxDigits = typeof options === 'number' ? options : 1
  return new Intl.NumberFormat('vi-VN', { maximumFractionDigits: maxDigits }).format(number)
}

export function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? '—' : date.toLocaleDateString('vi-VN')
}

/**
 * Date plus 24-hour time, e.g. "19/11/2026 14:32".
 *
 * Hand-built instead of `toLocaleString('vi-VN')` so the account table shows
 * the exact dd/mm/yyyy HH:mm the spec asks for, independent of browser locale
 * settings that would otherwise render "14:32:11" or "2:32 PM".
 */
export function formatDateTime(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'

  const pad = (part) => String(part).padStart(2, '0')
  return (
    `${pad(date.getDate())}/${pad(date.getMonth() + 1)}/${date.getFullYear()} ` +
    `${pad(date.getHours())}:${pad(date.getMinutes())}`
  )
}

/* Safety net for the ASCII messages thrown by the transfer procedures. The
   transfer router already translates them, but a stale backend (or another
   endpoint reusing the same procedure) must not show English text inside a
   Vietnamese dialog. Keys are lowercase, without the trailing dot. */
const SERVER_MESSAGE_VI = {
  'the source store does not have enough stock for this transfer':
    'Không đủ số lượng tồn kho tại cửa hàng gửi để thực hiện điều chuyển. Vui lòng kiểm tra lại số lượng tồn thực tế.',
  'the source store does not have enough stock any more':
    'Không đủ số lượng tồn kho tại cửa hàng gửi để hoàn tất điều chuyển. Vui lòng kiểm tra lại số lượng tồn thực tế.',
  'the source batch does not have enough quantity':
    'Lô hàng nguồn không còn đủ số lượng để điều chuyển. Vui lòng chọn lô khác hoặc kiểm tra lại tồn kho.',
  'the source batch for this transfer no longer exists':
    'Lô hàng nguồn của yêu cầu này không còn tồn tại. Vui lòng kiểm tra lại tồn kho.',
}

function translateServerMessage(text) {
  const key = text.trim().replace(/\.$/, '').toLowerCase()
  return SERVER_MESSAGE_VI[key] ?? text
}

/**
 * FastAPI returns `detail` either as a string or, for validation errors,
 * as a list of `{ loc, msg }` objects. Normalise both into one sentence
 * the UI can show without leaking a raw object.
 */
export function getErrorMessage(error, fallback = 'Đã có lỗi xảy ra. Vui lòng thử lại.') {
  const detail = error?.response?.data?.detail

  if (typeof detail === 'string') return translateServerMessage(detail)

  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const field = Array.isArray(item?.loc) ? item.loc.at(-1) : null
        return field ? `${field}: ${item.msg}` : item?.msg
      })
      .filter(Boolean)
      .join('; ')
  }

  if (error?.code === 'ECONNABORTED') return 'Máy chủ phản hồi quá lâu. Vui lòng thử lại.'
  if (!error?.response) return 'Không kết nối được tới máy chủ. Vui lòng thử lại sau.'

  return fallback
}
