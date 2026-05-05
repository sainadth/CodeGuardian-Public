export default function Logo({ size = 'nav' }) {
  return (
    <img
      src="/logo.png"
      alt="CodeGuardian"
      className={`logo logo-${size}`}
      draggable={false}
    />
  )
}
