import { useEffect, useState } from 'react'

import Icon from './Icon.jsx'
import api from '../../services/api.js'

/*
 * Cross-page filter banner: pages navigated to with product_id / category_id /
 * store_id show what is being filtered and offer one clear action. The lookup
 * lists are small reference tables and are fetched once for the whole app.
 */
let labelsPromise = null

function loadLabelLists() {
  if (!labelsPromise) {
    labelsPromise = Promise.all([
      api.get('/products', { params: { page_size: 100 } }).then((res) => res.data.items || []),
      api.get('/stores', { params: { page_size: 100 } }).then((res) => res.data.items || []),
      api.get('/categories', { params: { page_size: 100 } }).then((res) => res.data.items || []),
    ])
      .then(([products, stores, categories]) => ({ products, stores, categories }))
      .catch(() => {
        labelsPromise = null
        return { products: [], stores: [], categories: [] }
      })
  }
  return labelsPromise
}

export default function QueryFilterBanner({
  prefix = 'Đang lọc theo:',
  productId,
  categoryId,
  storeId,
  productLabel,
  categoryLabel,
  storeLabel,
  onClear,
  className = '',
}) {
  const [lists, setLists] = useState({ products: [], stores: [], categories: [] })

  const hasProduct = Boolean(productLabel) || (productId != null && String(productId) !== '')
  const hasCategory = Boolean(categoryLabel) || (categoryId != null && String(categoryId) !== '')
  const hasStore = Boolean(storeLabel) || (storeId != null && String(storeId) !== '')
  const active = hasProduct || hasCategory || hasStore

  useEffect(() => {
    if (!active) return undefined
    let cancelled = false
    loadLabelLists().then((data) => {
      if (!cancelled) setLists(data)
    })
    return () => {
      cancelled = true
    }
  }, [active])

  if (!active) return null

  const resolve = (items, keyField, nameField, rawId, explicitLabel, fallbackPrefix) => {
    if (explicitLabel) return explicitLabel
    if (rawId == null || String(rawId) === '') return ''
    const found = items.find((item) => String(item[keyField]) === String(rawId))
    return found?.[nameField] || `${fallbackPrefix} #${rawId}`
  }

  const product = resolve(lists.products, 'product_id', 'product_name', productId, productLabel, 'sản phẩm')
  const category = resolve(lists.categories, 'category_id', 'category_name', categoryId, categoryLabel, 'danh mục')
  const store = resolve(lists.stores, 'store_id', 'store_name', storeId, storeLabel, 'cửa hàng')
  const parts = [product, category, store].filter(Boolean)

  return (
    <div
      className={[
        'flex flex-col gap-2 rounded-xl border border-brand-200 bg-brand-50/80 px-4 py-2.5 text-sm dark:border-brand-900/60 dark:bg-brand-950/30 sm:flex-row sm:items-center sm:justify-between',
        className,
      ].join(' ')}
    >
      <p className="flex flex-wrap items-center gap-1.5 text-brand-800 dark:text-brand-200">
        <Icon name="filter" className="h-4 w-4 shrink-0" />
        <span>{prefix}</span>
        <strong className="font-semibold">{parts.join(' - ')}</strong>
      </p>
      {onClear && (
        <button
          type="button"
          onClick={onClear}
          className="btn-secondary inline-flex w-fit items-center gap-1.5 px-3 py-1.5 text-xs"
        >
          <Icon name="close" className="h-3.5 w-3.5" />
          Xóa bộ lọc
        </button>
      )}
    </div>
  )
}
