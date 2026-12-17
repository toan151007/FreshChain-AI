import { Navigate, Outlet } from 'react-router-dom'

import { useAuth } from '../../contexts/AuthContext.jsx'

/**
 * Only the owner manages accounts. Manager and staff who type /users are
 * sent to their own read-only profile instead; the backend still rejects
 * their calls to the users API with 403.
 */
export default function OwnerRoute() {
  const { isOwner } = useAuth()

  if (!isOwner) {
    return <Navigate to="/profile" replace />
  }

  return <Outlet />
}
