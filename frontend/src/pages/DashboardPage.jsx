import { useEffect, useMemo, useState } from 'react'

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import Icon from '../components/common/Icon.jsx'
import Spinner from '../components/common/Spinner.jsx'
import { useAuth } from '../contexts/AuthContext.jsx'
import api from '../services/api.js'
import {
  formatCompactCurrency,
  formatCurrency,
  formatNumber,
  getErrorMessage,
} from '../utils/format.js'

const BAR_COLORS = ['#2a5aaa', '#3b7bdb', '#5b95e3', '#8ab4ee', '#c3d8f7']

/* Alert types are stored as ASCII keys; the UI never shows the raw key. */
const ALERT_TYPE_LABELS = {
  expired: 'Đã hết hạn',
  expiring_soon: 'Sắp hết hạn',
  low_stock: 'Tồn kho thấp',
  over_stock: 'Tồn kho cao',
}

const ALERT_SEVERITY_STYLES = {
  critical: 'bg-red-50 text-red-700 dark:bg-red-900/40 dark:text-red-300',
  high: 'bg-orange-50 text-orange-700 dark:bg-orange-900/40 dark:text-orange-300',
  medium: 'bg-amber-50 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300',
  low: 'bg-sky-50 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300',
}

const TONES = {
  brand: {
    icon: 'bg-brand-100 text-brand-700 dark:bg-brand-900/50 dark:text-brand-300',
  },
  sky: {
    icon: 'bg-sky-100 text-sky-700 dark:bg-sky-900/50 dark:text-sky-300',
  },
  amber: {
    icon: 'bg-amber-100 text-amber-700 dark:bg-amber-900/50 dark:text-amber-300',
  },
  rose: {
    icon: 'bg-rose-100 text-rose-700 dark:bg-rose-900/50 dark:text-rose-300',
  },
}

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null

  return (
    <div className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs shadow-lg dark:border-slate-700 dark:bg-slate-800">
      <p className="font-semibold text-slate-700 dark:text-slate-200">{label}</p>
      <p className="mt-0.5 text-brand-600 dark:text-brand-400">
        {formatCurrency(payload[0].value)}
      </p>
    </div>
  )
}

function KpiCard({ label, value, hint, icon, tone, loading }) {
  const style = TONES[tone] || TONES.brand

  return (
    <div className="card p-5">
      <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${style.icon}`}>
        <Icon name={icon} className="h-5 w-5" />
      </div>
      <p className="mt-4 whitespace-nowrap text-2xl font-bold tracking-tight tabular-nums text-slate-900 dark:text-white">
        {loading ? '—' : typeof value === 'number' ? formatCurrency(value) : value}
      </p>
      <p className="mt-1 text-sm font-medium text-slate-600 dark:text-slate-300">{label}</p>
      <p className="mt-0.5 truncate text-xs text-slate-400 dark:text-slate-500">{hint}</p>
    </div>
  )
}

function monthLabel(periodStart) {
  const date = new Date(`${periodStart}T00:00:00`)
  const month = date.getMonth() + 1
  const year = String(date.getFullYear()).slice(-2)
  return `T${month}/${year}`
}

function shortName(value, max = 20) {
  const text = String(value ?? '')
  return text.length > max ? `${text.slice(0, max - 1)}…` : text
}

export default function DashboardPage() {
  const { user } = useAuth()
  const displayName = user?.full_name || user?.username || 'bạn'

  const [stores, setStores] = useState([])
  const [storeId, setStoreId] = useState('')

  const [overview, setOverview] = useState(null)
  const [revenue, setRevenue] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [expiring, setExpiring] = useState([])
  const [alertSummary, setAlertSummary] = useState(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  /* Reference data: one request, independent of the selected branch. */
  useEffect(() => {
    let cancelled = false

    api
      .get('/stores', { params: { page_size: 100 } })
      .then((response) => {
        if (!cancelled) setStores(response.data.items || [])
      })
      .catch(() => {
        if (!cancelled) setStores([])
      })

    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')

    const scope = storeId ? { store_id: storeId } : {}

    Promise.all([
      api.get('/dashboard/overview', { params: scope }),
      api.get('/dashboard/revenue', { params: { ...scope, period: 'month' } }),
      api.get('/dashboard/top-products', { params: { ...scope, limit: 6 } }),
      api.get('/dashboard/expiring', { params: { ...scope, days: 7 } }),
      api.get('/dashboard/alerts-summary', { params: scope }),
    ])
      .then(([overviewResponse, revenueResponse, productsResponse, expiringResponse, alertResponse]) => {
        if (!active) return
        setOverview(overviewResponse.data)
        /* Only the last 12 months are drawn: the data spans several years and
           a 60-point axis is unreadable on a dashboard card. */
        setRevenue((revenueResponse.data.points || []).slice(-12))
        setTopProducts(productsResponse.data || [])
        setExpiring(expiringResponse.data || [])
        setAlertSummary(alertResponse.data)
      })
      .catch((requestError) => {
        if (!active) return
        setError(
          getErrorMessage(
            requestError,
            'Không tải được số liệu tổng quan. Vui lòng thử lại.',
          ),
        )
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [storeId, reloadKey])

  const storeNameById = useMemo(() => {
    const map = new Map()
    stores.forEach((store) => map.set(store.store_id, store.store_name))
    return map
  }, [stores])

  const revenueData = useMemo(
    () =>
      revenue.map((point) => ({
        label: monthLabel(point.period_start),
        revenue: Number(point.revenue || 0),
      })),
    [revenue],
  )

  const productData = useMemo(
    () =>
      topProducts.map((product) => ({
        name: shortName(product.product_name),
        revenue: Number(product.total_revenue || 0),
      })),
    [topProducts],
  )

  const expiringRows = useMemo(
    () =>
      [...expiring]
        .sort((a, b) => a.days_to_expiry - b.days_to_expiry)
        .slice(0, 6),
    [expiring],
  )

  const alertTypes = useMemo(
    () =>
      [...(alertSummary?.by_type || [])]
        .sort((a, b) => b.count - a.count)
        .slice(0, 4),
    [alertSummary],
  )

  const kpis = [
    {
      label: 'Tổng doanh thu',
      value: overview?.total_revenue ?? 0,
      hint: `${formatNumber(overview?.total_orders ?? 0)} đơn hàng đã ghi nhận`,
      icon: 'reports',
      tone: 'brand',
    },
    {
      label: 'Giá trị tồn kho',
      value: overview?.total_inventory_value ?? 0,
      hint: `${formatNumber(overview?.total_products ?? 0)} sản phẩm đang kinh doanh`,
      icon: 'inventory',
      tone: 'sky',
    },
    {
      label: 'Lô sắp hết hạn',
      value: `${formatNumber(expiring.length)} lô`,
      hint: 'trong vòng 7 ngày tới',
      icon: 'clock',
      tone: 'amber',
    },
    {
      label: 'Cảnh báo chưa đọc',
      value: formatNumber(overview?.total_alerts_unread ?? 0),
      hint: `${formatNumber(alertSummary?.critical_unread ?? 0)} cảnh báo nghiêm trọng`,
      icon: 'alerts',
      tone: 'rose',
    },
  ]

  const scopeLabel = storeId
    ? storeNameById.get(Number(storeId)) || `Cửa hàng #${storeId}`
    : 'toàn chuỗi'

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Page heading */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white sm:text-2xl">
            Xin chào, {displayName} 👋
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Tình hình chuỗi cung ứng của {scopeLabel}.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="badge w-fit bg-amber-50 text-amber-700 ring-1 ring-amber-200 dark:bg-amber-900/30 dark:text-amber-300 dark:ring-amber-800/60">
            <Icon name="info" className="h-3.5 w-3.5" />
            Giá mô phỏng theo nhóm hàng
          </span>

          <div className="relative">
            <Icon
              name="box"
              className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <select
              value={storeId}
              onChange={(event) => setStoreId(event.target.value)}
              className="input w-auto min-w-[190px] py-2 pl-9 text-sm"
              aria-label="Lọc số liệu theo cửa hàng"
            >
              <option value="">Tất cả chi nhánh</option>
              {stores.map((store) => (
                <option key={store.store_id} value={store.store_id}>
                  {store.store_name}
                </option>
              ))}
            </select>
          </div>

          <button
            type="button"
            onClick={() => setReloadKey((key) => key + 1)}
            className="btn-secondary px-3 py-2"
            disabled={loading}
            aria-label="Làm mới số liệu"
          >
            {loading ? <Spinner label="" /> : <Icon name="refresh" className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {error && (
        <div className="card flex flex-col items-start gap-2 border border-red-200 p-4 dark:border-red-900/60 sm:flex-row sm:items-center sm:justify-between">
          <p className="flex items-center gap-2 text-sm font-medium text-red-700 dark:text-red-300">
            <Icon name="warning" className="h-4 w-4" />
            {error}
          </p>
          <button
            type="button"
            onClick={() => setReloadKey((key) => key + 1)}
            className="btn-secondary px-3 py-1.5 text-sm"
          >
            <Icon name="refresh" className="h-4 w-4" />
            Thử lại
          </button>
        </div>
      )}

      {/* KPI cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((kpi) => (
          <KpiCard key={kpi.label} {...kpi} loading={loading && !overview} />
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        <div className="card p-5 xl:col-span-2">
          <div className="mb-5">
            <h2 className="font-semibold text-slate-900 dark:text-white">Doanh thu 12 tháng gần nhất</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {storeId ? `Chi nhánh ${scopeLabel}` : 'Toàn chuỗi cửa hàng'}
            </p>
          </div>
          <div className="h-64 w-full" aria-busy={loading}>
            {revenueData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={revenueData} margin={{ top: 5, right: 8, left: -8, bottom: 0 }}>
                  <defs>
                    <linearGradient id="revenueGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#3b7bdb" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="#3b7bdb" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.22)" vertical={false} />
                  <XAxis
                    dataKey="label"
                    tick={{ fontSize: 11, fill: '#94a3b8' }}
                    axisLine={false}
                    tickLine={false}
                    minTickGap={12}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: '#94a3b8' }}
                    axisLine={false}
                    tickLine={false}
                    width={56}
                    tickFormatter={(value) => formatCompactCurrency(value)}
                  />
                  <Tooltip content={<ChartTooltip />} cursor={{ stroke: '#3b7bdb', strokeDasharray: '4 4' }} />
                  <Area
                    type="monotone"
                    dataKey="revenue"
                    stroke="#2a5aaa"
                    strokeWidth={2.5}
                    fill="url(#revenueGradient)"
                    activeDot={{ r: 4, strokeWidth: 2, stroke: '#fff' }}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400 dark:text-slate-500">
                {loading ? 'Đang tải biểu đồ…' : 'Chưa có đơn hàng trong phạm vi này.'}
              </div>
            )}
          </div>
        </div>

        <div className="card p-5">
          <div className="mb-5">
            <h2 className="font-semibold text-slate-900 dark:text-white">Top sản phẩm</h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">Xếp theo số lượng bán ra</p>
          </div>
          <div className="h-64 w-full" aria-busy={loading}>
            {productData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={productData} layout="vertical" margin={{ top: 0, right: 8, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.22)" horizontal={false} />
                  <XAxis
                    type="number"
                    tick={{ fontSize: 10, fill: '#94a3b8' }}
                    axisLine={false}
                    tickLine={false}
                    tickFormatter={(value) => formatCompactCurrency(value)}
                  />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={96}
                    tick={{ fontSize: 10, fill: '#94a3b8' }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip content={<ChartTooltip />} cursor={{ fill: 'rgba(148,163,184,0.12)' }} />
                  <Bar dataKey="revenue" radius={[0, 6, 6, 0]} barSize={16}>
                    {productData.map((entry, index) => (
                      <Cell key={entry.name} fill={BAR_COLORS[index % BAR_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400 dark:text-slate-500">
                {loading ? 'Đang tải biểu đồ…' : 'Chưa có dữ liệu bán hàng.'}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Bottom widgets */}
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        <div className="card p-5">
          <div className="mb-4 flex items-center justify-between gap-2">
            <h2 className="font-semibold text-slate-900 dark:text-white">Cảnh báo theo loại</h2>
            <span className="badge bg-red-50 text-red-700 dark:bg-red-900/40 dark:text-red-300">
              {formatNumber(overview?.total_alerts_unread ?? 0)} chưa đọc
            </span>
          </div>
          {alertTypes.length ? (
            <ul className="space-y-3">
              {alertTypes.map((item) => (
                <li
                  key={item.alert_type}
                  className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3 dark:border-slate-800"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-slate-800 dark:text-slate-100">
                      {ALERT_TYPE_LABELS[item.alert_type] || item.alert_type}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-400 dark:text-slate-500">
                      {formatNumber(item.unresolved)} chưa xử lý
                    </p>
                  </div>
                  <span className="badge shrink-0 bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    {formatNumber(item.count)}
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="py-8 text-center text-sm text-slate-400 dark:text-slate-500">
              {loading ? 'Đang tải cảnh báo…' : 'Không có cảnh báo nào.'}
            </p>
          )}
        </div>

        <div className="card p-5 xl:col-span-2">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="font-semibold text-slate-900 dark:text-white">Lô hàng sắp hết hạn</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">Cần ưu tiên xử lý hoặc giảm giá</p>
            </div>
            <span className="badge bg-amber-50 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300">
              <Icon name="clock" className="h-3.5 w-3.5" />
              Trong 7 ngày
            </span>
          </div>
          <div className="-mx-1 overflow-x-auto">
            <table className="w-full min-w-[520px] text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-400 dark:border-slate-800 dark:text-slate-500">
                  <th className="px-1 pb-2 font-semibold">Sản phẩm</th>
                  <th className="px-1 pb-2 font-semibold">Lô</th>
                  <th className="px-1 pb-2 font-semibold">Cửa hàng</th>
                  <th className="px-1 pb-2 text-right font-semibold">Số lượng</th>
                  <th className="px-1 pb-2 text-right font-semibold">Còn lại (ngày)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {expiringRows.length ? (
                  expiringRows.map((batch) => (
                    <tr key={batch.inventory_id}>
                      <td className="px-1 py-3 font-medium text-slate-800 dark:text-slate-100">
                        {batch.product_name}
                      </td>
                      <td className="px-1 py-3 font-mono text-xs text-slate-500 dark:text-slate-400">
                        {batch.batch_code || `#${batch.inventory_id}`}
                      </td>
                      <td className="px-1 py-3 text-slate-500 dark:text-slate-400">
                        {storeNameById.get(batch.store_id) || `#${batch.store_id}`}
                      </td>
                      <td className="px-1 py-3 text-right text-slate-700 dark:text-slate-300">
                        {formatNumber(batch.quantity)}
                      </td>
                      <td className="px-1 py-3 text-right">
                        <span
                          className={[
                            'badge',
                            batch.days_to_expiry <= 0
                              ? ALERT_SEVERITY_STYLES.critical
                              : batch.days_to_expiry <= 3
                                ? ALERT_SEVERITY_STYLES.high
                                : ALERT_SEVERITY_STYLES.medium,
                          ].join(' ')}
                        >
                          {batch.days_to_expiry < 0
                            ? `Quá ${Math.abs(batch.days_to_expiry)} ngày`
                            : batch.days_to_expiry === 0
                              ? 'Hôm nay'
                              : `${batch.days_to_expiry} ngày`}
                        </span>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={5} className="px-1 py-8 text-center text-sm text-slate-400 dark:text-slate-500">
                      {loading ? 'Đang tải danh sách lô…' : 'Không có lô nào sắp hết hạn trong 7 ngày.'}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Forecast summary - a fixed result from the training run, not a live
          figure, so it carries no store filter. */}
      <div className="card overflow-hidden">
        <div className="grid gap-6 p-5 sm:grid-cols-3 sm:items-center">
          <div className="sm:col-span-2">
            <div className="flex items-center gap-2">
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-100 text-brand-700 dark:bg-brand-900/50 dark:text-brand-300">
                <Icon name="forecast" className="h-4 w-4" />
              </span>
              <h2 className="font-semibold text-slate-900 dark:text-white">Độ chính xác dự báo 30 ngày</h2>
            </div>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
              Prophet đạt RMSE 9,97 trên 100 cặp sản phẩm × cửa hàng trong tập kiểm thử nội bộ.
            </p>
            <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
              <div className="h-full w-[90%] rounded-full bg-gradient-to-r from-brand-500 to-brand-400" />
            </div>
            <p className="mt-1.5 text-xs text-slate-400 dark:text-slate-500">MAPE 10,43% · mục tiêu dưới 15%</p>
          </div>
          <div className="rounded-2xl bg-slate-50 p-4 text-center dark:bg-slate-800/60">
            <p className="text-3xl font-bold tracking-tight text-brand-600 dark:text-brand-400">97/100</p>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              cặp sản phẩm × cửa hàng Prophet thắng XGBoost
            </p>
            <p className="mt-2 text-[11px] text-slate-400 dark:text-slate-500">
              Kết quả huấn luyện, không phụ thuộc bộ lọc cửa hàng
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
