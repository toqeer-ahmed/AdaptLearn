/**
 * Badge for the System Diagnostics page. GET /health answers {"status": "healthy", ...}.
 */
export function healthBadge(health, error) {
  if (health?.status === 'healthy') {
    return { label: '● ONLINE', className: 'badge-success' };
  }
  if (error) {
    return { label: '● OFFLINE', className: 'badge-danger' };
  }
  return { label: 'CHECKING', className: 'badge-neutral' };
}
