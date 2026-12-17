import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../components/common/Icon.jsx'
import Spinner from '../components/common/Spinner.jsx'
import Toast from '../components/common/Toast.jsx'
import AvatarUploadModal from '../components/users/AvatarUploadModal.jsx'
import { useAuth } from '../contexts/AuthContext.jsx'
import api from '../services/api.js'
import { formatDateTime } from '../utils/format.js'
import { initials, resolveAvatar } from '../utils/avatar.js'

/*
 * Read-only account page for manager and staff.
 *
 * The owner manages accounts on /users; everyone else lands here from the
 * sidebar. The page shows the signed-in user's own details and the seven
 * permission flags as badges only - there is no switch, no list of other
 * accounts and no action that could edit an account. The only actions are
 * changing your own avatar and signing out.
 */

const ROLE_META = {
  owner: {
    label: 'Chủ sở hữu',
    badge: 'bg-violet-50 text-violet-700 dark:bg-violet-950/50 dark:text-violet-300',
  },
  manager: {
    label: 'Quản lý',
    badge: 'bg-brand-50 text-brand-700 dark:bg-brand-900/40 dark:text-brand-300',
  },
  staff: {
    label: 'Nhân viên',
    badge: 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300',
  },
}

const PERMISSIONS = [
  {
    key: 'can_edit_product',
    label: 'Thêm / sửa sản phẩm',
    hint: 'Tạo mới và cập nhật thông tin sản phẩm.',
  },
  {
    key: 'can_delete_product',
    label: 'Xoá sản phẩm',
    hint: 'Cho phép xoá sản phẩm khỏi danh mục.',
  },
  {
    key: 'can_view_report',
    label: 'Xem báo cáo',
    hint: 'Hiện mục Báo cáo ở thanh điều hướng và cho phép xuất dữ liệu.',
  },
  {
    key: 'can_manage_inventory',
    label: 'Quản lý kho hàng',
    hint: 'Nhập, điều chỉnh và theo dõi tồn kho theo lô.',
  },
  {
    key: 'can_manage_order',
    label: 'Quản lý đơn hàng',
    hint: 'Tạo, sửa và cập nhật trạng thái đơn hàng.',
  },
  {
    key: 'can_manage_transfer',
    label: 'Điều chuyển hàng',
    hint: 'Đề xuất và xử lý yêu cầu chuyển hàng giữa cửa hàng.',
  },
  {
    key: 'can_manage_user',
    label: 'Quản lý người dùng',
    hint: 'Tạo tài khoản và phân quyền cho người khác.',
  },
]

function InfoRow({ label, children }) {
  return (
    <div className="flex flex-col gap-1 border-b border-slate-100 py-3 last:border-b-0 sm:flex-row sm:items-center sm:justify-between dark:border-slate-800">
      <dt className="text-sm text-slate-500 dark:text-slate-400">{label}</dt>
      <dd className="text-sm font-medium text-slate-900 dark:text-slate-100">{children}</dd>
    </div>
  )
}

export default function ProfilePage() {
  const navigate = useNavigate()
  const { user, logout, updateUser } = useAuth()

  const [avatarOpen, setAvatarOpen] = useState(false)
  const [toast, setToast] = useState({ type: 'success', message: '' })
  const [refreshing, setRefreshing] = useState(true)

  /* /auth/me already returns the full profile including the seven flags;
     re-read it on mount so a permission change by the owner is reflected
     without forcing a reload. The cached user stays visible meanwhile. */
  useEffect(() => {
    let cancelled = false
    api
      .get('/auth/me')
      .then((response) => {
        if (!cancelled) updateUser(response.data)
      })
      .catch(() => {
        /* Keep the cached profile if the refresh fails. */
      })
      .finally(() => {
        if (!cancelled) setRefreshing(false)
      })
    return () => {
      cancelled = true
    }
  }, [updateUser])

  if (!user) {
    return (
      <div className="flex justify-center py-16">
        <Spinner label="Đang tải hồ sơ…" />
      </div>
    )
  }

  const roleMeta = ROLE_META[user.role] ?? { label: user.role, badge: ROLE_META.staff.badge }
  const avatarSrc = resolveAvatar(user.avatar_url)
  const displayName = user.full_name || user.username || ''
  const grantedCount = PERMISSIONS.filter((permission) => Boolean(user[permission.key])).length

  const handleAvatarUpdated = (updated) => {
    updateUser({ avatar_url: updated?.avatar_url ?? null })
    setAvatarOpen(false)
    setToast({ type: 'success', message: 'Đã cập nhật ảnh đại diện.' })
  }

  const handleLogout = async () => {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="space-y-5">
      <div className="grid gap-5 lg:grid-cols-3">
        {/* Identity card */}
        <section className="card flex flex-col items-center px-5 py-6 text-center lg:col-span-1">
          <span className="flex h-28 w-28 items-center justify-center overflow-hidden rounded-2xl border border-slate-200 bg-brand-50 text-3xl font-bold text-brand-700 dark:border-slate-700 dark:bg-brand-900/40 dark:text-brand-300">
            {avatarSrc ? (
              <img
                src={avatarSrc}
                alt={displayName ? `Ảnh đại diện của ${displayName}` : 'Ảnh đại diện'}
                className="h-full w-full object-cover"
              />
            ) : (
              initials(displayName)
            )}
          </span>

          <p className="mt-4 text-lg font-bold text-slate-900 dark:text-white">{displayName}</p>
          <p className="text-sm text-slate-500 dark:text-slate-400">@{user.username}</p>

          <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
            <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${roleMeta.badge}`}>
              {roleMeta.label}
            </span>
            <span
              className={[
                'inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold',
                user.is_active
                  ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300'
                  : 'bg-red-50 text-red-700 dark:bg-red-950/50 dark:text-red-300',
              ].join(' ')}
            >
              <span
                className={[
                  'h-1.5 w-1.5 rounded-full',
                  user.is_active ? 'bg-emerald-500' : 'bg-red-500',
                ].join(' ')}
              />
              {user.is_active ? 'Đang hoạt động' : 'Đã khoá'}
            </span>
          </div>

          <div className="mt-5 flex w-full flex-col gap-2">
            <button type="button" onClick={() => setAvatarOpen(true)} className="btn-primary w-full">
              <Icon name="upload" className="h-4 w-4" />
              Đổi ảnh đại diện
            </button>
            <button
              type="button"
              onClick={handleLogout}
              className="btn-secondary w-full text-red-600 hover:border-red-200 hover:bg-red-50 dark:text-red-400 dark:hover:border-red-900/60 dark:hover:bg-red-950/40"
            >
              <Icon name="logout" className="h-4 w-4" />
              Đăng xuất
            </button>
          </div>
        </section>

        {/* Personal details */}
        <section className="card px-5 py-5 lg:col-span-2">
          <div className="flex items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-slate-900 dark:text-white">Thông tin cá nhân</h2>
              <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
                Thông tin tài khoản đang đăng nhập. Liên hệ chủ sở hữu nếu cần thay đổi.
              </p>
            </div>
            {refreshing && <Spinner label="" />}
          </div>

          <dl className="mt-3">
            <InfoRow label="Họ và tên">{displayName}</InfoRow>
            <InfoRow label="Tên đăng nhập">{user.username}</InfoRow>
            <InfoRow label="Email">
              {user.email ? (
                user.email
              ) : (
                <span className="text-slate-400 dark:text-slate-500">Chưa cập nhật</span>
              )}
            </InfoRow>
            <InfoRow label="Vai trò">
              <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${roleMeta.badge}`}>
                {roleMeta.label}
              </span>
            </InfoRow>
            <InfoRow label="Trạng thái tài khoản">
              {user.is_active ? 'Đang hoạt động' : 'Đã khoá'}
            </InfoRow>
            {user.created_at && (
              <InfoRow label="Ngày tạo tài khoản">{formatDateTime(user.created_at)}</InfoRow>
            )}
          </dl>
        </section>
      </div>

      {/* Permissions - read only */}
      <section className="card px-5 py-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900 dark:text-white">Quyền hạn của tôi</h2>
            <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
              Danh sách quyền chỉ đọc. Quyền hạn được phân theo vai trò và do chủ sở hữu quản lý.
            </p>
          </div>
          <span className="rounded-full bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-700 dark:bg-brand-900/40 dark:text-brand-300">
            {grantedCount}/{PERMISSIONS.length} quyền
          </span>
        </div>

        <ul className="mt-4 grid gap-3 sm:grid-cols-2">
          {PERMISSIONS.map((permission) => {
            const granted = Boolean(user[permission.key])
            return (
              <li
                key={permission.key}
                className={[
                  'flex items-start gap-3 rounded-xl border px-3.5 py-3',
                  granted
                    ? 'border-emerald-200 bg-emerald-50/50 dark:border-emerald-900/50 dark:bg-emerald-950/20'
                    : 'border-slate-200 bg-slate-50/60 dark:border-slate-800 dark:bg-slate-800/30',
                ].join(' ')}
              >
                <span
                  className={[
                    'mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg',
                    granted
                      ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/50 dark:text-emerald-300'
                      : 'bg-slate-200 text-slate-500 dark:bg-slate-800 dark:text-slate-400',
                  ].join(' ')}
                >
                  <Icon name={granted ? 'check' : 'close'} className="h-4 w-4" />
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                      {permission.label}
                    </p>
                    <span
                      className={[
                        'rounded-full px-2 py-0.5 text-[11px] font-semibold',
                        granted
                          ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300'
                          : 'bg-slate-200 text-slate-600 dark:bg-slate-800 dark:text-slate-400',
                      ].join(' ')}
                    >
                      {granted ? 'Được phép' : 'Không có'}
                    </span>
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-slate-500 dark:text-slate-400">
                    {permission.hint}
                  </p>
                </div>
              </li>
            )
          })}
        </ul>
      </section>

      <AvatarUploadModal
        open={avatarOpen}
        onClose={() => setAvatarOpen(false)}
        user={user}
        onUpdated={handleAvatarUpdated}
      />
      <Toast type={toast.type} message={toast.message} onClose={() => setToast({ ...toast, message: '' })} />
    </div>
  )
}
