import { useEffect, useMemo, useState } from 'react'

import Field from '../common/Field.jsx'
import Icon from '../common/Icon.jsx'
import Modal from '../common/Modal.jsx'
import Spinner from '../common/Spinner.jsx'
import api from '../../services/api.js'
import { formatCurrency, formatNumber, getErrorMessage } from '../../utils/format.js'

const PAYMENT_METHODS = [
  { value: '', label: 'Chưa chọn' },
  { value: 'cash', label: 'Tiền mặt' },
  { value: 'card', label: 'Thẻ' },
  { value: 'transfer', label: 'Chuyển khoản' },
  { value: 'ewallet', label: 'Ví điện tử' },
  { value: 'other', label: 'Khác' },
]

/* Vietnamese search should match both "Sữa" and "sua", same rule as the
   top-selling page. */
function normalizeText(value) {
  return String(value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase()
}

/**
 * Line total, mirroring `order_items.line_total`, which the database computes
 * as `quantity * unit_price * (1 - discount_percent / 100)`.
 *
 * Keeping the same formula here means the number in the dialog is the number
 * the server stores - the dialog never shows a total the invoice will not.
 */
function lineTotal(line) {
  const quantity = Number(line.quantity) || 0
  const price = Number(line.unit_price) || 0
  const discount = Number(line.discount_percent) || 0
  return quantity * price * (1 - discount / 100)
}

const EMPTY_LINE = {
  quantity: 1,
  discount_percent: 0,
}

export default function OrderFormModal({ open, onClose, onCreated, defaultStoreId = '' }) {
  const [stores, setStores] = useState([])
  const [products, setProducts] = useState([])
  const [optionsLoading, setOptionsLoading] = useState(false)

  const [storeId, setStoreId] = useState(defaultStoreId)
  const [customerName, setCustomerName] = useState('')
  const [paymentMethod, setPaymentMethod] = useState('')
  const [note, setNote] = useState('')

  const [query, setQuery] = useState('')
  const [showMatches, setShowMatches] = useState(false)
  const [lines, setLines] = useState([])

  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  /* Reset on every open so a cancelled order never leaks into the next one. */
  useEffect(() => {
    if (!open) return
    setStoreId(defaultStoreId)
    setCustomerName('')
    setPaymentMethod('')
    setNote('')
    setQuery('')
    setShowMatches(false)
    setLines([])
    setError('')
  }, [open, defaultStoreId])

  /* Store and product lists are small (10 and 50 rows) so both load once per
     open instead of being searched on the server per keystroke. */
  useEffect(() => {
    if (!open) return undefined
    let cancelled = false
    setOptionsLoading(true)

    Promise.all([
      api.get('/stores', { params: { page_size: 100 } }),
      api.get('/products', { params: { page_size: 100 } }),
    ])
      .then(([storesRes, productsRes]) => {
        if (cancelled) return
        setStores(storesRes.data.items || [])
        setProducts(productsRes.data.items || [])
      })
      .catch((err) => {
        if (!cancelled) setError(getErrorMessage(err, 'Không tải được danh sách cửa hàng và sản phẩm.'))
      })
      .finally(() => {
        if (!cancelled) setOptionsLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [open])

  const activeProducts = useMemo(
    () => products.filter((product) => product.is_active !== false),
    [products],
  )

  const matches = useMemo(() => {
    const needle = normalizeText(query.trim())
    const pool = needle
      ? activeProducts.filter((product) => {
          const haystack = normalizeText(
            `${product.product_name} ${product.product_code} ${product.unit || ''}`,
          )
          return haystack.includes(needle)
        })
      : activeProducts
    return pool.slice(0, 8)
  }, [activeProducts, query])

  const grandTotal = lines.reduce((sum, line) => sum + lineTotal(line), 0)
  const totalQuantity = lines.reduce((sum, line) => sum + (Number(line.quantity) || 0), 0)

  const addProduct = (product) => {
    setLines((previous) => {
      /* The table has UNIQUE (order_id, product_id), so picking the same
         product twice merges into one line instead of failing with 409. */
      const existing = previous.find((line) => line.product_id === product.product_id)
      if (existing) {
        return previous.map((line) =>
          line.product_id === product.product_id
            ? { ...line, quantity: Number(line.quantity) + 1 }
            : line,
        )
      }
      return [
        ...previous,
        {
          ...EMPTY_LINE,
          product_id: product.product_id,
          product_code: product.product_code,
          product_name: product.product_name,
          unit: product.unit,
          unit_price: Number(product.selling_price) || 0,
          unit_cost: product.unit_cost ?? null,
        },
      ]
    })
    setQuery('')
    setShowMatches(false)
    setError('')
  }

  const updateLine = (productId, field, value) => {
    setLines((previous) =>
      previous.map((line) =>
        line.product_id === productId ? { ...line, [field]: value } : line,
      ),
    )
  }

  const removeLine = (productId) => {
    setLines((previous) => previous.filter((line) => line.product_id !== productId))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!storeId) {
      setError('Vui lòng chọn cửa hàng.')
      return
    }
    if (lines.length === 0) {
      setError('Vui lòng chọn ít nhất một sản phẩm.')
      return
    }
    const badQuantity = lines.find((line) => !(Number(line.quantity) > 0))
    if (badQuantity) {
      setError(`Số lượng của "${badQuantity.product_name}" phải lớn hơn 0.`)
      return
    }
    const badPrice = lines.find((line) => Number(line.unit_price) < 0)
    if (badPrice) {
      setError(`Đơn giá của "${badPrice.product_name}" không hợp lệ.`)
      return
    }
    const badDiscount = lines.find(
      (line) => Number(line.discount_percent) < 0 || Number(line.discount_percent) > 100,
    )
    if (badDiscount) {
      setError(`Giảm giá của "${badDiscount.product_name}" phải nằm trong khoảng 0–100%.`)
      return
    }

    const payload = {
      store_id: Number(storeId),
      order_type: 'sale',
      status: 'pending',
      customer_name: customerName.trim() || null,
      payment_method: paymentMethod || null,
      note: note.trim() || null,
      items: lines.map((line) => ({
        product_id: line.product_id,
        quantity: Number(line.quantity),
        unit_price: Number(line.unit_price),
        unit_cost: line.unit_cost === null ? null : Number(line.unit_cost),
        discount_percent: Number(line.discount_percent) || 0,
      })),
    }

    setSaving(true)
    try {
      const response = await api.post('/orders', payload)
      onCreated?.(response.data)
    } catch (err) {
      setError(getErrorMessage(err, 'Không tạo được đơn hàng. Vui lòng thử lại.'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      open={open}
      onClose={onClose}
      size="xl"
      title="Tạo đơn hàng mới"
      description="Đơn bán hàng được lưu ở trạng thái Chờ xử lý và có thể xác nhận hoàn thành sau."
      footer={
        <div className="flex w-full flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="text-sm">
            <p className="text-slate-500 dark:text-slate-400">
              Tổng thanh toán
              <span className="ml-2 text-xs text-slate-400 dark:text-slate-500">
                ({lines.length} mặt hàng · {formatNumber(totalQuantity)} đơn vị)
              </span>
            </p>
            <p className="text-lg font-bold tabular-nums text-slate-900 dark:text-white">
              {formatCurrency(grandTotal)}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button type="button" onClick={onClose} className="btn-secondary" disabled={saving}>
              Huỷ
            </button>
            <button
              type="submit"
              form="order-create-form"
              className="btn-primary"
              disabled={saving}
            >
              {saving ? <Spinner label="" /> : <Icon name="check" className="h-4 w-4" />}
              Lưu đơn hàng
            </button>
          </div>
        </div>
      }
    >
      <form id="order-create-form" onSubmit={handleSubmit} noValidate className="space-y-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Cửa hàng" htmlFor="order-store" required>
            <select
              id="order-store"
              value={storeId}
              onChange={(event) => setStoreId(event.target.value)}
              className="input"
              disabled={optionsLoading}
            >
              <option value="">{optionsLoading ? 'Đang tải…' : 'Chọn cửa hàng'}</option>
              {stores.map((store) => (
                <option key={store.store_id} value={store.store_id}>
                  {store.store_name}
                </option>
              ))}
            </select>
          </Field>

          <Field label="Tên khách hàng" htmlFor="order-customer" hint="Không bắt buộc — để trống nếu khách lẻ.">
            <input
              id="order-customer"
              type="text"
              value={customerName}
              onChange={(event) => setCustomerName(event.target.value)}
              maxLength={150}
              placeholder="Ví dụ: Nguyễn Văn A"
              className="input"
            />
          </Field>

          <Field label="Phương thức thanh toán" htmlFor="order-payment">
            <select
              id="order-payment"
              value={paymentMethod}
              onChange={(event) => setPaymentMethod(event.target.value)}
              className="input"
            >
              {PAYMENT_METHODS.map((method) => (
                <option key={method.value || 'none'} value={method.value}>
                  {method.label}
                </option>
              ))}
            </select>
          </Field>

          <Field label="Ghi chú" htmlFor="order-note">
            <input
              id="order-note"
              type="text"
              value={note}
              onChange={(event) => setNote(event.target.value)}
              maxLength={2000}
              placeholder="Ghi chú cho đơn hàng (nếu có)"
              className="input"
            />
          </Field>
        </div>

        <div>
          <label htmlFor="order-product-search" className="label">
            Sản phẩm<span className="ml-0.5 text-red-500">*</span>
          </label>
          <div className="relative">
            <Icon
              name="search"
              className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              id="order-product-search"
              type="search"
              value={query}
              onChange={(event) => {
                setQuery(event.target.value)
                setShowMatches(true)
              }}
              onFocus={() => setShowMatches(true)}
              onBlur={() => setShowMatches(false)}
              onKeyDown={(event) => {
                if (event.key === 'Enter') {
                  event.preventDefault()
                  if (matches.length > 0) addProduct(matches[0])
                }
                if (event.key === 'Escape') setShowMatches(false)
              }}
              placeholder="Tìm theo tên hoặc mã sản phẩm rồi bấm để thêm..."
              className="input pl-10"
              autoComplete="off"
            />

            {showMatches && (
              <ul
                className="absolute z-20 mt-1 max-h-64 w-full overflow-auto rounded-xl border border-slate-200 bg-white py-1 shadow-lg dark:border-slate-700 dark:bg-slate-900"
                role="listbox"
                aria-label="Danh sách sản phẩm"
              >
                {matches.length === 0 ? (
                  <li className="px-3 py-2 text-sm text-slate-500 dark:text-slate-400">
                    Không tìm thấy sản phẩm phù hợp.
                  </li>
                ) : (
                  matches.map((product) => (
                    <li key={product.product_id}>
                      <button
                        type="button"
                        /* mousedown fires before the input's blur, so the
                           click is not lost when the list closes. */
                        onMouseDown={(event) => {
                          event.preventDefault()
                          addProduct(product)
                        }}
                        className="flex w-full items-center justify-between gap-3 px-3 py-2 text-left text-sm hover:bg-slate-50 dark:hover:bg-slate-800"
                        role="option"
                        aria-selected="false"
                      >
                        <span className="min-w-0">
                          <span className="block truncate font-medium text-slate-800 dark:text-slate-100">
                            {product.product_name}
                          </span>
                          <span className="block truncate text-xs text-slate-400 dark:text-slate-500">
                            {product.product_code} · {product.unit}
                          </span>
                        </span>
                        <span className="shrink-0 text-xs tabular-nums text-slate-500 dark:text-slate-400">
                          {formatCurrency(product.selling_price)}
                        </span>
                      </button>
                    </li>
                  ))
                )}
              </ul>
            )}
          </div>
        </div>

        <div className="overflow-hidden rounded-xl border border-slate-200 dark:border-slate-800">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50/70 text-xs uppercase tracking-wide text-slate-500 dark:border-slate-800 dark:bg-slate-800/50 dark:text-slate-400">
                  <th className="px-3 py-2.5 font-semibold">Sản phẩm</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Đơn giá</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Số lượng</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Giảm giá (%)</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Thành tiền</th>
                  <th className="px-3 py-2.5" />
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {lines.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-4 py-10 text-center text-sm text-slate-500 dark:text-slate-400">
                      Chưa có sản phẩm nào. Dùng ô tìm kiếm ở trên để thêm mặt hàng vào đơn.
                    </td>
                  </tr>
                ) : (
                  lines.map((line) => (
                    <tr key={line.product_id}>
                      <td className="px-3 py-2.5">
                        <p className="font-medium text-slate-900 dark:text-white">{line.product_name}</p>
                        <p className="font-mono text-xs text-slate-400 dark:text-slate-500">
                          {line.product_code} · {line.unit}
                        </p>
                      </td>
                      <td className="px-3 py-2.5 text-right">
                        <input
                          type="number"
                          min="0"
                          step="1"
                          value={line.unit_price}
                          onChange={(event) => updateLine(line.product_id, 'unit_price', event.target.value)}
                          className="input w-28 py-1.5 text-right tabular-nums"
                          aria-label={`Đơn giá của ${line.product_name}`}
                        />
                      </td>
                      <td className="px-3 py-2.5 text-right">
                        <input
                          type="number"
                          min="0"
                          step="any"
                          value={line.quantity}
                          onChange={(event) => updateLine(line.product_id, 'quantity', event.target.value)}
                          className="input w-24 py-1.5 text-right tabular-nums"
                          aria-label={`Số lượng của ${line.product_name}`}
                        />
                      </td>
                      <td className="px-3 py-2.5 text-right">
                        <input
                          type="number"
                          min="0"
                          max="100"
                          step="1"
                          value={line.discount_percent}
                          onChange={(event) => updateLine(line.product_id, 'discount_percent', event.target.value)}
                          className="input w-20 py-1.5 text-right tabular-nums"
                          aria-label={`Giảm giá của ${line.product_name}`}
                        />
                      </td>
                      <td className="px-3 py-2.5 text-right font-medium tabular-nums text-slate-900 dark:text-white">
                        {formatCurrency(lineTotal(line))}
                      </td>
                      <td className="px-3 py-2.5 text-right">
                        <button
                          type="button"
                          onClick={() => removeLine(line.product_id)}
                          className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/40 dark:hover:text-red-400"
                          aria-label={`Bỏ ${line.product_name} khỏi đơn`}
                        >
                          <Icon name="trash" className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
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
