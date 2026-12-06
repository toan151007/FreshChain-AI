import { useEffect, useState } from 'react'

import Icon from './Icon.jsx'
import api from '../../services/api.js'

/*
 * One store list for the whole app. Every page that filters by branch uses
 * this component, so the options, the placeholder text and the styling stay
 * identical. The HTTP request is shared at module level: switching between
 * Dashboard / Reports / Forecasts does not fetch the same 10 stores again.
 */
let storesPromise = null

function loadStores() {
  if (!storesPromise) {
    storesPromise = api
      .get('/stores', { params: { page_size: 100 } })
      .then((response) => response.data.items || [])
      .catch(() => {
        /* A failed lookup only leaves the dropdown empty; pages keep working
           for the whole chain. The next mount retries. */
        storesPromise = null
        return []
      })
  }
  return storesPromise
}

/**
 * Dropdown "Tất cả cửa hàng" + one option per store.
 *
 * `value` is the select value as a string ('' = whole chain), matching the
 * `useState('')` the pages already keep. `onChange` receives that string, not
 * the DOM event, so callers can pass `setStoreId` directly.
 *
 * `stores` is optional: pages that already loaded the list (to print store
 * names in a table) can pass it in and avoid a second request.
 */
export default function StoreFilter({
  value = '',
  onChange,
  stores,
  id = 'store-filter',
  allLabel = 'Tất cả cửa hàng',
  className = '',
  minWidthClass = 'min-w-[190px]',
  disabled = false,
}) {
  const [options, setOptions] = useState(() => stores || [])

  useEffect(() => {
    if (stores) {
      setOptions(stores)
      return undefined
    }

    let cancelled = false
    loadStores().then((list) => {
      if (!cancelled) setOptions(list)
    })

    return () => {
      cancelled = true
    }
  }, [stores])

  return (
    <div className={`relative ${className}`}>
      <Icon
        name="box"
        className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400 dark:text-slate-500"
      />
      <select
        id={id}
        value={value}
        onChange={(event) => onChange?.(event.target.value)}
        disabled={disabled}
        aria-label="Lọc theo cửa hàng"
        className={[
          'input w-auto py-2 pl-9 text-sm',
          'disabled:cursor-not-allowed disabled:opacity-60',
          minWidthClass,
        ].join(' ')}
      >
        <option value="">{allLabel}</option>
        {options.map((store) => (
          <option key={store.store_id} value={store.store_id}>
            {store.store_name}
          </option>
        ))}
      </select>
    </div>
  )
}
