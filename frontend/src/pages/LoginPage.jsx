import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'

import Icon from '../components/common/Icon.jsx'
import { useAuth } from '../contexts/AuthContext.jsx'
import { useTheme } from '../contexts/ThemeContext.jsx'
import { getErrorMessage } from '../utils/format.js'
import lhuLogo from '../assets/lhu-logo.png'

/* "Remember me" only stores the username, never the password. The token store
   keeps the session in localStorage separately (`services/api.js`). */
const REMEMBER_KEY = 'scsp_remember_username'

function readRememberedUsername() {
  try {
    return localStorage.getItem(REMEMBER_KEY) ?? ''
  } catch {
    return ''
  }
}

function saveRememberedUsername(username) {
  try {
    if (username) localStorage.setItem(REMEMBER_KEY, username)
    else localStorage.removeItem(REMEMBER_KEY)
  } catch {
    /* Private mode / storage disabled - the login itself still works. */
  }
}

export default function LoginPage() {
  const { isAuthenticated, login } = useAuth()
  const { isDark, toggleTheme } = useTheme()
  const navigate = useNavigate()
  const location = useLocation()

  const [form, setForm] = useState(() => ({
    username: readRememberedUsername(),
    password: '',
  }))
  const [remember, setRemember] = useState(() => Boolean(readRememberedUsername()))
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const redirectTo = location.state?.from ?? '/'

  if (isAuthenticated) {
    return <Navigate to={redirectTo} replace />
  }

  const updateField = (field) => (event) => {
    setForm((current) => ({ ...current, [field]: event.target.value }))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    const username = form.username.trim()

    try {
      await login(username, form.password)
      saveRememberedUsername(remember ? username : '')
      navigate(redirectTo, { replace: true })
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'Đăng nhập thất bại. Kiểm tra lại tên đăng nhập và mật khẩu.'))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 py-10 dark:bg-slate-950">
      {/* Theme toggle - top right */}
      <button
        type="button"
        onClick={toggleTheme}
        className="absolute right-5 top-5 rounded-xl border border-slate-200 bg-white p-2.5 text-slate-600 shadow-sm transition-colors hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
        aria-label={isDark ? 'Chuyển sang chế độ sáng' : 'Chuyển sang chế độ tối'}
      >
        <Icon name={isDark ? 'sun' : 'moon'} />
      </button>

      {/* Centered login card */}
      <div className="w-full max-w-md animate-fade-in rounded-2xl border border-slate-200 bg-white p-6 shadow-card sm:p-8 dark:border-slate-800 dark:bg-slate-900">
        {/* LHU logo */}
        <div className="mb-6 flex justify-center">
          <img src={lhuLogo} alt="Logo Đại học Lạc Hồng" className="h-20 w-auto object-contain sm:h-24" />
        </div>

        <h2 className="text-center text-2xl font-bold tracking-tight text-slate-900 dark:text-white">Đăng nhập</h2>
        <p className="mt-1 text-center text-sm text-slate-500 dark:text-slate-400">
          Sử dụng tài khoản được cấp để truy cập hệ thống.
        </p>

        <div className="mx-auto mt-5 h-1 w-16 rounded-full bg-[#2a5aaa]" />

        {error && (
          <div
            role="alert"
            className="mt-6 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700 dark:border-red-900/60 dark:bg-red-950/40 dark:text-red-300"
          >
            <Icon name="warning" className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-5" noValidate>
          <div>
            <label htmlFor="username" className="label">
              Tên đăng nhập
            </label>
            <div className="relative">
              <Icon
                name="user"
                className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
              />
              <input
                id="username"
                name="username"
                type="text"
                autoComplete="username"
                required
                value={form.username}
                onChange={updateField('username')}
                placeholder="Nhập tên đăng nhập"
                className="input pl-10 focus:border-[#2a5aaa] focus:ring-2 focus:ring-[#2a5aaa]/30"
              />
            </div>
          </div>

          <div>
            <label htmlFor="password" className="label">
              Mật khẩu
            </label>
            <div className="relative">
              <Icon
                name="shield"
                className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
              />
              <input
                id="password"
                name="password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                required
                value={form.password}
                onChange={updateField('password')}
                placeholder="••••••••"
                className="input pl-10 pr-12 focus:border-[#2a5aaa] focus:ring-2 focus:ring-[#2a5aaa]/30"
              />
              <button
                type="button"
                onClick={() => setShowPassword((current) => !current)}
                className="absolute right-2 top-1/2 -translate-y-1/2 rounded-lg px-2 py-1 text-xs font-semibold text-slate-500 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-700"
                aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
              >
                {showPassword ? 'Ẩn' : 'Hiện'}
              </button>
            </div>
          </div>

          <label className="flex cursor-pointer select-none items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
            <input
              type="checkbox"
              name="remember"
              checked={remember}
              onChange={(event) => {
                const next = event.target.checked
                setRemember(next)
                /* Untick removes the saved name right away. */
                if (!next) saveRememberedUsername('')
              }}
              className="h-4 w-4 cursor-pointer rounded border-slate-300 accent-[#2a5aaa] focus:ring-2 focus:ring-[#2a5aaa]/30 dark:border-slate-600 dark:bg-slate-800"
            />
            Ghi nhớ đăng nhập
          </label>

          <button
            type="submit"
            disabled={submitting}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#2a5aaa] px-4 py-3 text-sm font-semibold text-white transition-colors hover:bg-[#20498c] active:bg-[#1a3c75] disabled:cursor-not-allowed disabled:opacity-60"
          >
            {submitting ? (
              <>
                <Icon name="refresh" className="h-4 w-4 animate-spin" />
                Đang đăng nhập…
              </>
            ) : (
              <>
                Đăng nhập
                <Icon name="chevronRight" className="h-4 w-4" />
              </>
            )}
          </button>
        </form>

        <div className="mt-8 flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-slate-50 py-3 text-xs text-slate-500 dark:border-slate-700 dark:bg-slate-800/60 dark:text-slate-400">
          <Icon name="shield" className="h-4 w-4 shrink-0 text-[#2a5aaa]" />
          Chưa có tài khoản? Liên hệ quản trị viên để được cấp.
        </div>

        <p className="mt-4 text-center text-[11px] text-slate-400 dark:text-slate-500">
          FreshChain AI · Nền tảng quản trị chuỗi cung ứng
        </p>
      </div>
    </div>
  )
}
